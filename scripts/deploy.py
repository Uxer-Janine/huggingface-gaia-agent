"""Upload only explicitly allowed source files after local HF authentication."""
import argparse
from pathlib import Path
from huggingface_hub import HfApi
from dotenv import load_dotenv

load_dotenv()

p=argparse.ArgumentParser()
p.add_argument('--space',required=True)
p.add_argument('--sdk',choices=['gradio','static'],default='gradio')
args=p.parse_args()
api=HfApi()
username=api.whoami()['name']
if args.space.split('/')[0]!=username:
    raise SystemExit('Space owner must match authenticated user')
root=Path(__file__).resolve().parent.parent
if args.sdk=='static':
    raise SystemExit('Static code-only course acceptance is unconfirmed. Do not publish as a certified replacement.')
api.create_repo(args.space,repo_type='space',space_sdk=args.sdk,private=False,exist_ok=True)
api.upload_folder(repo_id=args.space,repo_type='space',folder_path=root,
    allow_patterns=['README.md','LICENSE','requirements*.txt','app.py',
                    'gaia_agent/*.py','tests/*.py','scripts/*.py','scripts/*.ps1','pytest.ini','.env.example','.gitignore','reports/*.md'])
print(f'https://huggingface.co/spaces/{args.space}/tree/main')
