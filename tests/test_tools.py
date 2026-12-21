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
