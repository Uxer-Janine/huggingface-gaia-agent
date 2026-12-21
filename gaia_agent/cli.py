import argparse
import json
import os
import subprocess
from datetime import datetime, timezone
from dataclasses import replace
from pathlib import Path
from .agent import Agent
from .config import Settings
from .model import Model
from . import scoring

def save(path, data):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')

def write_summary(out,records,total_questions):
    summary = {'total':len(records),'official_questions':total_questions,
        'answered':sum(r['status']=='answered' for r in records),
        'inference_attempted':sum(r.get('model_calls',0)>0 for r in records),
        'official_score':None,'exact_match_accuracy':None,
        'model_calls':sum(r.get('model_calls',0) for r in records),
        'seconds':round(sum(r.get('seconds',0) for r in records),3),
        'statuses':{s:sum(r['status']==s for r in records) for s in sorted({r['status'] for r in records})}}
    for k in ('prompt_tokens','completion_tokens'):
        summary[k] = sum(r.get('usage',{}).get(k,0) for r in records)
    summary['model_service_cost_kes']=0
    save(out/'summary.json',summary)
    lines=['# Private GAIA evaluation review','',
           'Local execution results only. Accuracy is unknown without official scoring. No submission was sent.',
           'Task files, questions and traces must remain private.','',
           '| Task ID | Status | Answer | Steps | Model calls | Seconds |',
           '| --- | --- | --- | ---: | ---: | ---: |']
    for r in records:
        answer=str(r['answer']).replace('|','\\|').replace('\n',' ')
        lines.append(f"| {r['task_id']} | {r['status']} | {answer} | {r.get('steps',0)} | {r.get('model_calls',0)} | {r.get('seconds',0)} |")
    lines+=['','Full tool arguments, results, evidence and errors are in results.json.']
    for r in records:
        errors=[t.get('detail',t.get('result','')) for t in r.get('trace',[]) if t.get('status')=='error']
        if errors or r.get('attachment_error'):
            lines+=['',f"## {r['task_id']}"]
            if r.get('attachment_error'): lines.append('Attachment: '+r['attachment_error'])
            lines += ['- '+str(e).replace('\n',' ')[:500] for e in errors]
    (out/'review.md').write_text('\n'.join(lines),encoding='utf-8')
    return summary

def evaluate(output, limit=None, resume=False, task_ids=None, max_steps=None, task_timeout=None):
    out = Path(output)
    out.mkdir(parents=True,exist_ok=True)
    items = scoring.questions()
    save(out/'questions.json',items)
    records = json.loads((out/'results.json').read_text('utf-8')) if resume and (out/'results.json').exists() else []
    done = {r['task_id'] for r in records if r['status']=='answered' and not (task_ids and r['task_id'] in task_ids)}
    overrides={k:v for k,v in {'max_steps':max_steps,'task_timeout':task_timeout}.items() if v is not None}
    agent = Agent(settings=replace(Settings(),**overrides)) if overrides else Agent()
    if not resume or not (out/'run-info.json').exists():
        save(out/'run-info.json',{'started_utc':datetime.now(timezone.utc).isoformat(),
            'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
            'local_inference_only':True,'official_submission_sent':False,'overrides':overrides})
    # Check model connectivity before downloading or attempting 20 tasks.
    probe = agent.model.chat([{'role':'user','content':'Reply with READY only.'}])
    if not probe.get('content'):
        raise RuntimeError('Model readiness probe returned no text')
    selected=[x for x in items if not task_ids or x['task_id'] in task_ids]
    if limit: selected=selected[:limit]
    for item in selected:
        if item['task_id'] in done:
            continue
        attachment_error=None
        try:
            file = scoring.attachment(item,out/'files')
        except Exception as exc:
            file=None
            attachment_error=f'{type(exc).__name__}: {str(exc)[:300]}'
        prompt=item['question']
        if attachment_error:
            prompt+='\nThe expected task attachment is unavailable. Do not invent its contents. If the task requires it, return INSUFFICIENT_EVIDENCE.'
        save(out/'progress.json',{'task_id':item['task_id'],'status':'running','completed':len(records)})
        agent.trace_callback=lambda event:save(out/'progress.json',{'task_id':item['task_id'],
            'status':'running','completed':len(records),'step':event.get('step'),
            'last_tool':event.get('tool'),'tool_status':event.get('status')})
        result=agent.solve(prompt,file)
        if attachment_error: result['attachment_error']=attachment_error
        result.update(task_id=item['task_id'],question=item['question'],
            source_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
            finished_utc=datetime.now(timezone.utc).isoformat())
        records = [r for r in records if r['task_id']!=item['task_id']] + [result]
        save(out/'results.json',records)
        with (out/'attempts.jsonl').open('a',encoding='utf-8') as log:
            log.write(json.dumps(result,ensure_ascii=False)+'\n')
        write_summary(out,records,len(items))
        print(item['task_id'],result['status'],repr(result['answer']),flush=True)
    write_summary(out,records,len(items))
    save(out/'progress.json',{'status':'complete','completed':len(records)})
    return records

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd',required=True)
    sub.add_parser('fetch')
    e = sub.add_parser('evaluate'); e.add_argument('--output',default='runs/latest'); e.add_argument('--limit',type=int); e.add_argument('--resume',action='store_true')
    e.add_argument('--task-id',action='append'); e.add_argument('--max-steps',type=int); e.add_argument('--task-timeout',type=int)
    s = sub.add_parser('solve'); s.add_argument('question'); s.add_argument('--attachment')
    v = sub.add_parser('prepare'); v.add_argument('--run',default='runs/latest'); v.add_argument('--username',required=True); v.add_argument('--code-url',required=True)
    u = sub.add_parser('submit'); u.add_argument('payload'); u.add_argument('--approved',action='store_true')
    args = p.parse_args()
    if args.cmd=='fetch':
        items = scoring.questions(); save('data/questions.json',items); print(f'Fetched {len(items)} questions')
    elif args.cmd=='evaluate': evaluate(args.output,args.limit,args.resume,args.task_id,args.max_steps,args.task_timeout)
    elif args.cmd=='solve': print(json.dumps(Agent().solve(args.question,args.attachment),indent=2))
    elif args.cmd=='prepare':
        run = Path(args.run)
        payload = scoring.prepare(args.username,args.code_url,json.loads((run/'results.json').read_text('utf-8')),
            [q['task_id'] for q in json.loads((run/'questions.json').read_text('utf-8'))])
        # Verify a public repository exists; this does not prove course acceptance of SDK choice.
        r = scoring.session().get(args.code_url,timeout=30); r.raise_for_status()
        save(run/'submission.json',payload); print(run/'submission.json')
    elif args.cmd=='submit':
        payload = json.loads(Path(args.payload).read_text('utf-8'))
        result = scoring.submit(payload,args.approved)
        save(Path(args.payload).parent/'official-score.json',result); print(json.dumps(result,indent=2))

if __name__=='__main__': main()
