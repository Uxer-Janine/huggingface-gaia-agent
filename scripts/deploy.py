"""Mirror tracked public source to an existing free Static HF Space. Never changes hardware."""
import argparse
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path
import zipfile
from huggingface_hub import HfApi, CommitOperationAdd
from dotenv import load_dotenv

ROOT=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('audit_public',ROOT/'scripts/audit-public.py')
audit_public=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit_public)

def manifest():
    if subprocess.run(['git','diff','--quiet','HEAD','--'],cwd=ROOT).returncode:
        raise ValueError('Commit reviewed source changes before synchronization')
    errors=audit_public.audit()
    if errors: raise ValueError('Public source audit failed: '+str(errors))
    return {n:hashlib.sha256(source_bytes(n)).hexdigest() for n in audit_public.tracked_files()}

def source_bytes(name):
    return subprocess.check_output(['git','show','HEAD:'+name],cwd=ROOT)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--space',default='Makorre1/huggingface-gaia-agent')
    p.add_argument('--push',action='store_true',help='Upload source after verifying the existing Space is public and static')
    p.add_argument('--archive',help='Create an audited tracked-source ZIP for manual upload/review')
    args=p.parse_args()
    files=manifest()
    revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    if args.archive:
        dest=Path(args.archive);dest.parent.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
            for name in files: z.writestr(name,source_bytes(name))
        print(f'Wrote {len(files)} audited source files to {dest}')
    if not args.push:
        print(json.dumps({'source_revision':revision,'file_count':len(files),'mode':'dry-run','files':files},indent=2))
        return
    load_dotenv(ROOT/'.env')
    api=HfApi()
    user=api.whoami()['name']
    if args.space.split('/')[0]!=user: raise ValueError('Space owner must match authenticated user')
    info=api.space_info(args.space)
    if info.private or info.sdk!='static':
        raise ValueError('KES 0 source mirroring requires an existing public Static Space')
    operations=[CommitOperationAdd(path_in_repo=n,path_or_fileobj=source_bytes(n)) for n in files]
    result=api.create_commit(args.space,repo_type='space',operations=operations,
        commit_message='Sync GitHub source '+revision[:12])
    print(result.commit_url)
    print(f'https://huggingface.co/spaces/{args.space}/tree/main')

if __name__=='__main__': main()
