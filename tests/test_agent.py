import json
from gaia_agent.agent import Agent, format_answer
from gaia_agent.config import Settings

class FakeModel:
    def __init__(self, responses):
        self.responses=iter(responses); self.calls=0
        self.usage={'prompt_tokens':0,'completion_tokens':0}
    def chat(self,*args,**kwargs):
        self.calls+=1
        return next(self.responses)

def call(name,args):
    return {'role':'assistant','content':None,'tool_calls':[{'id':'test','type':'function',
        'function':{'name':name,'arguments':json.dumps(args)}}]}

def test_tool_loop():
    m=FakeModel([call('calculate',{'expression':'7*6'}),{'role':'assistant','content':'42'}])
    r=Agent(m).solve('What is 7*6?')
    assert r['answer']=='42' and r['trace'][0]['result']=='42'
    assert r['model_calls']==2 and r['status']=='answered'

def test_tool_error_recovery():
    m=FakeModel([call('calculate',{'expression':'1/0'}),{'role':'assistant','content':'INSUFFICIENT_EVIDENCE'}])
    r=Agent(m).solve('A task')
    assert r['trace'][0]['status']=='error' and r['status']=='abstained'

def test_step_limit():
    m=FakeModel([call('reverse_text',{'text':'abc'})])
    assert Agent(m,Settings(max_steps=1)).solve('task')['status']=='step_limit'

def test_format_preserves_precision():
    assert format_answer('FINAL ANSWER: 001.20')=='001.20'
    assert format_answer('A, B')=='A, B'
    assert format_answer('<think>private</think>\nParis')=='Paris'

def test_exact_tool_reference_prevents_rewriting():
    m=FakeModel([call('reverse_text',{'text':'abcde'}),call('final_answer',{'source_id':'E1','answer':'cbaed'}),call('final_answer',{'source_id':'E1','answer':''})])
    r=Agent(m).solve('Reverse the text')
    assert r['answer']=='edcba' and r['steps']==3 and r['trace'][1]['status']=='error'

def test_invalid_evidence_reference_recovers():
    m=FakeModel([call('final_answer',{'source_id':'E999','answer':''}),
                 call('final_answer',{'source_id':'','answer':'INSUFFICIENT_EVIDENCE'})])
    r=Agent(m).solve('task')
    assert r['status']=='abstained' and r['trace'][0]['status']=='error'

def test_plain_text_tool_request_is_executed_not_submitted():
    m=FakeModel([{'role':'assistant','content':'final_answer\n{"answer":"42","source_id":""}'}])
    r=Agent(m).solve('task')
    assert r['answer']=='42' and r['trace'][0]['tool']=='final_answer'

def test_decoded_instruction_is_not_copied_as_answer():
    m=FakeModel([call('reverse_text',{'text':'.3+2 etaluclaC'}),
        call('final_answer',{'source_id':'E1','answer':''}),
        call('calculate',{'expression':'2+3'}),
        call('final_answer',{'source_id':'E3','answer':''})])
    r=Agent(m).solve('Decode this task and follow the instruction')
    assert r['answer']=='5' and r['trace'][1]['status']=='error'


def test_json_tool_wrapper_and_extra_closing_brace():
    m=FakeModel([{'role':'assistant','content':'{"name":"final_answer","arguments":{"answer":"42","source_id":""}}}'}])
    assert Agent(m).solve('task')['answer']=='42'


def test_prose_before_final_tool_and_refusal_calibration():
    m=FakeModel([{'role':'assistant','content':'My conclusion follows.\n final_answer\n{"answer":"42","source_id":""}'}])
    assert Agent(m).solve('task')['answer']=='42'
    assert format_answer('I cannot determine this from the evidence.')=='INSUFFICIENT_EVIDENCE'
    assert format_answer('Missing observations: INSUFFICIENT_EVIDENCE')=='INSUFFICIENT_EVIDENCE'


def test_factual_reference_is_provenance_not_copied_document(monkeypatch):
    monkeypatch.setattr('gaia_agent.agent.Tools.call',lambda self,name,args:'A long source passage supporting a short response')
    m=FakeModel([call('retrieve',{'url':'https://example.org'}),call('final_answer',{'source_id':'E1','answer':'Short response'})])
    assert Agent(m).solve('task')['answer']=='Short response'
