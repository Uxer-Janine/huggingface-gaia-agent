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
