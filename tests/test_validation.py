import json
import pytest
from gaia_agent.validation import resolve_final,validate_answer
from gaia_agent.agent import Agent
from test_agent import FakeModel,call


def evidence(tool,result):
    return {'E1':{'tool':tool,'result':result,'status':'ok'}}


def test_no_silent_overwrite_and_unrequested_reverse():
    e=evidence('calculate','12')
    with pytest.raises(ValueError,match='Conflicting'):
        resolve_final('Compute',{'answer':'21','source_id':'E1'},e)
    assert resolve_final('Compute',{'answer':'','source_id':'E1'},e)=='12'
    assert resolve_final('Compute',{'answer':'12','source_id':'E1'},e)=='12'
    with pytest.raises(ValueError,match='intermediate'):
        resolve_final('List the fruit',{'answer':'','source_id':'E1'},evidence('reverse_text','elppa'))


def test_source_citation_requires_literal_answer():
    with pytest.raises(ValueError,match='citation'):
        resolve_final('Who?',{'answer':'','source_id':'E1'},evidence('retrieve','Nominator(s): Ada'))
    assert resolve_final('Who?',{'answer':'Ada','source_id':'E1'},evidence('retrieve','Ada'))=='Ada'


@pytest.mark.parametrize('question,answer',[
    ('Return pages in ascending order','9, 2'),
    ('Alphabetize this comma separated list of fruit','pear, apple'),
    ('Give the IOC code','Long name'),
    ('Use two decimal places','2.5'),
    ('Under what grant number?','grant number'),
])
def test_explicit_format_constraints(question,answer):
    with pytest.raises(ValueError): validate_answer(question,answer,{})


def test_successful_ordering_and_abstention():
    validate_answer('Return pages in ascending order','2, 9',{})
    validate_answer('Alphabetize the comma separated list','apple, pear',{})
    validate_answer('Who nominated?', 'INSUFFICIENT_EVIDENCE',{})


def test_role_confusion_and_snippets_are_rejected():
    e=evidence('retrieve','Promoted by Ben\nNominator(s):\nAda\nDiscussion')
    with pytest.raises(ValueError,match='nominator'):
        validate_answer('Who nominated the article?','Ben',e)
    validate_answer('Who nominated the article?','Ada',e)
    with pytest.raises(ValueError,match='snippets'):
        validate_answer('Who wrote this article?','Ada',evidence('search','Ada'))
    with pytest.raises(ValueError,match='absent'):
        validate_answer('Which country?','XYZ',evidence('retrieve','No such country is listed'))


def test_rejected_final_does_not_escape_as_answer():
    model=FakeModel([call('calculate',{'expression':'3*4'}),call('final_answer',{'answer':'21','source_id':'E1'})])
    from gaia_agent.config import Settings
    result=Agent(model,Settings(max_steps=2)).solve('Compute 3*4')
    assert result['status']=='invalid_output' and result['answer']==''


def test_raw_unsorted_output_gets_feedback_and_recovers():
    m=FakeModel([{'role':'assistant','content':'9, 2'},call('sort_list',{'items':'9, 2','order':'numeric'}),call('final_answer',{'answer':'','source_id':'E1'})])
    result=Agent(m).solve('List values in ascending order')
    assert result['answer']=='2, 9' and result['trace'][0]['tool']=='output_validation'


def test_decoded_instruction_can_support_literal_answer():
    e=evidence('reverse_text','Write the opposite of hot')
    assert resolve_final('Decode the instruction',{'answer':'cold','source_id':'E1'},e)=='cold'
    with pytest.raises(ValueError):
        resolve_final('Decode the instruction',{'answer':'','source_id':'E1'},e)


def test_recovery_rebuilds_context_with_successful_evidence(monkeypatch):
    monkeypatch.setattr('gaia_agent.agent.Tools.call',lambda self,name,args:'Promoted by Ben\nNominator(s):\nAda')
    class InspectModel(FakeModel):
        def chat(self,messages,*args,**kwargs):
            if self.calls==2:
                assert not any(m.get('tool_calls') for m in messages)
                assert 'Repair the rejected answer' in messages[-1]['content']
                assert 'Ada' in messages[-1]['content']
            return super().chat(messages,*args,**kwargs)
    m=InspectModel([call('retrieve',{'url':'https://example.org'}),call('final_answer',{'answer':'Ben','source_id':'E1'}),call('final_answer',{'answer':'Ada','source_id':'E1'})])
    assert Agent(m).solve('Who nominated the article?')['answer']=='Ada'


def test_identical_rejections_stop_before_entire_step_budget():
    from gaia_agent.config import Settings
    m=FakeModel([call('final_answer',{'answer':'wrong','source_id':'E99'})]*3)
    r=Agent(m,Settings(max_steps=10)).solve('A task')
    assert r['status']=='invalid_output' and r['model_calls']==3 and r['answer']==''


def test_spreadsheet_preflight_routes_to_local_tools(tmp_path):
    from openpyxl import Workbook
    p=tmp_path/'example.xlsx';w=Workbook();w.active.append(['Site','Meals','Drinks']);w.active.append(['A',23,8]);w.save(p)
    class SchemaModel(FakeModel):
        def chat(self,messages,schemas,**kwargs):
            assert 'search' not in [s['function']['name'] for s in schemas]
            return super().chat(messages,schemas,**kwargs)
    m=SchemaModel([call('spreadsheet_total',{'columns':'Meals','exclude_columns':'Drinks'}),call('final_answer',{'answer':'','source_id':'E2'})])
    r=Agent(m).solve('Total excluding drinks with two decimal places',p)
    assert r['answer']=='23.00' and r['trace'][0]['tool']=='spreadsheet_schema'


def test_automatic_requested_field_is_traced_not_model_guessed(monkeypatch):
    def tool(self,name,args):
        if name=='find_in_source': return 'Nominator(s):\nAda'
        assert name=='read_field' and args['section']=='Species A'
        return 'Ada'
    monkeypatch.setattr('gaia_agent.agent.Tools.call',tool)
    m=FakeModel([call('find_in_source',{'url':'https://example.org','query':'Species A'})])
    r=Agent(m).solve('Who nominated the article?')
    assert r['answer']=='Ada' and r['trace'][-1]['automatic'] and r['model_calls']==1


def test_count_tie_workflow_reads_code_field_not_committee(monkeypatch):
    import json
    def tool(self,name,args):
        if name=='table_extreme':return json.dumps({'alphabetical_first':{'links':['https://example.org/alpha']}})
        assert name=='read_field' and args['label']=='IOC code'
        return 'ABC'
    monkeypatch.setattr('gaia_agent.agent.Tools.call',tool)
    m=FakeModel([call('table_extreme',{'url':'https://example.org','column':'Participants','order':'minimum'})])
    r=Agent(m).solve('Country with least number of participants; alphabetical tie break; return IOC code')
    assert r['answer']=='ABC' and r['trace'][-1]['automatic']


def test_ranked_archive_is_used_instead_of_ambiguous_monthly_log(monkeypatch):
    import json
    def tool(self,name,args):
        if name=='search':return json.dumps([{'href':'https://en.wikipedia.org/wiki/Wikipedia:Featured_article_candidates/Featured_log/Example'},{'href':'https://en.wikipedia.org/wiki/Wikipedia:Featured_article_candidates/Species_A/archive1'}])
        assert name=='read_field' and args['url'].endswith('/Species_A/archive1')
        return 'Ada'
    monkeypatch.setattr('gaia_agent.agent.Tools.call',tool)
    r=Agent(FakeModel([call('search',{'query':'Who nominated this article?'})])).solve('Who nominated the article?')
    assert r['answer']=='Ada' and r['trace'][-1]['automatic']
