from b0_common import root, save, json
import hashlib

meta = json.loads((root/'b0_summary.json').read_text(encoding='utf8'))
probes = json.loads((root/'raw/b0_shape_probe.json').read_text(encoding='utf8'))
if len(probes) != 2 or not all(r.get('error') == 'PermissionError' for r in probes):
    raise ValueError('Stop condition differs from recorded incident')
reason = '连续两次 PermissionError (errno 13)，未取得 HTTP 响应，停止全部网络请求'
meta.update(result='受阻',reason=reason,http_responses=0,retries=1,PT_ALL=None,PT_STEAM=None,
            matrix_completed=0,additional_samples=0,keyed_attempts=0,search_attempts=0)
save('b0_summary.json',meta)
for section in ('reviews_excerpts','web_baselines','search_checks'):
    save('raw/b0_'+section+'.json',dict(status='未执行',reason=reason,records=[]))
files = []
for path in sorted(root.rglob('*')):
    if path.is_file() and path != root/'evidence_manifest.json':
        data = path.read_bytes()
        files.append(dict(path=path.as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
save('evidence_manifest.json',dict(files=files))
print(len(files))