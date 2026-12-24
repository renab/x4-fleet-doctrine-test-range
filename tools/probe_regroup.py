"""Generate one remote CAP regroup stress case from a generated matrixfar fixture."""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

def build(source,destination):
    doc=ET.parse(source)
    root=doc.getroot()
    assert 'fixture=matrixfar ' in Path(source).read_text(encoding='utf8')
    assert len(root.find('cues'))==1 and root.find('cues/cue').get('module')=='renab_jfr_lab'
    start,=root.findall(".//set_value[@name='$round'][@exact='1']")
    start.set('exact','6')
    for limit in root.findall(".//set_value[@name='$limit']"):limit.set('exact','6')
    fight=next(e for e in root.iter() if e.find("do_if[@value='$seconds ge 40 and $seconds lt 42']") is not None)
    wave=fight.find("do_if[@value='$seconds ge 40 and $seconds lt 42']")
    launch=wave.find("do_all[@counter='$i']")
    raid,=launch.findall(".//param[@name='primarytarget'][@value='$carrier']")
    raid.set('value','$friends.{4 + $i}')
    point=launch.find('.//safepos')
    assert '12km' in point.get('value')
    point.set('value',point.get('value').replace('12km','4600m').replace('900m','2900m'))
    cut=ET.fromstring("""<do_if value="$seconds ge 50 and $seconds lt 52 and $carrier.isoperational and $carrier.order == $focus">
        <warp object="$carrier" sector="$sector"><safepos value="position.[$center.x,$center.y,$center.z - 14km]" max="500m"/></warp>
        <debug_to_file name="'JFR.log'" output="true" append="true" text="'[JFR] separation sec=%1 commander=%2 order=%3'.[$seconds,$carrier.idcode,$carrier.order.id]"/>
    </do_if>""")
    fight.insert(list(fight).index(wave)+1,cut)
    ET.indent(doc)
    doc.write(destination,encoding='utf-8',xml_declaration=True)
if __name__=='__main__':build(*sys.argv[1:])
