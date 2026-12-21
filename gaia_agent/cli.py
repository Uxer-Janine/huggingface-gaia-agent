import argparse
import json
import os
from pathlib import Path
from .agent import Agent
from .model import Model
from . import scoring

def save(path, data):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')

def evaluate(output, limit=None, resume=False):
    out = Path(output)
    out.mkdir(parents=True,exist_ok=True)
    items = scoring.questions()
    save(out/'questions.json',items)
    records = json.loads((out/'results.json').read_text('utf-8')) if resume and (out/'results.json').exists() else []
    done = {r['task_id'] for r in records if r['status']=='answered'}
    agent = Agent()
    # Check model connectivity before downloading or attempting 20 tasks.
    probe = agent.model.chat([{'role':'user','content':'Reply with READY only.'}])
    if not probe.get('content'):
        raise RuntimeError('Model readiness probe returned no text')
    for item in items[:limit] if limit else items:
        if item['task_id'] in done:
            continue
        try:
            file = scoring.attachment(item,out/'files')
            result = agent.solve(item['question'],file)
        except Exception as exc:
            result = {'answer':'','status':'attachment_error','error':type(exc).__name__}
        result.update(task_id=item['task_id'],question=item['question'])
        records = [r for r in records if r['task_id']!=item['task_id']] + [result]
        save(out/'results.json',records)
        print(item['task_id'],result['status'],repr(result['answer']),flush=True)
    summary = {'total':len(records),'answered':sum(r['status']=='answered' for r in records),
        'official_score':None,'model_calls':sum(r.get('model_calls',0) for r in records),
        'seconds':sum(r.get('seconds',0) for r in records),
        'statuses':{s:sum(r['status']==s for r in records) for s in {r['status'] for r in records}}}
    for k in ('prompt_tokens','completion_tokens'):
        summary[k] = sum(r.get('usage',{}).get(k,0) for r in records)
    summary['estimated_model_cost_usd'] = (summary['prompt_tokens']*float(os.getenv('INPUT_PRICE_PER_MILLION','0'))+
        summary['completion_tokens']*float(os.getenv('OUTPUT_PRICE_PER_MILLION','0')))/1e6
    save(out/'summary.json',summary)
    return records

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd',required=True)
    sub.add_parser('fetch')
    e = sub.add_parser('evaluate'); e.add_argument('--output',default='runs/latest'); e.add_argument('--limit',type=int); e.add_argument('--resume',action='store_true')
    s = sub.add_parser('solve'); s.add_argument('question'); s.add_argument('--attachment')
    v = sub.add_parser('prepare'); v.add_argument('--run',default='runs/latest'); v.add_argument('--username',required=True); v.add_argument('--code-url',required=True)
    u = sub.add_parser('submit'); u.add_argument('payload'); u.add_argument('--approved',action='store_true')
    args = p.parse_args()
    if args.cmd=='fetch':
        items = scoring.questions(); save('data/questions.json',items); print(f'Fetched {len(items)} questions')
    elif args.cmd=='evaluate': evaluate(args.output,args.limit,args.resume)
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
