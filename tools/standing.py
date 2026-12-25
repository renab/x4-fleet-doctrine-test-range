"""Instrument a deckalert range fixture for one mixed-wing standing doctrine test."""
from pathlib import Path
from copy import deepcopy
import xml.etree.ElementTree as E
import sys

def build(stage,source,mode="mixed"):
    assert mode in ("mixed","strike")
    file=stage/'JFR_Range.xml'
    doc=E.parse(file)
    assert doc.find('cues/cue').get('module')=='renab_jfr_lab'
    for n in doc.iter('set_value'):
        if n.get('name')=='$limit':n.set('exact','1')
    guard=doc.find(".//create_ship[@name='$guard']")
    guard.set('macro','if $i ge 4 and $i le 6 then macro.tie_bomber_macro else macro.tie_interceptor_macro')
    guard.find('loadout').set('loadout','if $i ge 4 and $i le 6 then $fitStudy6 else $fitP')
    doc.find(".//set_object_commander[@object='$guard']").set('assignment','if $i ge 4 and $i le 6 then assignment.bombardment else assignment.interception')
    doc.find(".//create_ship[@name='$distant']/safepos").set("value","position.[$center.x,$center.y,$center.z + 5500m]")
    for n in doc.iter('do_if'):
        if 'subordinatesingroup.{1}.count != 7' in n.get('value',''):
            n.set('value',"$pickets.count != 7 or player.entity.$JFD_Groups.count")
    # An independent defence group exercises both capital plans.
    parent=next(x for x in doc.iter() if x.find("set_object_commander[@object='$carrier']") is not None)
    parent.remove(parent.find("set_object_commander[@object='$carrier']"))
    line=deepcopy(parent.find("create_ship[@name='$flank']"))
    line.set('name','$line')
    line.find('safepos').set('value','position.[$center.x - 4km,$center.y,$center.z - 2km]')
    parent.append(line)
    parent.extend(E.fromstring("""<actions>
      <append_to_list name="$owned" exact="$line"/>
      <set_object_commander object="$line" commander="$boss" assignment="assignment.defence"/>
      <create_order object="$line" id="'Escort'" default="true"><param name="target" value="$boss"/></create_order>
      <set_value name="player.entity.$JFR_Probe" exact="true"/>
      <do_if value="not player.entity.$RKN_ReactiveDockingSettings?"><set_value name="player.entity.$RKN_ReactiveDockingSettings" exact="table[]"/></do_if>
      <set_value name="player.entity.$RKN_ReactiveDockingSettings.$default_carrier_reactive" exact="true"/>
    </actions>"""))
    fight=next(x for x in doc.iter() if x.get('value')=="not $fault and $phase == 'fight'" and x.find("set_value[@name='$seconds']") is not None)
    finish=fight.find("do_if[@value='$seconds ge 112']")
    finish.set('value','$seconds ge 64')
    threat=fight.find("do_if[@value='$seconds ge 14 and $seconds lt 16']")
    threat.remove(threat.find('create_order'))
    del fight[3:]
    lua=source.read_text(encoding='utf8')
    def at(sec,body):
        fight.append(E.fromstring(f'<do_if value="$seconds ge {sec} and $seconds lt {sec+2}">{body}</do_if>'))
    at(0,"""<set_object_hull object="$one" exact="94"/><set_object_hull object="$flank" exact="92"/>""")
    commands=[(2,'carrier','interception','CAP'),(4,'carrier','bombardment','Strike'),
          (6,'boss','follow','Screen'),(8,'boss','defence','Line'),(12,'boss','follow','Heavy'),
          (16,'boss','defence','Artillery'),(18,'boss','follow','Forward'),(24,'boss','follow','Support'),
          (30,'boss','follow','Reserve'),
          (54,'carrier','interception','Vanilla'),(56,'carrier','bombardment','Vanilla')]
    if mode=='strike':
        commands=[(2,'carrier','bombardment','Strike'),(4,'carrier','bombardment','Designate'),
                  (12,'carrier','bombardment','Pick'),(18,'carrier','bombardment','Authorize'),
                  (34,'carrier','bombardment','Vanilla')]
        finish.set('value','$seconds ge 40')
    for sec,obj,assignment,op in commands:
        event='JFR_Plan'+str(sec)
        at(sec,f"""<raise_lua_event name="'{event}'" param="${obj}"/>""")
        lua+=f"""
RegisterEvent("{event}",function(_,id)
    if not GetNPCBlackboard(player(),"$JFR_Probe") then return end
    for _,entry in pairs(scan(ConvertStringTo64Bit(tostring(id)))) do
        if entry.assignment=="{assignment}" then
            local op="{op}"
            if op=="Pick" then
                local row=marks(entry)[1]
                if not row then DebugError("[JFR] missing target") return end
                op="Mark:"..row.id..":"..row.order
            end
            if not send(snapshot(entry),op) then DebugError("[JFR] failed {op}") end
            return
        end
    end
    DebugError("[JFR] missing {assignment}")
end)
"""
    at(10,"""<cancel_order order="$manual"/>""")
    at(14,"""<create_order object="$carrier" id="'Attack'" name="$leadAttack">
        <param name="primarytarget" value="$distant"/><param name="squad_attack" value="false"/>
      </create_order>""")
    at(6,"""<set_relation_boost object="$distant" faction="faction.player" value="-1.0" silent="true"/>
      <set_relation_boost object="$distant" otherobject="$carrier" value="-1.0" silent="true"/>
      <set_relation_boost object="$carrier" otherobject="$distant" value="-1.0" silent="true"/>
      <do_for_each name="$pair" in="$pickets">
        <set_relation_boost object="$distant" otherobject="$pair.{2}" value="-1.0" silent="true"/>
        <set_relation_boost object="$pair.{2}" otherobject="$distant" value="-1.0" silent="true"/>
      </do_for_each>""")
    threat.set('value','$seconds ge 20 and $seconds lt 22')
    if mode=="mixed":
        fight.append(threat)
    else:
        for node in list(fight):
            if node.find("create_order") is not None: fight.remove(node)
        doc.find(".//create_ship[@name='$distant']/safepos").set('value','position.[$center.x,$center.y,$center.z + 3500m]')
    at(36,"""<create_order object="$flank" id="'Wait'" name="$interrupt" immediate="true"><param name="timeout" value="60s"/></create_order>""")
    at(44,"""<do_if value="@$interrupt.exists"><cancel_order order="$interrupt"/></do_if>""")
    fight.extend(E.fromstring("""<actions>
      <debug_to_file name="'JFR.log'" output="true" append="true" text="'[JFR] standing sec=%1 plans=%2 slots=%3 busy=%4 override=%5 carrier=%6 offers=%7 marks=%8'.[$seconds,player.entity.$JFD_View,@player.entity.$JFD_Slots.count,$busy.order == $manual,$flank.order == $interrupt,@$carrier.order.id,@player.entity.$JFD_Offers,@player.entity.$JFD_Marks]"/>
      <do_for_each name="$duty" in="player.entity.$JFD_Slots">
        <set_value name="$unit" exact="$duty.{2}"/>
        <debug_to_file name="'JFR.log'" output="true" append="true" text="'[JFR] duty sec=%1 ship=%2 role=%3 state=%4 dock=%5 hp=%6 order=%7 next=%8 ammo=%9'.[$seconds,$unit.idcode,$duty.{24},$duty.{3},@$unit.dock.container == $carrier,$unit.hullpercentage,@$unit.order.id,@$unit.nextorder.id,$unit.ammostorage.missile.count]"/>
      </do_for_each>
    </actions>""".replace('$flank.order == $interrupt','$flank.order == @$interrupt')))
    fight.append(finish)
    E.indent(doc)
    doc.write(file,encoding='utf-8',xml_declaration=True)
    (stage/'groups.lua').write_text(lua,encoding='utf8')

if __name__=='__main__':build(*map(Path,sys.argv[1:3]),*sys.argv[3:])
