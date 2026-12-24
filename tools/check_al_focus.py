"""Validate an isolated AL focus trial directory with its two rounds of logs."""
from pathlib import Path
import re,sys

def check(folder):
    raw=(folder/'JFR.log').read_text(encoding='utf8')
    trace=(folder/'commands.log').read_text(encoding='utf8')
    errors=(folder/'errors.log').read_text(encoding='utf8').splitlines()
    assert all('No matching node for path' in s and 'al_subsystem_targeting_orders' in s and 'Skipping node' in s for s in errors)
    assert 'fixture=alfocus ' in raw and ' runs=2' in raw and '[JFR] abort' not in raw
    rounds=raw.split('[JFR] begin ')[1:]
    assert len(rounds)==2
    for n,part in enumerate(rounds):
        def rows(tag):
            return [dict(re.findall(r'(\w+)=(\S+)',s)) for s in part.splitlines() if '[JFR] '+tag+' ' in s]
        roster,=rows('alstart')
        engine,=rows('altarget')
        assert int(engine['available'])>0 and engine['functional']==engine['parent']==engine['canattack']=='1'
        checks=rows('alcheck')
        assert checks[0]['focus']=='shields'
        attack=[s for s in checks if 10<=float(s['sec'])<36]
        assert len(attack)>=10 and all(s['order']=='Attack' and s['focus']=='engines' for s in attack)
        assert any(s['attention']==('inzone','ingalaxy')[n] for s in attack)
        assert all(s['held']=='1' for s in checks)
        assert '[RAC] Wing ship='+roster['neutral'] in trace
        assert not re.search(r'\[RAC\] (?:Components|Wing|Approach|Fallback) ship='+roster['held'],trace)
        assert any(s['neutral']=='engines' for s in attack)
        final=[s for s in checks if float(s['sec'])>=46]
        assert len(final)>=4 and all(s['neutral']=='null' and s['order']=='MoveWait' and s['focus']==('shields','weps_l')[n] for s in final)
        print('PASS',n+1,len(attack),'attack samples, final preference',final[-1]['focus'])
    for path in ('medium','capital'):
        assert re.search(r'fight\.attack\.object\.'+path+r',.*\[RAC\] Components ship=',trace)

if __name__=='__main__':check(Path(sys.argv[1]))
