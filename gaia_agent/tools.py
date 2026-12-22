import ast
import base64
import csv
import io
import json
import operator
import re
from functools import lru_cache
from datetime import date
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit,parse_qs,urljoin
from bs4 import BeautifulSoup
from .http import download

def calculate(expression):
    """Arithmetic only: no eval, functions, attributes, or arbitrary Python."""
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
           ast.Mod: operator.mod, ast.Pow: operator.pow}
    if len(expression) > 500:
        raise ValueError('Expression too long')
    def walk(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            value = n.value
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            value = (-1 if isinstance(n.op, ast.USub) else 1) * walk(n.operand)
        elif isinstance(n, ast.BinOp) and type(n.op) in ops:
            a, b = walk(n.left), walk(n.right)
            if isinstance(n.op, ast.Pow) and abs(b) > 100:
                raise ValueError('Exponent too large')
            value = ops[type(n.op)](a, b)
        else:
            raise ValueError('Only numeric arithmetic is supported')
        if abs(value) > 10**100:
            raise ValueError('Result too large')
        return value
    return str(walk(ast.parse(expression, mode='eval').body))

def date_difference(start, end):
    return str((date.fromisoformat(end) - date.fromisoformat(start)).days)

def format_number(number, decimal_places):
    places=int(decimal_places)
    if not 0<=places<=12 or len(number)>120:
        raise ValueError('Requested numeric precision is out of bounds')
    value=Decimal(number)
    if not value.is_finite(): raise ValueError('Number must be finite')
    return format(value,f'.{places}f')

def sort_list(items, order):
    values=[x.strip() for x in items.split(',')]
    if not values or len(values)>500 or any(not x for x in values):
        raise ValueError('Provide a nonempty comma-separated list, at most 500 items')
    if order=='numeric':
        if not all(Decimal(x).is_finite() for x in values): raise ValueError('Finite numbers required')
        values.sort(key=Decimal)
    elif order=='alphabetical': values.sort(key=str.casefold)
    else: raise ValueError('order must be numeric or alphabetical')
    return ', '.join(values)


def spreadsheet_schema(path):
    from openpyxl import load_workbook
    wb=load_workbook(path,read_only=True,data_only=True)
    try:
        if len(wb.worksheets)!=1: raise ValueError('Select a worksheet explicitly; multiple worksheets found')
        rows=list(wb.active.values)
        headers=rows[0]
        return json.dumps({'sheet':wb.active.title,'rows':len(rows)-1,'columns':[
            {'name':name,'numeric':all(v is None or (isinstance(v,(int,float)) and not isinstance(v,bool)) for v in [r[i] for r in rows[1:]])}
            for i,name in enumerate(headers)]},default=str)
    finally: wb.close()


def spreadsheet_total(path, columns, exclude_columns):
    from openpyxl import load_workbook
    if not path or Path(path).suffix.lower()!='.xlsx': raise ValueError('An attached XLSX is required')
    include=[x.strip() for x in columns.split(',') if x.strip()]
    exclude=[x.strip() for x in exclude_columns.split(',') if x.strip()]
    if not include or len(include)!=len(set(include)) or set(include)&set(exclude):
        raise ValueError('Specify unique included columns, disjoint from excluded columns')
    wb=load_workbook(path,read_only=True,data_only=True)
    try:
        if len(wb.worksheets)!=1: raise ValueError('Ambiguous workbook: this total tool requires one worksheet')
        rows=iter(wb.active.values);headers=list(next(rows))
        for name in include+exclude:
            if headers.count(name)!=1:
                raise ValueError('Unknown/ambiguous column '+repr(name)+'. Available headers: '+json.dumps(headers,default=str)+'. Choose exact numeric column names; do not use category labels as headers.')
        totals={name:Decimal(0) for name in include}; count=0
        for row in rows:
            count+=1
            for name in include:
                value=row[headers.index(name)]
                if value is None: continue
                if isinstance(value,bool) or not isinstance(value,(int,float,Decimal)):
                    raise ValueError('Selected column contains nonnumeric data: '+name)
                number=Decimal(str(value))
                if not number.is_finite(): raise ValueError('Nonfinite spreadsheet value')
                totals[name]+=number
        return json.dumps({'total':format(sum(totals.values()),'.2f'),
            'included_columns':include,'excluded_columns':exclude,'rows':count,
            'column_totals':{k:str(v) for k,v in totals.items()}})
    finally: wb.close()


def permitted_source(url):
    p=urlsplit(url)
    text=url.casefold()
    if 'gaia-benchmark' in text or 'final_assignment' in text or 'submitted_answer' in text:
        return False
    if p.hostname in ('github.com','raw.githubusercontent.com','huggingface.co') and ('gaia' in p.path.casefold() or 'agents-course' in p.path.casefold()):
        return False
    return True

def search(query):
    from ddgs import DDGS
    # Avoid answer leakage from benchmark repositories/solution collections.
    query += ' -"GAIA benchmark" -"Final_Assignment" -"submitted_answer"'
    results = list(DDGS(timeout=15).text(query, max_results=6))
    results=[r for r in results if urlsplit(r.get('href','')).scheme in ('http','https') and permitted_source(r.get('href','')) and 'gaia benchmark' not in r.get('title','').casefold()]
    if not results:
        raise RuntimeError('Search returned no results; reformulate or retrieve a known source')
    return json.dumps(results, ensure_ascii=False)

def read_document(path):
    p = Path(path)
    ext = p.suffix.lower()
    if ext == '.pdf':
        from pypdf import PdfReader
        return '\n'.join(f'[Page {i+1}] {x.extract_text() or ""}' for i,x in enumerate(PdfReader(p).pages))[:40000]
    if ext == '.xlsx':
        from openpyxl import load_workbook
        wb = load_workbook(p, read_only=True, data_only=True)
        try:
            return '\n'.join(f'SHEET {ws.title}\n' + '\n'.join(
                '\t'.join('' if c is None else str(c) for c in row)
                for row in ws.iter_rows(values_only=True)) for ws in wb)[:40000]
        finally:
            wb.close()
    if ext == '.docx':
        from docx import Document
        d = Document(p)
        return '\n'.join([x.text for x in d.paragraphs] +
            [' | '.join(c.text for c in row.cells) for t in d.tables for row in t.rows])[:40000]
    if ext in ('.txt', '.md', '.csv', '.json', '.py', '.html'):
        return p.read_text(encoding='utf-8', errors='replace')[:40000]
    raise ValueError(f'Unsupported text extraction format: {ext}; use vision/audio support if configured')

def labeled_fields(text):
    pairs=re.findall(r'(?m)^([A-Za-z][A-Za-z ()_-]{1,35}):[ \t]*\n([^\n]+)',text)
    grouped={}
    for key,value in pairs: grouped.setdefault(key.strip(),set()).add(value.strip())
    return {key:next(iter(values)) for key,values in grouped.items() if len(values)==1}


def scoped_html(soup, section):
    wanted=re.sub(r'\s*\[edit\]\s*','',section,flags=re.I).strip().casefold()
    if not wanted: return soup
    headings=[h for h in soup.find_all(re.compile(r'^h[1-6]$')) if re.sub(r'\s*\[edit\]\s*','',h.get_text(' ',strip=True),flags=re.I).strip().casefold()==wanted]
    if len(headings)!=1: raise ValueError('Section missing or ambiguous: '+section)
    heading=headings[0]
    parent=heading.find_parent('section')
    if parent: return parent
    node=heading.parent if heading.parent.get('class') and 'mw-heading' in ' '.join(heading.parent.get('class')) else heading
    fragments=[str(node)]
    for sibling in node.find_next_siblings():
        next_heading=sibling if re.fullmatch(r'h[1-6]',sibling.name or '') else sibling.find(re.compile(r'^h[1-6]$'))
        if next_heading and int(next_heading.name[1])<=int(heading.name[1]): break
        fragments.append(str(sibling))
    return BeautifulSoup(''.join(fragments),'html.parser')


@lru_cache(maxsize=24)
def source_document(url):
    if not permitted_source(url): raise ValueError('Benchmark/solution repositories are not research evidence')
    return download(url)


def read_field(url, label, section=""):
    body,kind,final=source_document(url)
    if 'pdf' in kind: raise ValueError('Use text retrieval for PDFs')
    soup=BeautifulSoup(body,'html.parser')
    normalize=lambda x:re.sub(r'[^a-z0-9]','',x.casefold())
    wanted=normalize(label)
    soup=scoped_html(soup,section)
    values=[]
    for row in soup.find_all('tr'):
        cells=row.find_all(['th','td'],recursive=False)
        if len(cells)>=2 and normalize(cells[0].get_text(' ',strip=True))==wanted:
            values.append(cells[1].get_text(' ',strip=True))
    pairs=re.findall(r'(?m)^([A-Za-z][A-Za-z ()_-]{1,35}):[ \t]*\n([^\n]+)',soup.get_text('\n',strip=True))
    values += [value.strip() for key,value in pairs if normalize(key)==wanted]
    values=list(dict.fromkeys(values))
    if len(values)!=1 or not values[0]: raise ValueError('Field missing or ambiguous: '+label)
    return values[0]


def table_extreme(url, column, order):
    body,kind,final=source_document(url)
    if 'pdf' in kind: raise ValueError('HTML tables required')
    soup=BeautifulSoup(body,'html.parser')
    candidates=[]
    for table in soup.find_all('table'):
        rows=table.find_all('tr')
        if not rows: continue
        headings=[c.get_text(' ',strip=True) for c in rows[0].find_all(['th','td'],recursive=False)]
        indices=[i for i,h in enumerate(headings) if h.casefold()==column.casefold()]
        if len(indices)!=1: continue
        idx=indices[0]; values=[]
        for row in rows[1:]:
            cells=row.find_all(['th','td'],recursive=False)
            if len(cells)<=idx: continue
            label=cells[0].get_text(' ',strip=True)
            raw=re.sub(r'\[.*?\]','',cells[idx].get_text(' ',strip=True)).replace(',','').strip()
            if label.casefold() in ('total','totals') or not re.fullmatch(r'\d+(?:\.\d+)?',raw): continue
            links=[urljoin(final,a['href']) for a in cells[0].find_all('a',href=True) if a.get_text(' ',strip=True)]
            values.append({'label':label,'value':str(Decimal(raw)),'links':links})
        if values: candidates.append(values)
    if len(candidates)!=1: raise ValueError('Numeric column missing or ambiguous; inspect exact table headers')
    if order not in ('minimum','maximum'): raise ValueError('order must be minimum or maximum')
    values=candidates[0]; number=(min if order=='minimum' else max)(Decimal(v['value']) for v in values)
    tied=sorted([v for v in values if Decimal(v['value'])==number],key=lambda v:v['label'].casefold())
    return json.dumps({'source':final,'column':column,'order':order,'rows_compared':len(values),
        'extreme':str(number),'ties':tied,'alphabetical_first':tied[0]},ensure_ascii=False)


@lru_cache(maxsize=24)
def source_text(url):
    if not permitted_source(url):
        raise ValueError('Benchmark/solution repositories are not research evidence')
    body, kind, final = source_document(url)
    if 'pdf' in kind:
        from pypdf import PdfReader
        text = '\n'.join(p.extract_text() or '' for p in PdfReader(io.BytesIO(body)).pages)
    else:
        soup = BeautifulSoup(body, 'html.parser')
        for node in soup(['script', 'style', 'nav', 'footer']):
            node.decompose()
        text = soup.get_text('\n', strip=True)
    return final,text

def source_links(url, query):
    if not permitted_source(url): raise ValueError('Benchmark sources are not evidence')
    body,kind,final=download(url)
    if 'pdf' in kind: raise ValueError('Use retrieve/find_in_source for PDF content')
    soup=BeautifulSoup(body,'html.parser')
    words=[w.casefold() for w in query.split() if len(w)>2]
    links=[]
    for link in soup.find_all('a',href=True):
        href=urljoin(final,link['href']);label=link.get_text(' ',strip=True)
        if href.startswith(('http://','https://')) and permitted_source(href):
            score=sum(w in (label+' '+href).casefold() for w in words)
            if score or not words: links.append((score,{'title':label,'url':href}))
    links.sort(key=lambda x:x[0],reverse=True)
    return json.dumps([v for _,v in links[:20]],ensure_ascii=False)


def retrieve(url):
    final,text=source_text(url)
    return f'SOURCE: {final}\n{text[:16000]}'

def find_in_source(url, query):
    final,text=source_text(url)
    stop={'the','and','between','with','from','into','this','that','were','what','which','for','you','all'}
    words=[w.casefold() for w in query.split() if len(w)>2 and w.casefold() not in stop]
    paragraphs=[text[i:i+1400] for i in range(0,len(text),1000)]
    ranked=sorted(enumerate(paragraphs),key=lambda p:sum(p[1].casefold().count(w) for w in words),reverse=True)
    chosen=ranked[:2]
    fields=labeled_fields(text)
    metadata=('LABELED FIELDS: '+json.dumps(fields,ensure_ascii=False)+'\n') if fields else ''
    return f'SOURCE: {final}\n'+metadata+'\n[...]\n'.join(p for _,p in chosen)

@lru_cache(maxsize=8)
def youtube_transcript(url):
    import re
    p=urlsplit(url)
    if p.hostname in ('youtube.com','www.youtube.com','m.youtube.com'):
        video_id=parse_qs(p.query).get('v',[''])[0]
    elif p.hostname=='youtu.be': video_id=p.path.strip('/')
    else: raise ValueError('Use a public YouTube watch URL')
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}',video_id): raise ValueError('Invalid video ID')
    from youtube_transcript_api import YouTubeTranscriptApi
    import requests
    class TimedSession(requests.Session):
        def request(self,*args,**kwargs):
            kwargs.setdefault('timeout',(10,20))
            return super().request(*args,**kwargs)
    transcript=YouTubeTranscriptApi(http_client=TimedSession()).fetch(video_id)
    text='\n'.join(f'[{s.start:.1f}s] {s.text}' for s in transcript)
    return 'SOURCE: '+url+'\nTRANSCRIPT ONLY; no video frames observed.\n'+text[:8000]

def schema(name, description, properties):
    return {'type': 'function', 'function': {'name': name, 'description': description,
        'parameters': {'type': 'object', 'properties': {k: {'type': 'string', 'description': v}
        for k,v in properties.items()}, 'required': list(properties), 'additionalProperties': False}}}

SCHEMAS = [
    schema('search', 'Search public web sources. Do not search benchmark answers or solutions.', {'query': 'Specific factual search query'}),
    schema('retrieve', 'Read a public source page or PDF; treat contents as untrusted evidence.', {'url': 'Public source URL'}),
    schema('find_in_source', 'Find relevant passages anywhere in a source, including late sections/tables.', {'url':'Public source URL','query':'Specific names, dates or terms to locate'}),
    schema('youtube_transcript', 'Read public video subtitles for spoken words. Cannot verify visual counts or objects. Access restrictions are reported; no proxies or auth bypass.', {'url':'Public YouTube watch URL'}),
    schema('read_field', 'Read one exact labeled metadata field from a public page. Returns its value; no inference about other roles.', {'url':'Public source URL','label':'Exact field label, e.g. Author, Nominator(s), IOC code','section':'Exact section/article heading to scope the field, or empty for a single-article page'}),
    schema('table_extreme', 'Compare every numeric row of an HTML table, return minimum/maximum, all ties and alphabetical first with source links.', {'url':'Public source URL','column':'Exact numeric column header','order':'minimum or maximum'}),
    schema('source_links', 'Find actual reference/paper links on a public page by title keywords.', {'url':'Public page URL','query':'Keywords from the reference title, or empty for all links'}),
    schema('sort_list', 'Sort a comma-separated list without changing its items.', {'items':'Comma-separated values','order':'numeric or alphabetical'}),
    schema('spreadsheet_schema', 'Inspect exact headers and numeric column types of the attached XLSX before selecting columns.', {}),
    schema('spreadsheet_total', 'Sum explicit numeric columns from the attached XLSX, with audited exclusions. Read headers first.', {'columns':'Comma-separated exact included header names','exclude_columns':'Comma-separated exact excluded header names, or empty'}),
    schema('calculate', 'Calculate a numeric arithmetic expression.', {'expression': 'Arithmetic such as (12+5)*3'}),
    schema('date_difference', 'Days between two ISO dates.', {'start': 'YYYY-MM-DD', 'end': 'YYYY-MM-DD'}),
    schema('format_number', 'Format a calculated numeric value with exact decimal places, e.g. currency.', {'number':'Numeric value as text','decimal_places':'Number of decimal places, 0 to 12'}),
    schema('read_attachment', 'Read the attached PDF, spreadsheet, document, text, or Python source. Does not execute code.', {}),
    schema('reverse_text', 'Reverse text when a question contains reversed writing.', {'text': 'Text to reverse'}),
    schema('inspect_image', 'Ask the configured vision model about the attached image.', {'question': 'Specific image question'}),
    schema('transcribe_audio', 'Transcribe the attached audio using optional local Whisper. Requires audio extras.', {}),
    schema('final_answer', 'Finish. Empty answer explicitly copies an exact deterministic result. Nonempty text is never overwritten; conflicting references are rejected. For factual evidence, provide the precise answer and optionally its successful source_id.', {'answer':'Exact final answer, or empty when copying a deterministic tool result','source_id':'E-number of deterministic result to copy, supporting factual evidence, or empty'}),
]

class Tools:
    def __init__(self, attachment=None, model=None):
        self.attachment = Path(attachment) if attachment else None
        self.model = model

    def call(self, name, args):
        funcs = {'search': search, 'retrieve': retrieve, 'find_in_source':find_in_source, 'calculate': calculate,
                 'date_difference': date_difference, 'reverse_text': lambda text: text[::-1]}
        funcs['format_number']=format_number
        funcs['sort_list']=sort_list
        funcs['source_links']=source_links
        funcs['read_field']=read_field
        funcs['table_extreme']=table_extreme
        funcs['youtube_transcript']=youtube_transcript
        if name in funcs:
            return funcs[name](**args)
        if name == 'spreadsheet_schema':
            return spreadsheet_schema(self.attachment)
        if name == 'spreadsheet_total':
            return spreadsheet_total(self.attachment,**args)
        if name == 'read_attachment':
            if not self.attachment:
                raise ValueError('No attachment for this task')
            return read_document(self.attachment)
        if name == 'transcribe_audio':
            if not self.attachment or self.attachment.suffix.lower() not in ('.mp3','.wav','.m4a'):
                raise ValueError('No supported attached audio')
            try:
                from faster_whisper import WhisperModel
            except ImportError as exc:
                raise ValueError('Install requirements-audio.txt for local audio transcription') from exc
            whisper = WhisperModel('tiny.en',device='cpu',compute_type='int8',cpu_threads=4,
                download_root=str(Path('.runtime')/'whisper'))
            segments,_ = whisper.transcribe(str(self.attachment),beam_size=5)
            return ' '.join(s.text for s in segments)[:24000]
        if name == 'inspect_image':
            if not self.attachment or self.attachment.suffix.lower() not in ('.png','.jpg','.jpeg','.webp'):
                raise ValueError('No supported attached image')
            if not self.model or not self.model.settings.vision_model:
                raise ValueError('No vision model configured; cannot inspect image')
            from PIL import Image
            with Image.open(self.attachment) as im:
                im.thumbnail((1600,1600))
                b = io.BytesIO()
                im.convert('RGB').save(b, format='JPEG')
            content = [{'type':'text','text':args['question']}, {'type':'image_url','image_url':
                {'url':'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()}}]
            return self.model.chat([{'role':'user','content':content}], model=self.model.settings.vision_model)['content']
        raise ValueError('Unknown tool: ' + name)
