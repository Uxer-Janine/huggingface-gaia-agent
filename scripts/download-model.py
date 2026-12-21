"""Resumable bounded parallel download of the official Qwen GGUF, then SHA256 verify."""
import concurrent.futures
import hashlib
import json
import time
from pathlib import Path
import requests

ROOT=Path(__file__).resolve().parent.parent
runtime=ROOT/'.runtime'
runtime.mkdir(exist_ok=True)
name='Qwen3-4B-Q4_K_M.gguf'
target=runtime/name
meta=requests.get('https://huggingface.co/api/models/Qwen/Qwen3-4B-GGUF?blobs=true',timeout=30)
meta.raise_for_status()
info=next(x for x in meta.json()['siblings'] if x['rfilename']==name)
size=info['size']
expected=info['lfs']['sha256']
url='https://huggingface.co/Qwen/Qwen3-4B-GGUF/resolve/main/'+name
prefix=runtime/(name+'.prefix')
if target.exists() and target.stat().st_size<size and not prefix.exists():
    target.rename(prefix)
start=prefix.stat().st_size if prefix.exists() else 0
parts=runtime/'parts'
parts.mkdir(exist_ok=True)
chunk_size=16*1024*1024

def fetch(bounds):
    a,b=bounds
    p=parts/f'{a}-{b}.part'
    if p.exists() and p.stat().st_size==b-a+1:
        return p
    for attempt in range(4):
        try:
            r=requests.get(url,headers={'Range':f'bytes={a}-{b}'},timeout=(15,60))
            r.raise_for_status()
            if r.status_code!=206 or r.headers.get('Content-Range')!=f'bytes {a}-{b}/{size}' or len(r.content)!=b-a+1:
                raise ValueError('Range response did not match request')
            p.write_bytes(r.content)
            print(f'Downloaded range ending at {b+1}/{size}',flush=True)
            return p
        except (requests.RequestException,ValueError):
            if attempt==3: raise
            time.sleep(1+attempt)

if not target.exists() or target.stat().st_size!=size:
    bounds=[(a,min(a+chunk_size,size)-1) for a in range(start,size,chunk_size)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        files=list(pool.map(fetch,bounds))
    with target.open('wb') as out:
        for p in ([prefix] if prefix.exists() else [])+files:
            with p.open('rb') as src:
                while data:=src.read(4*1024*1024): out.write(data)
digest=hashlib.file_digest(target.open('rb'),'sha256').hexdigest()
if digest!=expected: raise RuntimeError('Model SHA256 mismatch')
record={'repo':'Qwen/Qwen3-4B-GGUF','file':name,'bytes':size,'sha256':digest,'verified':True}
(ROOT/'reports'/'model-integrity.json').write_text(json.dumps(record,indent=2))
print('Verified model SHA256:',digest,flush=True)
