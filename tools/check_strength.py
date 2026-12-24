"""One isolated fitted-strength interception wave."""
from pathlib import Path
from collections import Counter
import sys

def verify(folder):
    def records(tag, file='JFR.log'):
        return [dict(field.split('=',1) for field in line.split() if '=' in field)
                for line in (folder/file).read_text(encoding='utf-8-sig').splitlines() if '] '+tag+' ' in line]
    assert len(records('begin'))==len(records('complete'))==1
    assert not (folder/'errors.log').read_text().strip()
    assert any('StrengthCAP' in line and 'accepted' in line for line in (folder/'commands.log').read_text().splitlines())
    scores = {}
    for r in records('fitweight','JFD-Combat.log'):
        protection = float(r['protection'])
        expected = 1 + int(r['guns']) + int(r['turrets']) + 2*int(r['loaded']) + sum(protection>=v for v in (10000,25000,100000))
        assert int(r['weight'])==expected
        scores.setdefault(r['ship'],expected)
    wings=records('wing')
    busy={r['ship'] for r in wings if r['manual']=='1'}
    active={r['ship'] for r in wings}-busy
    assert len(active)==11 and len(busy)==1 and active<=scores.keys()
    assert all(r['bound']=='1' and (r['ship'] not in busy or r['manual']=='1') for r in wings)
    hits=0
    for sec in sorted({r['sec'] for r in wings if 8<=float(r['sec'])<16},key=float):
        raids={r['id']:r for r in records('raid') if r['sec']==sec}
        jobs=[r for r in records('attackcheck') if r['sec']==sec and r['order']=='Attack']
        assert all(r['owned']=='1' and r['guard'] in active and r['target'] in raids for r in jobs)
        counts=Counter(r['target'] for r in jobs)
        if len(raids)!=3 or set(counts)!=set(raids) or len(jobs)!=11:
            continue
        loaded,=[ship for ship,r in raids.items() if r['armed']=='1']
        power=Counter()
        for r in jobs:
            power[r['target']]+=scores[r['guard']]
        assert set(r['guard'] for r in jobs)==active
        total=sum(power.values())
        demands=sum(scores[s] for s in raids)
        max_ship=max(scores[s] for s in active)
        print('target weight, pilots and assigned strength',[(scores[s],counts[s],power[s]) for s in raids])
        if all(abs(power[s]-total*scores[s]/demands)<=max_ship for s in raids) and power[loaded]>max(power[s] for s in raids if s!=loaded):
            hits+=1
    assert hits>=2
    # Native interception may start again as soon as the player releases CAP.
    for status in records('control'):
        if float(status['sec']) < 16:
            continue
        frame=[r for r in records('attackcheck') if r['sec']==status['sec']]
        if status['slots']=='0':
            assert not frame
        else:
            assert {r['guard'] for r in frame}==active and all(r['order']=='Follow' for r in frame)
    assert records('control')[-1]['slots']=='0'
    print('PASS weighted coverage, manual Wait, withdrawal and release')

if __name__=='__main__':
    verify(Path(sys.argv[1]))

