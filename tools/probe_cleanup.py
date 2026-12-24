"""One-shot native cleanup test for an isolated mixed-carrier range snapshot only."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
root,src,dst=map(Path,sys.argv[1:])
doc=ET.parse(src)
assert doc.find('cues/cue').get('module')=='renab_jfr_lab'
for cue in doc.iter('cue'):
    actions=cue.find('actions')
    if actions is None:continue
    actions.clear()
    if cue.get('name')=='JFR_Tick':
        cue.find('conditions').find('check_value').set('value',"$phase == 'fight' and @$anchor.exists and player.ship == $anchor and @$carrier.exists")
        actions.extend(ET.fromstring('''<actions>
          <do_if value="not $sampleStart?">
            <set_value name="$sampleStart" exact="player.age"/>
          </do_if>
          <set_value name="$elapsed" exact="(player.age - $sampleStart) / 1s"/>
          <do_for_each name="$oldSlot" in="player.entity.$JFD_Slots">
            <set_value name="$ship" exact="$oldSlot.{2}"/>
            <debug_to_file name="'JFR-disabled166.log'" output="true" append="true" text="'[JFR] released sec=%1 ship=%2 role=%3 same=%4 queue=%5 order=%6 parent=%7 state=%8 pending=%9'.[$elapsed,$ship.idcode,$oldSlot.{24},@$oldSlot.{4}.exists and $ship.order == $oldSlot.{4},$ship.orders.count,@$ship.order.id,$ship.commander == $oldSlot.{1},$oldSlot.{3},@$oldSlot.{4}.exists and $ship.orders.indexof.{$oldSlot.{4}} gt 0]"/>
          </do_for_each>
          <do_if value="$elapsed ge 320"><set_value name="$phase" exact="'blocked'"/></do_if>
        </actions>'''))
    else:
        ET.SubElement(actions,'set_value',name='$passive',exact='true')
tick=doc.find(".//cue[@name='JFR_Tick']/actions")
once=tick[0]
once.extend(ET.fromstring('''<actions>
  <do_for_each name="$returnSlot" in="player.entity.$JFD_Slots">
    <set_value name="$candidate" exact="$returnSlot.{2}"/>
    <do_if value="($returnSlot.{24} == 'Line' or $returnSlot.{24} == 'CAP') and @$returnSlot.{4}.exists and $candidate.order == $returnSlot.{4} and $candidate.orders.count == 1 and $candidate.commander == $returnSlot.{1} and $candidate.isplayerowned and $candidate != player.ship">
      <debug_to_file name="'JFR-disabled166.log'" output="true" append="true" text="'[JFR] original ship=%1 order=%2'.[$candidate.idcode,$candidate.order.id]"/>
      <cancel_order order="$returnSlot.{4}"/>
      <include_actions ref="RegroupLeg"/>
      <set_value name="$returnSlot.{4}" exact="$returnJob"/>
      <set_value name="$returnSlot.{3}" exact="'rejoin'"/>
    </do_if>
  </do_for_each>
</actions>'''))
doc.find('cues').append(ET.parse(root/'fleet_doctrine/md/JFD_Combat.xml').find(".//library[@name='RegroupLeg']"))
guard=ET.parse(root/'fleet_doctrine/aiscripts/interrupt.attacked.xml').find('add/do_if')
inner=guard.find('.//remove_value/..')
inner.remove(inner.find('do_if'))
for el in guard.iter():
    if 'value' in el.attrib:el.set('value',el.get('value').replace('event.object','$ship').replace('this.assignedcontrolled','$ship.pilot.assignedcontrolled'))
loop=tick.find("do_for_each")
node=ET.fromstring('''<do_if value="$elapsed ge 2 and $elapsed lt 4 and $oldSlot.{3} == 'rejoin'">
    <set_value name="$attackrespond" exact="true"/>
    <debug_to_file name="'JFR-disabled166.log'" output="true" append="true" text="'[JFR] decision ship=%1 role=%2 defer=%3 moving=%4 recovering=%5 timeout=%6 response=%7'.[$ship.idcode,$oldSlot.{24},not $attackrespond?,@$ship.commander.order.id == 'MoveWait',@$oldSlot.{26},@$ship.order.$timeout,$ship.signal.{'attacked'}.response.id]"/>
</do_if>''')
node.insert(1,guard)
loop.append(node)
ET.indent(doc)
doc.write(dst,encoding='utf-8',xml_declaration=True)
