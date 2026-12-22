"""Prepare private review artifacts and an aggregate-only public report. Never submits."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from gaia_agent.cli import save,write_summary

def public_summary(records):
    allowed=('answered','abstained','timeout','step_limit','model_error','invalid_output')
    return {'evaluation':'Official Unit 4 question set, local execution only',
        'tasks_processed':len(records),
        'inference_attempted':sum(r.get('model_calls',0)>0 for r in records),
        'statuses':{s:sum(r.get('status')==s for r in records) for s in allowed},
        'model_calls':sum(r.get('model_calls',0) for r in records),
        'seconds':round(sum(r.get('seconds',0) for r in records),3),
        'tasks_with_missing_attachments':sum(bool(r.get('attachment_error')) for r in records),
        'tasks_with_successful_source_retrieval':sum(any(t.get('status')=='ok' and t.get('tool') in ('retrieve','find_in_source') for t in r.get('trace',[])) for r in records),
        'validation_rejections':sum(t.get('status')=='error' and t.get('tool') in ('final_answer','output_validation') for r in records for t in r.get('trace',[])),
        'tool_errors':sum(t.get('status')=='error' for r in records for t in r.get('trace',[])),
        'official_score':None,'exact_match_accuracy':None,'submission_sent':False,
        'model_service_cost_kes':0,
        'quality_note':'Answered is an operational status, not a correctness judgment. Private task content, answers and traces are excluded.'}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--run',default='runs/gaia-full')
    p.add_argument('--public',default='reports/gaia-operational.json')
    args=p.parse_args(); run=Path(args.run)
    records=json.loads((run/'results.json').read_text('utf-8'))
    questions=json.loads((run/'questions.json').read_text('utf-8'))
    ids=[r['task_id'] for r in records]
    if len(ids)!=len(set(ids)) or set(ids)!={q['task_id'] for q in questions}:
        raise SystemExit('Full question coverage is required before preparing review artifacts')
    write_summary(run,records,len(questions))
    review=run/'review.md'
    with review.open('a',encoding='utf-8') as f:
        f.write('\n\n## Review caution\n\nAnswered means the model returned text, not that the answer is correct. Inspect source support, requested formatting, transcription accuracy, and any placeholder-like responses before considering submission. Invalid outputs and failures remain unresolved. Original outputs are preserved in raw_answer and private attempt logs.\n')
    summary=public_summary(records)
    if (run/'run-info.json').exists():
        info=json.loads((run/'run-info.json').read_text('utf-8'))
        summary['source_commit']=info.get('source_commit')
        summary['run_settings']=info.get('overrides',{})
    attempts=[json.loads(line) for line in (run/'attempts.jsonl').read_text('utf-8').splitlines() if line.strip()] if (run/'attempts.jsonl').exists() else records
    summary['recorded_attempts_including_reruns']=len(attempts)
    summary['all_attempts_model_calls']=sum(r.get('model_calls',0) for r in attempts)
    summary['all_attempts_seconds']=round(sum(r.get('seconds',0) for r in attempts),3)
    summary['submission_ready']=False
    save(args.public,summary)
    payload={'username':'Makorre1',
        'agent_code':'https://huggingface.co/spaces/Makorre1/huggingface-gaia-agent/tree/main',
        'answers':[{'task_id':q['task_id'],'submitted_answer':next(r['answer'] for r in records if r['task_id']==q['task_id'])} for q in questions]}
    save(run/'candidate-submission.json',payload)
    save(run/'submission-review.json',{'submission_sent':False,'approval_required':True,
        'candidate_file':'candidate-submission.json','total_answers':len(ids),
        'submission_ready':False,'reason':'Unresolved outputs and correctness require review; certification readiness is unverified',
        'abstentions_or_failures':sum(r['status']!='answered' for r in records),
        'space_sdk':'static','official_static_acceptance_verified':False})
    print(json.dumps(summary,indent=2))
    print('Private review:',run/'review.md')
    print('Private candidate:',run/'candidate-submission.json')

if __name__=='__main__': main()
