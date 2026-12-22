"""Validate output contracts and provenance, without benchmark answers or labels."""
import json
import re
from decimal import Decimal, InvalidOperation

DETERMINISTIC = {'calculate', 'date_difference', 'format_number', 'reverse_text',
                 'sort_list', 'spreadsheet_total', 'read_field'}
OBSERVATIONS = {'retrieve', 'find_in_source', 'read_attachment', 'transcribe_audio',
                'inspect_image', 'youtube_transcript', 'spreadsheet_total', 'read_field', 'table_extreme'}


def exact_result(event):
    if event['tool'] == 'spreadsheet_total':
        return str(json.loads(event['result'])['total'])
    return str(event['result']).strip()


def resolve_final(question, args, evidence):
    """Empty answer explicitly requests copying; nonempty text is never overwritten."""
    answer = str(args.get('answer', '')).strip()
    ref = args.get('source_id', '')
    if not ref:
        if not answer:
            raise ValueError('Provide answer text, or an explicit deterministic reference to copy')
        return answer
    event = evidence.get(ref)
    if not event or event.get('status') != 'ok':
        raise ValueError('source_id must identify successful evidence')
    if event['tool'] not in DETERMINISTIC:
        if event['tool'] not in OBSERVATIONS:
            raise ValueError('Cite retrieved source content or attachment observations, not search snippets or link lists')
        if not answer:
            raise ValueError('A source citation requires literal answer text; documents are not copied')
        return answer
    result = exact_result(event)
    if event['tool'] == 'reverse_text':
        if not re.search(r'\breverse\b|reverse_text', question, re.I):
            if answer and answer != result and re.search(r'\b(write|return|answer|calculate)\b',result,re.I):
                return answer
            raise ValueError('Decoded text is intermediate evidence; provide the answer to its instruction as nonempty text, not a copy of the decoded instruction')
    if answer and answer != result:
        raise ValueError('Conflicting answer and deterministic reference. Nothing was overwritten. Correct the reference or answer; use empty answer only for intentional copying')
    return answer or result


def validate_answer(question, answer, evidence, attachment=None):
    if answer == 'INSUFFICIENT_EVIDENCE':
        return
    q = question.casefold()
    success = [e for e in evidence.values() if e.get('status') == 'ok']
    observations = [e for e in success if e['tool'] in OBSERVATIONS]
    if re.search(r'\bfinal_answer\b|"(?:arguments|tool_calls)"\s*:', answer):
        raise ValueError('Unexecuted tool protocol is not a final answer')
    if len(answer.split()) >= 2 and answer.casefold().strip(' .:') in q:
        raise ValueError('Answer repeats a question label or format example; supply the requested value')
    if re.search(r'\b(ascending order|increasing order)\b', q):
        try:
            values = [Decimal(x.strip()) for x in answer.split(',')]
            if not all(x.is_finite() for x in values) or values != sorted(values):
                raise ValueError('Numeric list must be in ascending order; use sort_list')
        except InvalidOperation as exc:
            raise ValueError('Return only a comma-delimited numeric list in ascending order') from exc
    if ('alphabetize' in q or 'alphabetical order' in q) and re.search(r'comma|list of', q):
        items = [x.strip() for x in answer.split(',')]
        if any(not x for x in items) or items != sorted(items, key=str.casefold):
            raise ValueError('Comma-separated items must be alphabetized; use sort_list')
    if 'ioc' in q and 'code' in q and not re.fullmatch(r'[A-Z]{3}', answer):
        raise ValueError('Return only the three-letter IOC code')
    if 'two decimal places' in q and not re.fullmatch(r'-?\d+\.\d{2}', answer):
        raise ValueError('Return a number with exactly two decimal places, without prose')
    if re.search(r'\b(award|grant) number\b', q) and not re.search(r'\d', answer):
        raise ValueError('An award/grant identifier must contain its identifying digits, not a field label')
    if attachment and str(attachment).lower().endswith('.xlsx') and re.search(r'\b(total|sum)\b', q):
        sums = [e for e in success if e['tool'] == 'spreadsheet_total']
        if not sums:
            raise ValueError('Use spreadsheet_total with explicit included and excluded column names before answering')
        if re.search(r'not including|excluding|exclude', q):
            if not any(json.loads(e['result']).get('excluded_columns') for e in sums):
                raise ValueError('Record the excluded spreadsheet columns explicitly')
        if answer not in [exact_result(e) for e in sums]:
            raise ValueError('Final total must match the selected-column spreadsheet calculation')
    if re.search(r'who nominated|\bnominator\b', q):
        fields = []
        for e in observations:
            fields += re.findall(r'nominator(?:\(s\))?\s*:\s*([^\n]+)', e['result'], re.I)
        if fields and not any(answer.casefold() in f.casefold() for f in fields):
            raise ValueError('Answer conflicts with the explicit nominator field; promoter is a different role')
    external = attachment or re.search(r'\b(who|country|paper|article|olympics|listen|recording|website)\b', q)
    if external and not observations:
        raise ValueError('Retrieve supporting source content or inspect the attachment; search snippets alone are insufficient')
    if external:
        # Lexical support is a necessary check, not a proof of semantic entailment.
        words = re.findall(r'[\w]+', answer.casefold())
        corpus = '\n'.join(e['result'].casefold() for e in observations)
        arithmetic = [exact_result(e) for e in success if e['tool'] in DETERMINISTIC]
        numeric = bool(re.fullmatch(r'-?\d+(?:\.\d+)?', answer))
        if not (numeric and answer in arithmetic):
            if not words or any(not re.search(r'(?<!\w)' + re.escape(w) + r'(?!\w)', corpus) for w in words):
                raise ValueError('Answer terms are absent from retrieved/attached evidence; retrieve the relevant passage or abstain')
