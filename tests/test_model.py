import pytest
from gaia_agent.model import Model
from gaia_agent.config import Settings

def test_model_usage_and_payload(monkeypatch):
    captured={}
    class Response:
        status_code=200
        def json(self): return {'choices':[{'message':{'role':'assistant','content':'42'}}],
            'usage':{'prompt_tokens':7,'completion_tokens':2}}
    def post(url,**kwargs): captured.update(url=url,**kwargs); return Response()
    monkeypatch.setattr('gaia_agent.model.requests.post',post)
    model=Model(Settings(base_url='http://127.0.0.1:8081/v1',api_key='test-secret'))
    assert model.chat([{'role':'user','content':'question'}])['content']=='42'
    assert model.calls==1 and model.usage['prompt_tokens']==7
    assert captured['url'].endswith('/v1/chat/completions')
    assert captured['headers']['Authorization']=='Bearer test-secret'
    assert captured['json']['temperature']==0

def test_model_error_does_not_echo_provider_body(monkeypatch):
    class Response:
        status_code=401
        text='potentially private provider content'
    monkeypatch.setattr('gaia_agent.model.requests.post',lambda *a,**k:Response())
    with pytest.raises(RuntimeError,match='Model HTTP 401') as error:
        Model().chat([])
    assert 'private' not in str(error.value)

def test_zero_budget_blocks_remote_inference():
    with pytest.raises(ValueError,match='KES 0'):
        Model(Settings(base_url='https://api.example.com/v1'))
