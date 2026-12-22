import pytest
from gaia_agent.tools import calculate, date_difference, read_document, Tools
from gaia_agent.http import public_url

def test_arithmetic():
    assert calculate('(10+2)*3/4')=='9.0'
    assert date_difference('2024-02-28','2024-03-01')=='2'

@pytest.mark.parametrize('expression',["__import__('os').getcwd()",'2**10000000','[1]*1000000','True+1'])
def test_calculator_rejects_code(expression):
    with pytest.raises(ValueError): calculate(expression)

@pytest.mark.parametrize('url',['http://127.0.0.1/','file:///tmp/a','http://user:pass@example.com'])
def test_private_retrieval_blocked(url):
    with pytest.raises(ValueError): public_url(url)

def test_xlsx(tmp_path):
    from openpyxl import Workbook
    p=tmp_path/'sheet.xlsx'; w=Workbook(); w.active.append(['Food','Sales']); w.active.append(['Soup',12]); w.save(p)
    assert 'Soup\t12' in read_document(p)

def test_docx(tmp_path):
    from docx import Document
    p=tmp_path/'note.docx'; d=Document(); d.add_paragraph('evidence'); d.save(p)
    assert 'evidence' in read_document(p)

def test_python_not_executed(tmp_path):
    p=tmp_path/'task.py'; p.write_text("raise RuntimeError('not executed')")
    assert 'RuntimeError' in read_document(p)

def test_image_requires_configuration(tmp_path):
    with pytest.raises(ValueError,match='vision'): Tools(tmp_path/'image.png').call('inspect_image',{'question':'what?'})

def test_numeric_precision_and_research_boundary():
    from gaia_agent.tools import format_number,permitted_source
    assert format_number('123.4','2')=='123.40'
    assert not permitted_source('https://huggingface.co/datasets/gaia-benchmark/GAIA')
    assert not permitted_source('https://github.com/student/gaia-agent/answers.json')
    assert permitted_source('https://www.universetoday.com/astronomy')

def test_focused_source_selection(monkeypatch):
    import gaia_agent.tools as t
    text=('irrelevant material '*200)+'\nneedle target evidence\n'+('other material '*200)
    monkeypatch.setattr(t,'source_text',lambda url:(url,text))
    result=t.find_in_source('https://example.com','needle target')
    assert 'needle target evidence' in result and len(result)<3000

def test_transcript_rejects_unrelated_urls():
    from gaia_agent.tools import youtube_transcript
    with pytest.raises(ValueError): youtube_transcript('http://127.0.0.1/private')


def test_selected_spreadsheet_total_and_exclusions(tmp_path):
    import json
    from openpyxl import Workbook
    from gaia_agent.tools import spreadsheet_total
    from gaia_agent.validation import validate_answer
    p=tmp_path/'sales.xlsx';w=Workbook();w.active.append(['Place','Meals','Drinks']);w.active.append(['A',12.5,4]);w.active.append(['B',7.25,3]);w.save(p)
    result=spreadsheet_total(p,'Meals','Drinks');data=json.loads(result)
    assert data['total']=='19.75' and data['excluded_columns']==['Drinks']
    evidence={'E1':{'tool':'spreadsheet_total','status':'ok','result':result}}
    validate_answer('Total, excluding drinks, with two decimal places','19.75',evidence,p)
    with pytest.raises(ValueError,match='match'):
        validate_answer('Total excluding drinks','26.75',evidence,p)
    with pytest.raises(ValueError,match='Available headers') as exc:
        spreadsheet_total(p,'Food','Drinks')
    assert 'Meals' in str(exc.value)
    with pytest.raises(ValueError): spreadsheet_total(p,'Meals, Meals','Drinks')
    with pytest.raises(ValueError): spreadsheet_total(p,'Meals','Meals')


def test_sort_lists_and_actual_reference_links(monkeypatch):
    from gaia_agent.tools import sort_list,source_links
    assert sort_list('12, 3, 8','numeric')=='3, 8, 12'
    assert sort_list('Pear, apple','alphabetical')=='apple, Pear'
    monkeypatch.setattr('gaia_agent.tools.download',lambda url:(b'<a href="/papers/study.pdf">Research paper</a>','text/html',url))
    assert 'https://example.org/papers/study.pdf' in source_links('https://example.org/news','paper')


def test_structured_field_distinguishes_roles_and_rejects_ambiguity(monkeypatch):
    import gaia_agent.tools as t
    monkeypatch.setattr(t,'source_document',lambda url:(b'<p>Promoted by Ben</p><p>Nominator(s):<a>Ada</a></p>','text/html',url))
    assert t.read_field('https://example.org','Nominator(s)')=='Ada'
    monkeypatch.setattr(t,'source_document',lambda url:(b'<p>Author:<b>Ada</b></p><p>Author:<b>Ben</b></p>','text/html',url))
    with pytest.raises(ValueError,match='ambiguous'):t.read_field('https://example.org','Author')


def test_extreme_counts_every_row_ignores_total_and_breaks_name_tie(monkeypatch):
    import json
    import gaia_agent.tools as t
    body=b'<table><tr><th>Country</th><th>Participants</th></tr><tr><td>Zulu</td><td>1</td></tr><tr><td><a href="/alpha">Alpha</a></td><td>1</td></tr><tr><td>Beta</td><td>8</td></tr><tr><td>Total</td><td>10</td></tr></table>'
    monkeypatch.setattr(t,'source_document',lambda url:(body,'text/html',url))
    r=json.loads(t.table_extreme('https://example.org','Participants','minimum'))
    assert r['rows_compared']==3 and len(r['ties'])==2
    assert r['alphabetical_first']['label']=='Alpha' and r['alphabetical_first']['links']==['https://example.org/alpha']
    assert json.loads(t.table_extreme('https://example.org','Participants','maximum'))['extreme']=='8'


def test_noc_field_is_read_as_metadata_not_guessed(monkeypatch):
    import gaia_agent.tools as t
    monkeypatch.setattr(t,'source_document',lambda url:(b'<table><tr><th>NOC</th><td>ABC</td></tr></table>','text/html',url))
    assert t.read_field('https://example.org','NOC')=='ABC'


def test_metadata_scoping_and_ambiguous_annotations(monkeypatch):
    import gaia_agent.tools as t
    body=b'<section><h3>Species A</h3><p>Nominator(s):<b>Ada</b></p></section><section><h3>Species B</h3><p>Nominator(s):<b>Ben</b></p></section>'
    monkeypatch.setattr(t,'source_document',lambda url:(body,'text/html',url))
    with pytest.raises(ValueError):t.read_field('https://example.org','Nominator(s)')
    assert t.read_field('https://example.org','Nominator(s)','Species A')=='Ada'
    assert t.labeled_fields('Author:\nAda\nAuthor:\nBen')=={}
