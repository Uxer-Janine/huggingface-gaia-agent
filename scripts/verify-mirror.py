"""Compare canonical tracked Git bytes with a pinned public Static Space revision."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import subprocess
from huggingface_hub import HfApi
import requests


def main():
    repo='Makorre1/huggingface-gaia-agent'
    info=HfApi().space_info(repo,token=False)
    files=subprocess.check_output(['git','ls-files'],text=True).splitlines()
    def check(name):
        source=subprocess.check_output(['git','show','HEAD:'+name])
        response=requests.get(f'https://huggingface.co/spaces/{repo}/resolve/{info.sha}/{name}',timeout=45)
        return {'path':name,'matches':response.status_code==200 and hashlib.sha256(source).digest()==hashlib.sha256(response.content).digest(),'http_status':response.status_code}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        checks=list(pool.map(check,files))
    result={'github_revision':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        'space_revision':info.sha,'tracked_files':len(files),'matching_files':sum(x['matches'] for x in checks),
        'mismatches':[x for x in checks if not x['matches']]}
    out=Path('.runtime/sync-verification.json');out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
    return 0 if not result['mismatches'] else 1

if __name__=='__main__': raise SystemExit(main())
