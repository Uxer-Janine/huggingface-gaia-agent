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

def test_authorized_local_attachment(tmp_path,monkeypatch):
    from gaia_agent.scoring import attachment
    source=tmp_path/'source'; source.mkdir()
    task='11111111-1111-1111-1111-111111111111'
    (source/(task+'.txt')).write_text('task content')
    monkeypatch.setenv('GAIA_ATTACHMENTS_DIR',str(source))
    p=attachment({'task_id':task,'file_name':task+'.txt'},tmp_path/'output')
    assert p.read_text()=='task content'
