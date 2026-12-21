import pytest
from gaia_agent.scoring import prepare, submit

def test_payload():
    p=prepare('student','https://huggingface.co/spaces/student/agent/tree/main',
        [{'task_id':'1','answer':'42','status':'answered'}],['1'])
    assert p['answers']==[{'task_id':'1','submitted_answer':'42'}]

def test_reject_incomplete():
    with pytest.raises(ValueError): prepare('student','https://huggingface.co/spaces/student/agent/tree/main',[],['1'])

def test_no_automatic_submission():
    with pytest.raises(PermissionError): submit({})
