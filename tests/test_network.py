"""Network integration checks are opt-in; no submission request is ever sent."""
import os
import pytest
from gaia_agent import scoring
from gaia_agent.tools import retrieve, search

pytestmark=pytest.mark.skipif(os.getenv('LIVE_TESTS')!='1',reason='Set LIVE_TESTS=1 for public-network integration tests')

def test_live_schema_and_questions():
    r=scoring.session().get(scoring.API+'/openapi.json',timeout=30)
    r.raise_for_status()
    assert '/submit' in r.json()['paths']
    q=scoring.questions()
    assert len(q)==20
    assert all('task_id' in x and 'question' in x and 'answer' not in x for x in q)

def test_live_attachment(tmp_path,monkeypatch):
    monkeypatch.delenv('GAIA_ATTACHMENTS_DIR',raising=False)
    q=next(x for x in scoring.questions() if x.get('file_name','').endswith('.xlsx'))
    p=scoring.attachment(q,tmp_path)
    assert p.read_bytes()[:2]==b'PK'

def test_live_source():
    assert 'Hugging Face' in retrieve('https://huggingface.co/learn/agents-course/unit4/hands-on')

def test_live_search():
    assert 'href' in search('Python programming language official documentation')
