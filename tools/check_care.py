"""Check the native repair request, plan library and tactical overview."""
from pathlib import Path
import re
import sys

folder = Path(sys.argv[1])
log = (folder/'JFR.log').read_text(encoding='utf-8-sig')
trace = (folder/'JFD-Combat.log').read_text(encoding='utf-8-sig')
assert 'fixture=care ' in log and '[JFR] complete ' in log
unit = re.search(r'relayPlan .*?left=(\S+)',log)[1]
orders = [r for r in trace.splitlines() if 'rearm guard=' in r and 'order=1' in r]
assert orders and all('guard='+unit+' ' in r and 'mode=FleetCare' in r and 'level=1' in r for r in orders),orders
assert any('repair=1' in r for r in orders)
data = re.findall(r'care sec=([\d.]+) names=(.*?)# preview=(.*?)# overview=(.*?)# hull=([\d.]+) order=(\w+) repair=(\w+) supply=(\w+)',log)
damaged = [float(r[0]) for r in data if float(r[4])<=75]
assert damaged and any(float(r[0])>min(damaged) and float(r[4])==100 for r in data)
assert any(':Strike:' in r[3] for r in data)
assert any(r[1]=='Blue Wing|Red Wing|' for r in data)
assert any(':NamedLocal:' in r[2] for r in data)
assert any(':NamedTree:' in r[2] for r in data)
assert any(110<=float(r[0])<116 and r[7]=='null' for r in data)
assert data[-1][7]=='FleetCare' and data[-1][2]=='null'
assert all(not r[3] and r[5]!='Attack' for r in data if float(r[0])>=118)
assert not (folder/'errors.log').read_text().strip()
print('PASS native service dispatch, explicit and inherited Off, two names, preview, restored logistics and overview')
