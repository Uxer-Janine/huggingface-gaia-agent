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
