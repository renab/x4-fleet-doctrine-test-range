"""Cross-check live group summaries against individual mixed fleet bindings."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

def verify(folder):
    frames = defaultdict(list)
    summaries = {}
    for line in (folder/'JFR.log').read_text(encoding='utf8').splitlines():
        if '] review ' not in line and '] combinedsafety ' not in line:
            continue
        data = dict(t.split('=', 1) for t in line.split() if '=' in t)
        if 'summary' in data:
            summaries[data['sec']] = data
        else:
            frames[data['sec']].append(data)
    concurrent = warned = 0
    for stamp, data in summaries.items():
        ships = frames[stamp]
        roles = {s['role'] for s in ships}
        concurrent += {'Screen','CAP'} <= roles
        counts = Counter((s['group'],s['state']) for s in ships if s['role']=='Screen')
        assert data['summary'].endswith('!')
        seen = set()
        for entry in data['summary'][:-1].split('|'):
            if not entry:
                continue
            owner, slot, blocked, exposed = entry.split(':')
            assert owner == data['owner'] and slot not in seen, data
            seen.add(slot)
            assert 0 <= int(blocked) <= counts[slot,'pending'], (data,counts)
            assert 0 <= int(exposed) <= counts[slot,'screen'], (data,counts)
            assert int(blocked)+int(exposed)>0
            warned += 1
    assert concurrent > 0 and len(summaries) >= 40
    print('PASS concurrent Screen and CAP samples',concurrent,'warning groups',warned)

if __name__ == '__main__':
    verify(Path(sys.argv[1]))

