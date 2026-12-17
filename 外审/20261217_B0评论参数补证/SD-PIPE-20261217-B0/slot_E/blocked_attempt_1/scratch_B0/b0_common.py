import json, re, time, sys, platform
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPRedirectHandler
from urllib.error import URLError, HTTPError
import lxml, yaml, openpyxl

root = Path('_scratch/B0')
def now():
    return datetime.now().astimezone().isoformat(timespec='milliseconds')

def redact(s, secret=None):
    if secret:
        s = s.replace(secret, '[REDACTED]')
    s = re.sub(r'(?i)(?:[?&]key=|key%3D)[^&\s"]+', '[REDACTED]', s)
    return re.sub(r'(?i)"key"\s*:\s*"[^"]*"', '"masked":"[REDACTED]"', s)

def save(name, data):
    (root/name).write_text(redact(json.dumps(data, ensure_ascii=False, indent=2)), encoding='utf8')

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def fetch(url, record, secret=None):
    record['at'] = now()
    try:
        with build_opener(NoRedirect).open(url, timeout=12) as response:
            record['http'] = response.status
            headers = response.headers
            data = response.read()
    except HTTPError as e:
        record['http'] = e.code
        headers = e.headers
        data = None
        e.close()
    except (URLError, OSError) as e:
        cause = getattr(e, 'reason', e)
        record.update(http=None, error=type(cause).__name__, errno=getattr(cause,'errno',None))
        return None
    record['headers'] = {k:redact(headers[k],secret) for k in
        ['Cache-Control','Date','Retry-After','X-RateLimit-Remaining','X-RateLimit-Limit','X-EResult'] if k in headers}
    return data

def review(payload, record, keyed=False):
    record.update(input_json=payload, auth='single' if keyed else 'anonymous')
    params = {}
    secret = None
    if keyed:
        secret = Path('Reference Tools/Steam API Key.txt').read_text(encoding='utf-8-sig').strip()
        if not re.fullmatch('[a-fA-F0-9]{32}',secret):
            raise ValueError('credential format')
        params['key'] = secret
    params['input_json'] = json.dumps(payload,separators=(',',':'))
    data = fetch('https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/?'+urlencode(params),record,secret)
    if data is None:
        return
    try:
        body = json.loads(data)
    except (json.JSONDecodeError, UnicodeError):
        record['error'] = 'invalid JSON'
        return
    body = body.get('response',body)
    q = body.get('query_summary',{})
    record['query_summary'] = {k:q[k] for k in ('total_reviews','total_positive','total_negative','num_reviews','review_score') if type(q.get(k)) is int}
    for k in ('total_matching','day_range_used'):
        v = body.get(k,q.get(k))
        if type(v) is int:
            record[k] = v
    if isinstance(body.get('reviews'), list):
        record['reviews_returned_count'] = len(body['reviews'])

def payload(app,lang,pt):
    return dict(appid=app,languages=[lang],purchase_type=pt,num_per_page=1,filter_offtopic_activity=True)
