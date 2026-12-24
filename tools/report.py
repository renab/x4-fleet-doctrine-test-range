"""Read JFR.log without touching X4. Summarize only the last batch."""
from pathlib import Path
import re,csv,statistics as stats,sys,math

def plan(mode):
    six=lambda m:[(m,c) for c in 'ABCDEF']
    return {'TRACE':[(m,c) for m in ('near','remote') for c in 'EFB'], 'VERIFY':[(m,c) for m in ('near','remote') for c in 'DF'], 'CHECK':[('remote','D'),('remote','F')], 'QUICK':[('near','D'),('near','F')], 'NEAR':six('near')*5,
            'REMOTE':six('remote')*5, 'PILOT':six('near')+six('remote'),
            'FULL':(six('near')+six('remote'))*5}[mode]

def read(lines):
    start=None
    for line in lines:
        if '[JFR] ' not in line:continue
        data=line.split('[JFR] ',1)[1].strip()
        tag=data.split(' ')[0]
        x=dict(re.findall(r'(\w+)=([^\s]+)',data))
        if tag=='batch':
            start=x
            rows,samples,issues=[],[],[]
            current=None
            done=False
            continue
        if start is None or x.get('id')!=start['id']:continue
        if tag=='abort':
            issues.append('Aborted run '+x['n']+' ('+x['reason']+')')
        elif tag=='complete':
            done=x.get('runs')==start['plan']
        elif tag=='begin':
            if current or int(x['n'])!=len(rows)+1:issues.append('Missing or duplicated run')
            current=x
        elif tag in ('metrics','end','contact','sample','battery'):
            if not current or current['n']!=x['n']:
                issues.append('Unmatched '+tag)
                continue
            if tag in ('sample','contact','battery'):
                samples.append(dict(x,kind=tag))
                continue
            current.update(x)
            if tag=='end':
                rows.append(current)
                current=None
    if start is None:raise ValueError('No JFR batch header in log')
    if not done or len(rows)!=int(start['plan']) or current:issues.append('Incomplete batch')
    possible=[plan(m) for m in ('TRACE','VERIFY','CHECK','QUICK','NEAR','REMOTE','PILOT','FULL')]
    actual=[(r['mode'],r['case']) for r in rows]
    if not any(len(p)==int(start['plan']) and p[:len(actual)]==actual for p in possible):
        issues.append('Unexpected case sequence')
    for r in rows:
        for k in 'peakLoss minShield hull guardMin guardHull maxMetres fighterHullLoss sec lost events first incoming'.split():
            if k not in r or not math.isfinite(float(r[k])):raise ValueError('Invalid '+k+' in run '+r['n'])
            r[k]=float(r[k])
        telemetry=[s for s in samples if s['n']==r['n']]
        battery=[s for s in telemetry if s['kind']=='battery']
        if not battery or not any(s['kind']=='sample' for s in telemetry):
            issues.append('Missing telemetry in run '+r['n'])
        if r['case'] in 'ABCD' and battery and any(int(s['antiFighter'])!=20 for s in battery if float(s['sec'])<=2.5):
            issues.append('Invalid turret mode at start of run '+r['n'])
        if not 0<=r['lost']<=12 or not 0<=r['hull']<=100:issues.append('Out-of-range values')
        if r['case'] in 'EF' and (r['events'] or r['fighterHullLoss']>0.01):
            issues.append('Unexpected fighter damage/event in control '+r['n'])
        if r['case']=='F' and not r['peakLoss'] and not r['incoming']:
            issues.append('No demonstrated incoming fire in control '+r['n'])
        if r['case']=='D' and not r['events'] and not r['fighterHullLoss']:
            issues.append('No positive-control signal in run '+r['n'])
    return start,rows,samples,issues

def write_csv(path,records):
    keys=list(dict.fromkeys(k for r in records for k in r))
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=keys)
        w.writeheader()
        w.writerows(records)

def report(lines,out,extra_issues=()):
    start,rows,samples,issues=read(lines)
    issues.extend(extra_issues)
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'runs.csv',rows)
    write_csv(out/'samples.csv',samples)
    text=['# Fleet Doctrine range','',f"Batch {start['id']} with {len(rows)} of {start['plan']} completed runs.",'']
    if issues:
        text+=['**Review required. Aggregate comparison withheld.**','']+['- '+x for x in issues]
    else:
        text+=['Medians by attention and case. Peak loss is the largest sampled combined shield and hull deficit on the protected ship. Avoided loss pairs each run with the corresponding no-escort run. Positive values favor the escort.','','| Mode | Case | Runs | Peak loss | Min–max peak loss | Avoided loss | Fighters lost | Escort losses | First event (s) |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
        for mode in ('near','remote'):
            group=lambda c:[r for r in rows if r['mode']==mode and r['case']==c]
            for case in 'ABCDEF':
                runs=group(case)
                if not runs:continue
                loss=[r['peakLoss'] for r in runs]
                delta=[b['peakLoss']-r['peakLoss'] for r,b in zip(runs,group('F'))]
                first=[r['first'] for r in runs if r['first']>=0]
                med=lambda seq:f'{stats.median(seq):.1f}' if seq else '—'
                deaths=sum(r['guardHull']==0 for r in runs) if case!='F' else '—'
                text.append(f"| {mode} | {case} | {len(runs)} | {med(loss)} | {min(loss):.1f}–{max(loss):.1f} | {med(delta)} | {med([r['lost'] for r in runs])} | {deaths} | {med(first)} |")
        text+=['','Events are attack notifications. First-event timing excludes missing events. Fighter losses count nonoperational craft. Review raw orders and samples before attributing results.']
    (out/'summary.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
    return issues

def validated_report(log,out):
    out.mkdir(parents=True,exist_ok=True)
    lines=log.read_text(encoding='utf-8-sig',errors='replace').splitlines()
    header=next((line for line in reversed(lines) if '[JFR] batch ' in line),'')
    issues=[]
    if 'plan=12' in header.split():
        from pilot import inspect
        if inspect(log,out):issues.append('Review checks.md')
    if 'plan=6' in header.split():
        from trace_damage import analyze
        issues.extend(analyze(log,out))
    return report(lines,out,issues)

if __name__=='__main__':
    if len(sys.argv)!=3:sys.exit('Usage: report.py JFR.log output-directory')
    try:
        issues=validated_report(Path(sys.argv[1]),Path(sys.argv[2]))
    except (KeyError,ValueError,OSError) as e:sys.exit('Cannot analyze log: '+str(e))
    print('\n'.join(issues) or 'Batch complete')
    sys.exit(int(bool(issues)))






