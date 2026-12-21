import pytest
from gaia_agent import http

class Response:
    is_redirect=False
    headers={'Content-Type':'text/plain'}
    def __enter__(self): return self
    def __exit__(self,*args): pass
    def raise_for_status(self): pass
    def iter_content(self,size): yield b'123456'

def test_download_size_limit(monkeypatch):
    monkeypatch.setattr(http,'public_url',lambda url:url)
    monkeypatch.setattr(http,'session',lambda:type('Session',(),{'get':lambda *a,**k:Response()})())
    with pytest.raises(ValueError,match='limit'): http.download('https://example.com',max_bytes=5)

def test_redirect_revalidated(monkeypatch):
    class Redirect(Response):
        is_redirect=True
        headers={'Location':'http://127.0.0.1/private'}
    seen=[]
    def validate(url):
        seen.append(url)
        if '127.0.0.1' in url: raise ValueError('Private')
    monkeypatch.setattr(http,'public_url',validate)
    monkeypatch.setattr(http,'session',lambda:type('Session',(),{'get':lambda *a,**k:Redirect()})())
    with pytest.raises(ValueError,match='Private'): http.download('https://example.com')
    assert len(seen)==2
