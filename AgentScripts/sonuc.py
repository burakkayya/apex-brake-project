import sys,xml.etree.ElementTree as E
r=E.parse(sys.argv[1]).getroot(); l=list(r.iter('test-case')); print({k:sum(t.get('result')==k for t in l) for k in('Passed','Failed','Skipped')}, r.get('duration'))
for t in l:
    if t.get('result')=='Failed':
        print('\n##',t.get('fullname').split('PlayMode.')[-1],t.get('duration')[:5]); f=t.find('failure'); print((f.findtext('message') or '').strip()[:500]); print('\n'.join((f.findtext('stack-trace') or '').strip().split('\n')[:3])[:300])
