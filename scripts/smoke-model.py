"""Real inference smoke checks on synthetic, non-benchmark tasks."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from gaia_agent.agent import Agent

checks=[
    ('Use the calculate tool to compute (17+25)*3. Return only the number.','126'),
    ('Use reverse_text to reverse abcde. Return only the result.','edcba'),
    ('Use date_difference for the days from 2024-02-28 to 2024-03-01. Return only the number.','2'),
]
records=[]
for question,expected in checks:
    result=Agent().solve(question)
    result.update(question=question,expected=expected,correct=result['answer']==expected,
                  used_tool=bool(result['trace']))
    records.append(result)
    print(result['status'],repr(result['answer']),result['seconds'],flush=True)
p=Path('runs/smoke/results.json');p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(json.dumps(records,indent=2))
print('Synthetic checks:',sum(x['correct'] for x in records),'/',len(records),flush=True)
