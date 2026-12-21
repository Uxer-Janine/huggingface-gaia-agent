"""Bounded network access. Never forward model credentials to retrieval URLs."""
import ipaddress
import socket
from urllib.parse import urlsplit
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

MAX_BYTES = 20 * 1024 * 1024

def session():
    s = requests.Session()
    s.headers['User-Agent'] = 'Janine-GAIA-Agent/0.1 (educational research)'
    s.mount('https://', HTTPAdapter(max_retries=Retry(total=2, backoff_factor=0.5,
        status_forcelist=[429, 502, 503, 504], allowed_methods=['GET'])))
    return s

def public_url(url):
    p = urlsplit(url)
    if p.scheme not in ('https', 'http') or not p.hostname or p.username or p.password:
        raise ValueError('A public HTTP(S) URL without credentials is required')
    for item in socket.getaddrinfo(p.hostname, p.port or (443 if p.scheme == 'https' else 80)):
        if not ipaddress.ip_address(item[4][0]).is_global:
            raise ValueError('Private network destinations are blocked')
    return url

def download(url, max_bytes=MAX_BYTES):
    s = session()
    for _ in range(6):
        public_url(url)
        with s.get(url, stream=True, timeout=(10, 30), allow_redirects=False) as r:
            if r.is_redirect:
                from urllib.parse import urljoin
                url = urljoin(url, r.headers['Location'])
                continue
            r.raise_for_status()
            content = bytearray()
            for chunk in r.iter_content(65536):
                content.extend(chunk)
                if len(content) > max_bytes:
                    raise ValueError('Resource exceeds download limit')
            return bytes(content), r.headers.get('Content-Type', ''), url
    raise ValueError('Too many redirects')
