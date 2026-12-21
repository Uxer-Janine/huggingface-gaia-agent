import json
import os
import re
from pathlib import Path
from dotenv import load_dotenv
from .http import download, session

load_dotenv()

API = 'https://agents-course-unit4-scoring.hf.space'

def questions():
    r = session().get(API+'/questions', timeout=30)
    r.raise_for_status()
    items = r.json()
    if not isinstance(items,list) or len({x['task_id'] for x in items}) != len(items):
        raise ValueError('Invalid question set')
    return items

def attachment(item, directory):
    if not item.get('file_name'):
        return None
    task_id = item['task_id']
    if not re.fullmatch(r'[0-9a-f-]{36}',task_id):
        raise ValueError('Invalid task ID')
    suffix = Path(item['file_name']).suffix.lower()
    if suffix not in ('.png','.jpg','.jpeg','.webp','.mp3','.wav','.mp4','.xlsx','.pdf','.docx','.txt','.py','.csv'):
        raise ValueError('Unsupported attachment extension')
    p = Path(directory) / (task_id+suffix)
    p.parent.mkdir(parents=True,exist_ok=True)
    if not p.exists():
        # Optional user-authorized originals, copied privately from the gated
        # dataset. Never load metadata/parquet files containing answer labels.
        originals = os.getenv('GAIA_ATTACHMENTS_DIR')
        source = Path(originals)/(task_id+suffix) if originals else None
        if source and source.is_file():
            body=source.read_bytes()
        else:
            body,_,_ = download(API+'/files/'+task_id)
        p.write_bytes(body)
    return p

def prepare(username, code_url, records, expected_ids):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]*',username):
        raise ValueError('An authenticated HF username is required')
    pattern = r'https://huggingface\.co/spaces/'+re.escape(username)+r'/[A-Za-z0-9_.-]+/tree/main'
    if not re.fullmatch(pattern,code_url):
        raise ValueError('Use your real public Space /tree/main URL')
    ids = [r['task_id'] for r in records]
    if len(ids)!=len(set(ids)) or set(ids)!=set(expected_ids):
        raise ValueError('Missing, duplicate or unexpected task IDs')
    if any(r['status']!='answered' or not r['answer'].strip() for r in records):
        raise ValueError('All tasks must have nonempty answers; resolve failed or abstained tasks first')
    return {'username':username,'agent_code':code_url,'answers':[
        {'task_id':r['task_id'],'submitted_answer':r['answer']} for r in records]}

def submit(payload, approved=False):
    if not approved:
        raise PermissionError('Explicit final submission approval is required')
    # No POST retries: an uncertain response must be reconciled before resubmission.
    r = session().post(API+'/submit',json=payload,timeout=(10,90))
    r.raise_for_status()
    return r.json()
