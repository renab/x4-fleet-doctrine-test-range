"""Summarize aggregate A-G sample data without local game files."""
from pathlib import Path
from statistics import median
import json,sys

def band(values):
    vals=[v for v in values if v is not None]
    if not vals:return 'â€”'
    def fmt(n):
        return f'{n:,.2f}'.rstrip('0').rstrip('.')
    return f'{fmt(median(vals))} ({fmt(min(vals))}â€“{fmt(max(vals))})'

def render(rows):
    assert len(rows)==72
    out=['# Aâ€“G paired results for Fleet Doctrine 1.64','',
        'See the [trial plan](A-G-plan.md), [procurement comparison](Procurement.md) and [observations](A-G.json). Values show median (minimumâ€“maximum) across five trials unless the column gives a total. An em dash indicates no measurement. Credit figures exclude repairs to surviving ships and the initial purchase.','']
    for mode in ['near','remote']:
        section=[r for r in rows if r['mode']==mode and not r['raid']]
        assert len(section)==35
        out+=['## '+('Nearby' if mode=='near' else 'Remote'),'',
          '| Fleet | Withdrawals | Flagship HP lost | Lowest hull % | Enemy flagship HP lost | Clear after move, s |',
          '|---|---:|---:|---:|---:|---:|']
        money=['','| Fleet | Lost / unavailable total | Reload Cr | Rebuild Cr | Restore Cr per success | Parallel bay s |',
               '|---|---:|---:|---:|---:|---:|']
        role=['','Attack notifications by source during the objective. These can combine or repeat damage events. Remote simulation does not expose separate projectile impacts. CAP response times refer to the first sampled counterattack order against a bomber.','',
              '| Fleet | Flagship | Line | Screen | CAP | Strike | Bomber missile hit notifications on flagship | CAP response, s |',
              '|---|---:|---:|---:|---:|---:|---:|---:|']
        for k in 'ABCDEFG':
            group=[r for r in section if r['fleet']==k]
            assert sorted(r['block'] for r in group)==[1,2,3,4,5]
            def stat(name):return band(r[name] for r in group)
            def total(name):return sum(r[name] for r in group)
            wins=total('success')
            per=f"{total('restore_credits')/wins:,.1f}" if wins else 'â€”'
            out.append(f"| {k} | {wins}/5 | {stat('flagship_hull_loss')} | {stat('remaining_pct')} | {stat('enemy_hull_loss')} | {stat('clear_after_move_s')} |")
            money.append(f"| {k} | {total('lost')} / {total('unavailable')} | {stat('refill')} | {stat('rebuild')} | {per} | {stat('bay_seconds')} |")
            counts=[band(r['attacks_by_role'].get(name,0) for r in group) for name in ('Commander','Line','Screen','CAP','Strike')]
            role.append(f"| {k} | "+' | '.join(counts)+f" | {stat('missile_hit_callbacks')} | {stat('first_cap_order')} |")
        out+=money+['','Unavailable counts include confirmed losses. A missing hull is costed fully loaded. Clear time requires the full starting subordinate roster and no later sampled Attack before release.']+role+['']
        fails=[f"{r['fleet']} block {r['block']} ({r['late_attackers']} late Attack orders, {r['restore_credits']:,} Cr)" for r in section if not r['success']]
        out.append('Failed objectives included in the cost numerator were '+', '.join(fails)+'.' if fails else 'All withdrawal objectives passed.')
        out+=['','### Paired differences','',
              'Positive values indicate more damage to the first fleetâ€™s own flagship. The count shows how often it took less damage than the second.','',
              '| Fleets | Difference in flagship damage, HP | Less damage |','|---|---:|---:|']
        lookup={(r['block'],r['fleet']):r for r in section}
        for left,right in ('BA','CA','DA','EA','FA','GA','FE'):
            diffs=[lookup[i,left]['flagship_hull_loss']-lookup[i,right]['flagship_hull_loss'] for i in range(1,6)]
            out.append(f'| {left} vs {right} | {band(diffs)} | {sum(v<0 for v in diffs)}/5 |')
        out.append('')
    raids=[r for r in rows if r['raid']]
    assert len(raids)==2
    overlap=56-abs(raids[1]['start']-raids[0]['start'])
    assert overlap>0
    out+=['## Concurrent raids','',f'Two independent F formations defended separate sectors with {overlap:.1f} seconds of overlap between their scheduled combat windows. Neither contingent could transfer to the other sector. This tests local response under simultaneous demand.','',
        '| Sector | First CAP order, s | First CAP hit event, s | Lowest flagship hull % | Withdrawal |',
        '|---|---:|---:|---:|---|']
    for r in raids:
        out.append(f"| {r['mode']} | {r['first_cap_order'] or 'â€”'} | {r['first_cap_hit'] or 'â€”'} | {r['remaining_pct']} | {'Pass' if r['success'] else 'Fail'} |")
    return '\n'.join(out)+'\n'

if __name__=='__main__':
    path=Path(sys.argv[1])
    text=render(json.loads(path.read_text(encoding='utf8')))
    path.with_suffix('.md').write_text(text,encoding='utf8')
