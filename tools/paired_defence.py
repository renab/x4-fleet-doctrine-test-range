"""Paired native Follow and Screen comparisons from isolated Range Observer logs."""
from collections import defaultdict
from pathlib import Path
from statistics import median
import re,sys


def measure(n,part,check,single=False):
    def rows(tag):
        return [dict(re.findall(r'(\w+)=(\S+)',s)) for s in part.splitlines() if s.startswith('[JFR] '+tag+' ')]
    screen=n%4 in (2,3)
    expected='ingalaxy' if n<=(2 if single else 10) else 'inzone'
    samples=[a for a in rows('defended') if 10<=float(a['sec'])<32]
    check(len(samples)==11 and all(a['attention']==expected and int(a['screen'])==screen for a in samples),f'{n} attention or setup')
    attackers={a['ship'] for a in rows('attacker')}
    check(len(attackers)==12 and len(rows('end'))==1 and all(a['carrierorder']=='Wait' for a in samples),f'{n} incomplete wave')
    wing=rows('wing')
    guards={a['ship'] for a in wing}
    busy={a['ship'] for a in wing if a['manual']=='1'}
    check(len(guards)==(1 if single else 12) and len(busy)==(0 if single else 1) and all(a['bound']=='1' and (a['manual']=='1' or a['ship'] not in busy) for a in wing),f'{n} roster or override')
    control=[int(a['slots']) for a in rows('control') if 10<=float(a['sec'])<32]
    check(len(control)==11 and set(control)=={(1 if single else 11) if screen else 0},f'{n} control')
    check(not any(a['order']=='Attack' for a in wing if 10<=float(a['sec'])<32 and screen),f'{n} pursuit')
    sources=defaultdict(set)
    shield_hits=set()
    hull=set()
    collisions=set()
    for row in rows('weapon'):
        if row['ship'] not in attackers or not 10<=float(row['sec'])<(32 if single else 30):continue
        key=row['ship'],row['sec']
        if row['kind']=='event_object_attacked' and row['value'] in ('lowattentionattack','hitbybullet'):sources[key].add(row['other'])
        if row['kind']=='event_object_shield_damaged' and float(row['delta'])>0:shield_hits.add(key)
        if row['kind']=='event_object_hull_damaged' and float(row['delta'])>0:hull.add(key)
        if row['kind']=='event_object_collided':collisions.add(key)
    hits=[next(iter(sources[k])) for k in hull-collisions if len(sources[k])==1 and sources[k]<=guards-busy]
    shield_count=sum(len(sources[k])==1 and sources[k]<=guards-busy for k in shield_hits-collisions)
    def deficit(key):
        values=[float(a[key]) for a in samples]
        return round(values[0]-min(values),2)
    if single:
        carrier=rows('relayPlan')[0]['parent']
        events=[r for r in rows('weapon') if r['ship']==carrier and 10<=float(r['sec'])<32]
        friendly=[r for r in events if r['kind']=='event_object_attacked' and r['other'] in guards and r['value']=='hitbybullet']
        impacts=[r for r in events if r['kind']=='event_object_attacked' and r['other'] in attackers]
        shield=[r for r in events if r['kind']=='event_object_shield_damaged' and float(r['delta'])>0]
        start=float(samples[0]['shield'])
        peak=max([deficit('shield')]+[round(start-float(r['value']),2) for r in shield if float(r['sec'])<=float(samples[-1]['sec'])])
        check(bool(shield) and bool(impacts),f'{n} missing commander exposure')
        print(n,expected,'20s peak including events',peak,'Screen' if screen else 'Follow','22s hostile callbacks',len(impacts),'friendly callbacks',len(friendly),'shield events',len(shield),'shield deficit',deficit('shield'),'hull deficit',deficit('hull'),'fighter shield events',shield_count,'fighter hull events',len(hits),'remaining',samples[-1]['surviving'])
    return (n,expected,'Screen' if screen else 'Follow',deficit('shield'),deficit('hull'),int(samples[-1]['surviving']),len(hits),len(set(hits)),shield_count)


def summarize(raw):
    errors=[]
    def check(ok,msg):
        if not ok:errors.append(msg)
    parts=raw.split('[JFR] begin ')[1:]
    data=[measure(n,p,check) for n,p in enumerate(parts,1) if '[JFR] end ' in p]
    if errors:raise ValueError(errors)
    return data


def spread(values):
    return f'{median(values):g} ({min(values):g} to {max(values):g})'


if __name__=='__main__':
    path=Path(sys.argv[1])
    raw=path.read_text(encoding='utf-8-sig').rsplit('[JFR] batch fixture=shieldpairs ',1)[1]
    data=summarize(raw)
    if '--live' in sys.argv:
        print(len(data),'complete',data[-2:])
        sys.exit(0)
    if len(data)!=20 or '[JFR] complete ' not in raw or '[JFR] abort ' in raw:raise ValueError('Incomplete trial')
    print('# Screen and native Follow')
    print()
    print(f'The isolated recording {path.parent.name} used five consecutive pairs at each attention level, alternating the starting arm. Twelve identically equipped escorts defended an unarmed commander against twelve fighters in each setup. One escort had a manual Wait in both arms. No rounds excluded.')
    print()
    print('Shield and hull deficits use two-second samples from fighter deployment through the next 20 seconds. This recording captured event callbacks only on attackers. Commander damage followed by recharge between samples may be missed. Shield and hull events count fighter damage timestamps separately with a single identified escort attacker and no coincident collision. The manually held escort receives no credit. These are events, not damage totals. Native simulation varies between rounds.')
    print()
    print('| Attention | Plan | Shield deficit, median (range) | Hull deficit | Remaining fighters | Hull events | Shield events |')
    print('|---|---|---:|---:|---:|---:|---:|')
    for level in ['ingalaxy','inzone']:
        subset=[r for r in data if r[1]==level]
        for arm in ['Follow','Screen']:
            group=[r for r in subset if r[2]==arm]
            print('|',level,'|',arm,'|',' | '.join(spread([r[j] for r in group]) for j in (3,4,5,6,8)),'|')
    print()
    print('Paired differences use Screen minus Follow. Negative shield deficits favor Screen.')
    print()
    for level in ['ingalaxy','inzone']:
        subset=[r for r in data if r[1]==level]
        pairs=[dict((r[2],r[3]) for r in subset[i:i+2]) for i in range(0,10,2)]
        diffs=[round(p['Screen']-p['Follow'],2) for p in pairs]
        print(f'* {level} median {spread(diffs)} across {diffs}')
    print()
    print('| Round | Attention | Plan | Shield deficit | Hull deficit | Remaining fighters | Hull events | Hull shooters | Shield events |')
    print('|---:|---|---|---:|---:|---:|---:|---:|---:|')
    for r in data:print('| '+' | '.join(map(str,r))+' |')
