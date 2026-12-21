"""Inspect tracked paths/content without printing any matching credential values."""
import fnmatch
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parent.parent
BLOCKED=['.env','.env.*','*.pem','*.key','*.p12','*.pfx','credentials*.json',
         '.runtime/*','.venv/*','data/*','runs/*','secrets/*','.secrets/*']
KEYS=re.compile(rb'(?:hf_[A-Za-z0-9]{24,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-[A-Za-z0-9_-]{30,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)')

def tracked_files():
    names=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0')
    return [n for n in names if n]

def audit():
    findings=[]
    for name in tracked_files():
        if name!='.env.example' and any(fnmatch.fnmatch(name,p) or fnmatch.fnmatch(Path(name).name,p) for p in BLOCKED):
            findings.append((name,'private path tracked'))
        p=ROOT/name
        if p.is_symlink() or not p.resolve().is_relative_to(ROOT):
            findings.append((name,'unsafe source path'))
        elif p.is_file() and KEYS.search(p.read_bytes()):
            findings.append((name,'possible credential pattern'))
    return findings

if __name__=='__main__':
    problems=audit()
    for name,reason in problems: print(f'{name}: {reason}')
    print(f'Inspected {len(tracked_files())} tracked files; {len(problems)} findings.')
    raise SystemExit(bool(problems))
