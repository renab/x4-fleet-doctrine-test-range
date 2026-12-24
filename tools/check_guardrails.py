"""Check descendant policy resolution and the two carrier jobs on range telemetry."""
from pathlib import Path
import re
import sys
p = Path(sys.argv[1])
log = (p/'JFR.log').read_text(encoding='utf-8-sig')
trace = (p/'JFD-Combat.log').read_text(encoding='utf-8-sig')
assert 'fixture=guardrails ' in log and '[JFR] complete ' in log
assert not (p/'errors.log').read_text().strip()
def records(text, name):
    return [dict(re.findall(r'(\w+)=(\S+)', s)) for s in text.splitlines() if '] '+name+' ' in s]

events = records(log,'family')
jobs = records(log,'duty')
assert any('|!SMR:' in r['ack'] for r in events)
assert events[-1]['ack'].startswith('limits|') and '!' not in events[-1]['ack']
assert any(r['role']=='Strike' and r['manual']=='1' and r['allowed']=='0' and r['risk']=='CarefulRisk' and r['siegeBlocked']=='1' for r in records(trace,'inherited'))
active = [j for j in jobs if 30<float(j['sec'])<46 and j['own']=='1']
assert {'Line','Reserve','CAP','Strike'} <= {j['role'] for j in active}
assert any(j['role']=='Line' and j['order']=='Attack' for j in active)
assert all(e['rear']!='Attack' and e['strike']!='Attack' and e['pilot']=='1' for e in events if 30<float(e['sec'])<46)
assert any(float(j['sec'])>46 and j['role']=='Strike' and j['ship']==events[0]['bomber']
           and j['own']=='1' and j['order']=='Attack' for j in jobs)
assert len({j['ship'] for j in jobs if j['role']=='Reserve'})==2
print('PASS automatic strike resumes after scope change')
print('PASS combat carrier, reserve carrier, CAP, manual order and inherited strike hold')
assert any('plans='+options in log for options in ('Reserve|Strike','Strike|Reserve'))
load = records(trace,'workload')
assert any(r['reduced']=='1' and r['late']=='1' for r in load)
assert load[-1]['reduced']=='0'
assert any(r['aft']=='1' and float(r['trail'])>=2650 for r in records(trace,'rearship'))
assert all(r['order']!='Attack' for r in jobs if r['role']=='Reserve')
print('PASS rear route, two inline groups and recovery after a forced late review')
