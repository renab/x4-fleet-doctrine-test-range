"""Validate the isolated siege refit against independent order and range evidence."""
import sys
from pathlib import Path

def check(folder):
    log = (folder / 'JFR.log').read_text(encoding='utf-8-sig').splitlines()
    def rows(tag, source=log):
        for line in source:
            if '] '+tag+' ' in line:
                yield dict(pair.split('=', 1) for pair in line.split() if '=' in pair)

    siege = {s['sec']:s for s in rows('siege')}
    safety = list(rows('safety'))
    assert len(siege) == len(safety) and len(siege) >= 30
    visible = []
    for s in safety:
        sample = siege[s['sec']]
        state = s['summary']
        if state == '!':
            continue
        assert state in (s['owner']+':2:0:1|!', s['owner']+':2:1:0|!'), s
        if state.endswith(':0:1|!'):
            assert int(sample['guns']) > 0 and sample['screen'] == 'MoveWait', sample
            visible.append(s['sec'])
        else:
            assert sample['screen'] == 'Follow', sample
    assert len(visible) >= 2 and float(safety[-1]['sec']) >= 76
    assert all(s['summary'] == '!' for s in safety if float(s['sec']) >= 54)
    trace = (folder / 'JFD-Combat.log').read_text(encoding='utf-8-sig').splitlines()
    assert any(int(r['guns']) > 0 and float(r['end']) < 0 for r in rows('batterycheck', trace))
    print('PASS refit exposure, group identity and clearing across',len(safety),'samples including',len(visible),'exposed')

if __name__ == '__main__':
    check(Path(sys.argv[1]))

