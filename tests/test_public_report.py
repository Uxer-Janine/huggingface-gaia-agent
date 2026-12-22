import importlib.util
from pathlib import Path

def test_public_report_excludes_restricted_content():
    spec=importlib.util.spec_from_file_location('public_report',Path(__file__).resolve().parents[1]/'scripts/report-evaluation.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    marker='PRIVATE_QUESTION_AND_ANSWER'
    records=[{'task_id':marker,'question':marker,'answer':marker,'status':'answered',
        'model_calls':2,'seconds':1,'trace':[{'tool':'retrieve','status':'ok','result':marker},{'tool':'final_answer','status':'error','result':marker}]}]
    report=module.public_summary(records)
    assert marker not in str(report)
    assert report['tasks_processed']==1 and report['official_score'] is None

    assert report['validation_rejections']==1
