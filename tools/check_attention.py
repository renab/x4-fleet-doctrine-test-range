"""Separate combat observations by measured attention without interpolating transitions."""
from collections import defaultdict, Counter
from pathlib import Path
import sys


def analyse(path):
    frames = defaultdict(dict)
    hits = []
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if not line.startswith(('[JFR] transition ', '[JFR] battery ')):
            continue
        fields = dict(pair.split('=',1) for pair in line.split()[2:] if '=' in pair)
        t, ship = float(fields['sec']), fields['ship']
        if ' transition ' in line:
            if ship in frames[t]:
                raise ValueError('Duplicate observation. Use one trial at a time.')
            frames[t][ship] = fields
        elif fields.get('cause')=='hitbybullet':
            hits.append((t,ship))
    times = sorted(frames)
    if len(times)<3:
        raise ValueError('No usable attention trace')
    first = frames[times[0]]
    if len(first)!=7:
        raise ValueError('Expected six assigned pilots and one manual control')
    manual, = [s for s,r in first.items() if r['order']=='Wait']
    modes = []
    for t in times:
        frame = frames[t]
        if frame.keys()!=first.keys() or any(r['bound']!='1' or int(r['tickets'])>1 for r in frame.values()):
            raise ValueError(f'Binding or ticket anomaly at {t}')
        if frame[manual]['order']!='Wait' or frame[manual]['tickets']!='0':
            raise ValueError(f'Manual control lost at {t}')
        mode, = {r['attention'] for r in frame.values()}
        if not modes or modes[-1]!=mode:
            modes.append(mode)
    if modes!=['inzone','insector','inzone']:
        raise ValueError('Expected nearby, remote, nearby')
    totals = Counter()
    windows = []
    for left,right in zip(times,times[1:]):
        one,two = frames[left],frames[right]
        if right-left>3:
            raise ValueError('Gap in telemetry')
        if one[manual]['attention']!=two[manual]['attention']:
            windows.append((left,right))
        else:
            for ship in first:
                if one[ship]['order']==two[ship]['order']=='Attack' and one[ship]['tickets']==two[ship]['tickets']=='1':
                    totals['attack intervals']+=1
    for t,ship in hits:
        if ship not in first:
            totals['external']+=1
            continue
        if ship==manual:
            totals['manual']+=1
            continue
        if t<times[0] or t>times[-1] or any(a<=t<=b for a,b in windows):
            totals['uncertain']+=1
            continue
        label = ('near','remote','return')[sum(t>b for _,b in windows)]
        totals[label]+=1
    print(path.parent.name, len(times),'samples',windows,
          {k:totals[k] for k in ('near','remote','return','uncertain','manual','external','attack intervals')})
    return totals


if __name__=='__main__':
    for filename in sys.argv[1:]:
        analyse(Path(filename))
