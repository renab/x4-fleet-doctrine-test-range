"""Single remote intercept and finite regroup. Test Range slot 1 only."""
from pathlib import Path
import sys, re
import xml.etree.ElementTree as E
from probe_regroup import build
def generate(src,dst):
    build(src,dst)
    root=E.parse(dst)
    assert root.find("cues/cue").get("module")=="renab_jfr_lab"
    fight=next(e for e in root.iter() if e.find("do_if[@value='$seconds ge 40 and $seconds lt 42']") is not None)
    old=next(e for e in fight if e.find('warp') is not None)
    fight.remove(old)
    wave=fight.find("do_if[@value='$seconds ge 40 and $seconds lt 42']")
    # Put sixteen already active pilots outside their 5km leash before contact.
    fight.insert(list(fight).index(wave),E.fromstring("""<do_if value="$seconds ge 36 and $seconds lt 38">
      <do_all exact="16" counter="$i">
        <set_value name="$testPilot" exact="$friends.{4 + $i}"/>
        <warp object="$testPilot" sector="$sector">
          <safepos value="position.[$center.x + (($i - 8.5) * 360m),$center.y + 2900m,$center.z + 14km]" max="300m"/>
        </warp>
      </do_all>
      <debug_to_file name="'JFR.log'" output="true" append="true" text="'[JFR] separation sec=%1 commander=%2'.[$seconds,$carrier.idcode]"/>
    </do_if>"""))
    launch=wave.find("do_all[@counter='$i']")
    loc=launch.find('.//safepos')
    loc.set('value',loc.get('value').replace('4600m','12600m'))
    # Exercise the native auto-response odds comparison on a weak attacker.
    for el in launch.iter():
        attack=el.find("create_order[@object='$unit']")
        if attack is None:continue
        el.insert(list(el).index(attack),E.Element('set_object_hull',object='$unit',exact='15'))
        el.insert(list(el).index(attack),E.Element('set_object_shield',object='$unit',exact='0'))
    for e in fight.iter():
        if '$seconds ge 1' in e.get('value',''):
            e.set('value',re.sub(r'\b1[123]\d\b',lambda m:str(int(m[0])+120),e.get('value')))
    fight.insert(list(fight).index(wave)+1,E.fromstring("""<do_if value="$seconds ge 80 and $seconds lt 82">
       <do_for_each name="$foe" in="$wave">
          <do_if value="@$foe.isoperational and not $foe.isplayerowned and $owned.indexof.{$foe}"><destroy_object object="$foe" explosion="false"/></do_if>
       </do_for_each>
    </do_if>"""))
    fight.append(E.fromstring("""<do_for_each name="$leg" in="player.entity.$JFD_Slots">
      <do_if value="$leg.{1} == $carrier and $leg.{3} == 'rejoin'">
        <debug_to_file name="'JFR.log'" output="true" append="true" text="'[JFR] leg sec=%1 ship=%2 role=%3 id=%4 timeout=%5 own=%6'.[$seconds,$leg.{2}.idcode,$leg.{24},@$leg.{4}.id,@$leg.{4}.$timeout,@$leg.{4}.exists and $leg.{4} == $leg.{2}.order]"/>
      </do_if>
    </do_for_each>"""))
    E.indent(root)
    root.write(dst,encoding='utf-8',xml_declaration=True)
if __name__=='__main__':generate(*sys.argv[1:])
