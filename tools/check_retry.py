"""Scope retry counts to individual pending orders and verify their lifetime."""
from pathlib import Path
from collections import Counter
import sys

def verify(folder):
    deadlines = Counter()
    groups = set()
    snapshots = 0
    def check():
        expected = frame['owner']+':1:'+str(len(holds))+':0|!' if holds else '!'
        assert frame['summary'] == expected, (frame,holds)
        for key in holds:
            deadlines[key] += 1
    frame = None
    for line in (folder/'JFR.log').read_text(encoding='utf8').splitlines():
        if '] retry sec=' in line:
            if frame:
                check()
            frame = dict(pair.split('=',1) for pair in line.split()[2:])
            groups.add(frame['owner'])
            snapshots += 1
            holds = set()
        elif '] retained sec=' in line:
            r = dict(pair.split('=',1) for pair in line.split()[2:])
            assert frame and r['sec']==frame['sec']
            if r['stage']=='pending' and r['blocked']!='null' and r['blocked']==r['retry']:
                assert r['own']=='0'
                holds.add((r['guard'],r['retry']))
    if frame:
        check()
    assert len(groups)==2 and snapshots>=34
    print('PASS',snapshots,'reviews,',len(deadlines),'clearance waits,',sum(n>1 for n in deadlines.values()),'repeated deadlines')

if __name__=='__main__':
    verify(Path(sys.argv[1]))

