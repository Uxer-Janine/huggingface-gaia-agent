import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('reconcile',Path(__file__).parents[1]/'scripts/reconcile-evaluation.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def test_old_refusal_preserves_raw_output():
    r=m.reconcile({'status':'answered','answer':'I cannot determine the answer.'})
    assert r['status']=='abstained' and r['raw_answer']=='I cannot determine the answer.'

def test_unexecuted_old_tool_is_not_invented_execution():
    r=m.reconcile({'status':'answered','answer':'final_answer\n{"answer":"unsupported","source_id":"E3"}'})
    assert r['status']=='invalid_output' and r['answer']==''


def test_echoed_format_is_not_a_factual_answer():
    r=m.reconcile({'status':'answered','question':'Give names in the form Person One, Person Two, use surnames only.','answer':'Person One, Person Two'})
    assert r['status']=='invalid_output' and r['raw_answer']=='Person One, Person Two'
