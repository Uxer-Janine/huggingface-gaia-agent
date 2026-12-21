import requests
from urllib.parse import urlsplit
from .config import Settings

class Model:
    def __init__(self, settings=None):
        self.settings = settings or Settings()
        if urlsplit(self.settings.base_url).hostname not in ('127.0.0.1','localhost','::1'):
            raise ValueError('KES 0 policy: inference must use a local loopback endpoint')
        self.calls = 0
        self.usage = {'prompt_tokens': 0, 'completion_tokens': 0}

    def chat(self, messages, tools=None, model=None, timeout=None):
        s = self.settings
        payload = {'model': model or s.model, 'messages': messages,
                   'temperature': 0, 'max_tokens': s.max_tokens,
                   'chat_template_kwargs': {'enable_thinking': False}}
        if tools:
            payload['tools'] = tools
            payload['tool_choice'] = 'auto'
        # Do not retry generations automatically: remote retries can duplicate costs.
        self.calls += 1
        r = requests.post(s.base_url.rstrip('/') + '/chat/completions',
            headers={'Authorization': 'Bearer ' + s.api_key}, json=payload,
            timeout=(10, timeout or s.timeout))
        if r.status_code >= 400:
            raise RuntimeError(f'Model HTTP {r.status_code}; check endpoint/model configuration')
        d = r.json()
        for k in self.usage:
            self.usage[k] += d.get('usage', {}).get(k, 0)
        if d['choices'][0].get('finish_reason')=='length':
            raise RuntimeError('Model generation truncated at token limit; no partial answer accepted')
        return d['choices'][0]['message']
