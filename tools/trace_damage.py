"""Correlate native collision and attack events with same-tick fighter shield changes."""
from collections import Counter
from pathlib import Path
import re,sys
from report import read,write_csv

def analyze(log,out=None):
    lines=log.read_text(encoding='utf-8-sig').splitlines()
    start,runs,_,issues=read(lines)
    if start['plan']!='6':raise ValueError('Expected TRACE schedule')
    rows=[]
    for line in lines:
        if '[JFR] batch ' in line: rows=[]
        if '[JFR] detail ' in line or '[JFR] craft ' in line:
            event=dict(re.findall(r'(\w+)=([^\s]+)',line))
            if event.get('id')==start['id']:rows.append(event)
    out=out or log.parent
    write_csv(out/'fighter_events.csv',rows)
    table=[]
    for r in runs:
        selected=[x for x in rows if x['n']==r['n']]
        initial={x['ship'] for x in selected if 'kind' not in x and x['sec']=='0'}
        if len(initial)!=12: issues.append('Incomplete fighter roster for '+r['n'])
        key=lambda x:(x['ship'],x['sec'])
        collisions={key(x):x['other'] for x in selected if x.get('kind')=='event_object_collided'}
        attacks={key(x):x['other'] for x in selected if x.get('kind')=='event_object_attacked'}
        damage=[x for x in selected if x.get('kind')=='event_object_shield_damaged']
        counts=Counter()
        for x in damage:
            k=key(x)
            if k in collisions and k in attacks: counts['both']+=1
            elif k in collisions: counts['collision']+=1
            elif k in attacks and attacks[k]==r['guard'] and r['case']!='F':counts['guard']+=1
            else:counts['other']+=1
        if r['case'] in 'EF' and (counts['both'] or counts['guard'] or counts['other'] or attacks):
            issues.append('Review control '+r['n'])
        if r['case']=='B' and (not r['events'] or not r['fighterHullLoss']):issues.append('Missing Follow signal '+r['n'])
        table.append(f"| {r['mode']} | {r['case']} | {len(collisions)} | {len(damage)} | {counts['collision']} | {counts['guard']} | {counts['both']} | {counts['other']} | {r['lost']:g} |")
    text=['# Fighter contact trace','',*['- '+i for i in issues],'',
          '| Mode | Case | Collision ticks | Shield events | Collision only | Lancer attack only | Both | Unmatched | Fighters lost |',
          '|---|---|---:|---:|---:|---:|---:|---:|---:|',*table,'',
          'E is hold fire, F has no escort and B uses Follow. Matches require the same fighter and logged game time. Timing alone cannot assign exact weapon damage. Remote simulation can omit individual event types. Review the raw log and fighter_events.csv before drawing conclusions.']
    (out/'trace.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
    print('\n'.join(text))
    return issues
if __name__=='__main__':sys.exit(bool(analyze(Path(sys.argv[1]))))
