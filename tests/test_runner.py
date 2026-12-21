import json
from gaia_agent import cli

def test_runner_checkpoints_and_resume(tmp_path,monkeypatch):
    class FakeAgent:
        model=type('Probe',(),{'chat':lambda *a,**k:{'content':'READY'}})()
        def solve(self,q,f): return {'answer':'42','status':'answered','trace':[],'usage':{},'model_calls':1,'seconds':0.1}
    monkeypatch.setattr(cli,'Agent',FakeAgent)
    monkeypatch.setattr(cli.scoring,'questions',lambda:[{'task_id':'one','question':'test'}])
    monkeypatch.setattr(cli.scoring,'attachment',lambda *a:None)
    cli.evaluate(tmp_path)
    cli.evaluate(tmp_path,resume=True)
    results=json.loads((tmp_path/'results.json').read_text('utf-8'))
    assert len(results)==1 and results[0]['answer']=='42'
    assert json.loads((tmp_path/'summary.json').read_text('utf-8'))['official_score'] is None

def test_missing_attachment_still_reaches_real_agent_interface(tmp_path,monkeypatch):
    seen=[]
    class FakeAgent:
        model=type('Probe',(),{'chat':lambda *a,**k:{'content':'READY'}})()
        def solve(self,q,f):
            seen.append(q)
            return {'answer':'INSUFFICIENT_EVIDENCE','status':'abstained','trace':[],'usage':{},'model_calls':1,'steps':1,'seconds':0.1}
    monkeypatch.setattr(cli,'Agent',FakeAgent)
    monkeypatch.setattr(cli.scoring,'questions',lambda:[{'task_id':'one','question':'read attached file'}])
    def missing(*args): raise FileNotFoundError('missing')
    monkeypatch.setattr(cli.scoring,'attachment',missing)
    result=cli.evaluate(tmp_path)
    assert len(seen)==1 and 'unavailable' in seen[0]
    assert result[0]['model_calls']==1 and result[0]['attachment_error']
    assert (tmp_path/'review.md').exists()
