"""Apply current output validation to old records, preserving original model outputs.
No inference, factual answer generation or official submission occurs here.
"""
import argparse
import json
import re
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from gaia_agent.agent import format_answer,recover_text_tool_call


def reconcile(record):
    if record.get('status')!='answered': return record
    original=record['answer']
    clean=format_answer(original)
    calls=recover_text_tool_call({'content':original},0).get('tool_calls',[])
    status='abstained' if clean=='INSUFFICIENT_EVIDENCE' else 'answered'
    form=re.search(r'in the form (.+?)(?:, use|[.;]|$)',record.get('question',''),re.I)
    if form and clean.casefold()==form.group(1).strip().casefold():
        status='invalid_output'; clean=''
    if calls:
        # Old unexecuted protocol is not a valid benchmark answer. Preserve it
        # for review rather than pretending a historical tool call executed.
        status='invalid_output'
        clean=''
    if clean!=original or status!=record['status']:
        record=dict(record,raw_answer=original,answer=clean,status=status,
            output_validation='Current refusal/protocol validation applied offline; no new inference')
    return record


def main():
    p=argparse.ArgumentParser();p.add_argument('--run',required=True);a=p.parse_args()
    path=Path(a.run)/'results.json'; records=json.loads(path.read_text('utf-8'))
    backup=path.with_name('results-before-validation.json')
    if not backup.exists(): backup.write_text(json.dumps(records,indent=2),encoding='utf-8')
    validated=[reconcile(r) for r in records]
    path.write_text(json.dumps(validated,indent=2,ensure_ascii=False),encoding='utf-8')
    print('Changed records:',sum(a!=b for a,b in zip(records,validated)))

if __name__=='__main__': main()
