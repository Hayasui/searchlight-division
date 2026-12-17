from b0_common import *

start = time.monotonic()
meta = dict(start=now(), python=sys.executable, version=sys.version, lxml=lxml.__version__,
            PyYAML=yaml.__version__,openpyxl=openpyxl.__version__,base='5e24413',freeze='ffbaad4')
save('b0_summary.json',meta)
probes = []
for pt in range(3):
    for attempt in range(2):
        if probes:
            time.sleep(3 if attempt else 0.8)
        r = dict(id='P'+str(len(probes)+1),retry=bool(attempt))
        review(payload(3721180,'all',pt),r)
        probes.append(r)
        save('raw/b0_shape_probe.json',probes)
        if r['http'] is not None and r['http'] < 500 or len(probes)>=5:
            break
    if r['http'] in (403,429,None) or r['http']>=500 or len(probes)>=5:
        break
meta.update(end=now(),seconds=round(time.monotonic()-start,3),requests=len(probes))
save('b0_summary.json',meta)
print(redact(json.dumps([meta,probes])))