"""Validate mixed-fleet reload and disabled-session recovery traces from the synthetic range."""
from pathlib import Path
import re, sys
from collections import defaultdict, Counter

def read(path, kind):
    return [dict(re.findall(r'(\w+)=(\S*)', line))
            for line in path.read_text(encoding='utf-8-sig').splitlines()
            if line.startswith('[JFR] '+kind+' ')]

def check(root):
    before, after, off = [root / name for name in ('before.log','after.log','disabled.log')]
    samples = read(after,'control')
    assert len(samples)>=10 and all(s['slots']=='0' and s['groups']=='4' and not s['active'] for s in samples)
    start = float(samples[0]['sec'])
    source = [s for s in read(before,'control') if float(s['sec'])<start][-1]
    assert source['slots']=='10' and source['groups']=='4' and 0<start-float(source['sec'])<3
    assert all(s['rev']==source['rev'] for s in samples)
    family = next(s for s in read(before,'family') if s['sec']==source['sec'])
    assert family['rules'].endswith(':SMR|') and family['strike']!='Attack'
    restored = read(after,'family')
    assert [s['sec'] for s in restored]==[s['sec'] for s in samples]
    assert all(s['rules']==family['rules'] and s['bomber']==family['bomber'] for s in restored)
    assert not read(after,'duty')
    roster = {s['ship']:s for s in read(before,'duty') if s['sec']==source['sec']}
    assert len(roster)==10 and Counter(s['role'] for s in roster.values())==dict(Line=1,Reserve=2,CAP=6,Strike=1)
    print('Reload passed, four saved plans, zero active pilots, inherited limits retained')
    headers = read(off,'disabled')
    assert headers and float(headers[0]['sec'])==0 and float(headers[-1]['sec'])>=320
    assert all(0 < float(b['sec'])-float(a['sec']) < 3 for a,b in zip(headers, headers[1:]))
    assert all(s['chain']=='1' and s['bomber']==family['bomber'] and s['slots']=='10'
               and s['session']==headers[0]['session'] for s in headers)
    # The summary's tenth placeholder is unreliable in X4. Use per-ship records.
    by_time = defaultdict(dict)
    for row in read(off,'released'):
        group = by_time[row['sec']]
        ship = row['ship']
        assert ship not in group and row['parent']=='1' and roster[ship]['role']==row['role']
        group[ship] = row
    assert list(by_time)==[s['sec'] for s in headers]
    assert all(group.keys()==roster.keys() for group in by_time.values())
    residual = []
    for ship, old in roster.items():
        trace = [group[ship] for group in by_time.values()]
        assert trace[0]['same']==old['own']
        if old['own']=='0':
            assert all(r['same']=='0' for r in trace)
            continue
        clear = next((r for r in trace if r['same']=='0'), None)
        if clear is None:
            residual.append((old['role'],old['order']))
        else:
            assert all(r['same']=='0' for r in trace[trace.index(clear):])
            print(ship, old['order'], 'cleared by', clear['sec'])
    print(len(headers),'samples. Still current at end',residual)
    if residual:
        sys.exit('Direct removal left orders active. Stop groups before disabling.')

if __name__=='__main__':
    check(Path(sys.argv[1]))
