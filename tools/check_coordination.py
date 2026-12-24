"""Match CAP assistance to observed orders in the four-group range exercise."""
import re
import sys
from pathlib import Path

folder = Path(sys.argv[1])
raw = (folder/'JFR.log').read_text(encoding='utf-8-sig')
trace = (folder/'JFD-Combat.log').read_text(encoding='utf-8-sig')
assert 'fixture=coordination ' in raw and '[JFR] complete ' in raw


def rows(text, kind):
    for data in re.findall(r'\] '+kind+r' ([^\n]+)', text):
        yield dict(re.findall(r'(\w+)=(\S+)', data))

leader = next(rows(raw, 'begin'))['parent']
bindings = {(r['sec'],r['ship']): r for r in rows(raw,'binding')}
dangers = {(r['sec'],r['threat']): r for r in rows(raw,'danger')}
jobs = {(r['guard'],r['threat'],r['ally']) for r in rows(trace,'reinforce')
        if r['commander']==leader and 1 < float(r['weight']) <= 2.5}
covered = set()
defending = set()
for m in rows(raw,'member'):
    key = m['sec'],m['ship']
    b = bindings.get(key)
    if not b or b['role']!='CAP' or b['owns']!='1':
        continue
    if float(m['sec']) >= 100:
        assert m['order']!='Attack', m
    if m['order']!='Attack':
        continue
    threat = dangers.get((m['sec'],m['enemy']))
    if not threat:
        continue
    if threat['victim']==leader:
        defending.add(m['ship'])
    elif (m['ship'],m['enemy'],threat['victim']) in jobs:
        assert threat['owner']==leader and threat['group']!=m['group']
        covered.add(threat['group'])
print('Commander defenders',len(defending),'assisted groups',sorted(covered),'reinforcements',len(jobs))
assert defending and covered, 'missing direct or peer defence'
fleet = list(rows(raw,'fleet'))
assert any(f['move']=='1' for f in fleet) and fleet[-1]['slots']=='0'
print('PASS coordination, withdrawal and release')
balance = list(rows(trace,'balance'))
assert balance and any(float(r['enemy'])>0 for r in balance)
assert all(0<float(r['inner'])<float(r['outer']) for r in balance)
print('Adaptive assessments',len(balance))
parts = list(rows(trace,'batteryfocus'))
assert len({r['ship'] for r in parts})>=2 and len({r['part'] for r in parts})>=2
assert all(r['target']==next(rows(raw,'begin'))['target'] for r in parts)
print('Distinct hardpoints',len({r['part'] for r in parts}))
wave = list(rows(trace,'strikeclock'))
waiting = {r['ship'] for r in wave if r['ready']=='0'}
ready = {r['ship'] for r in wave if r['ready']=='1'}
attacking = {b['ship'] for b in bindings.values() if b['role']=='Strike' and b['state']=='engaged' and b['owns']=='1'}
assert len(waiting & ready & attacking)>=2
assert len({r['arrival'] for r in wave if r['ship'] in waiting})==1
for r in wave:
    assert (float(r['time'])+float(r['approach']) >= float(r['arrival'])) == (r['ready']=='1'), r
print('Synchronized strike orders',len(waiting & ready & attacking))
assert not (folder/'errors.log').read_text().strip()
