"""Exercise four release sources and range changes on the isolated deckalert fixture."""
from pathlib import Path
import xml.etree.ElementTree as E
import sys

def build(stage,source,phase='deck'):
    assert phase in ('deck','flight')
    file=stage/'JFR_Range.xml'
    doc=E.parse(file)
    assert doc.find('cues/cue').get('module')=='renab_jfr_lab'
    for n in doc.iter('set_value'):
        if n.get('name')=='$limit':n.set('exact','1')
    guard=doc.find(".//create_ship[@name='$guard']")
    guard.set('macro','if $i ge 4 and $i le 6 then macro.tie_bomber_macro else macro.tie_interceptor_macro')
    guard.find('loadout').set('loadout','if $i ge 4 and $i le 6 then $fitStudy6 else $fitP')
    doc.find(".//set_object_commander[@object='$guard']").set('assignment','if $i ge 4 and $i le 6 then assignment.bombardment else assignment.interception')
    doc.find(".//create_ship[@name='$distant']/safepos").set("value","position.[$center.x,$center.y,$center.z + 15km]")
    for n in doc.iter('do_if'):
        if 'subordinatesingroup.{1}.count != 7' in n.get('value',''):
            n.set('value',"$pickets.count != 7 or player.entity.$JFD_Groups.count")
    boss=doc.find(".//create_ship[@name='$boss']")
    boss.set("macro","macro.lancerfrigate_macro")
    boss.find("loadout").set("loadout","$fitL")
    boss.find("safepos").set("value","position.[$center.x,$center.y,$center.z + 3km]")
    doc.find(".//do_if[@value='$capital.weapons.all.count != $capital.turrets.all.count or $capital.turrets.all.count != 0']").set('value',"$capital == $distant and $capital.weapons.all.count != 0")
    parent=next(x for x in doc.iter() if x.find("set_object_commander[@object='$carrier']") is not None)
    parent.find("set_object_commander[@object='$carrier']").set("assignment","assignment.follow")
    parent.extend(E.fromstring("""<actions>
      <create_order object="$carrier" id="'Follow'" default="true"><param name="target" value="$boss"/></create_order>
      <set_value name="player.entity.$JFR_Probe" exact="true"/>
      <do_if value="not player.entity.$RKN_ReactiveDockingSettings?"><set_value name="player.entity.$RKN_ReactiveDockingSettings" exact="table[]"/></do_if>
      <set_value name="player.entity.$RKN_ReactiveDockingSettings.$default_carrier_reactive" exact="true"/>
    </actions>"""))
    fight=next(x for x in doc.iter() if x.get('value')=="not $fault and $phase == 'fight'" and x.find("set_value[@name='$seconds']") is not None)
    finish=fight.find("do_if[@value='$seconds ge 112']")
    del fight[3:]
    lua=source.read_text(encoding='utf8')
    def at(sec,body):
        fight.append(E.fromstring(f'<do_if value="$seconds ge {sec} and $seconds lt {sec+2}">{body}</do_if>'))
    finish.set("value","$seconds ge 102")
    commands=[(2,'boss','follow','Reserve'),(4,'carrier','bombardment','Strike')]
    commands.extend((sec,'carrier','bombardment',op) for sec,op in [
        (6,'ShortRange'),(8,'FleetAttack'),(20,'StandardRange'),(36,'Manual'),
        (38,'Designate'),(44,'Pick'),(48,'Authorize'),(58,'Auto'),
        (64,'Autonomous'),(76,'Auto'),(90,'LongRange'),(98,'Vanilla')])
    if phase=='flight':
        guard.attrib.pop("dock")
        deck=doc.find(".//create_ship[@name='$carrier']")
        deck.set("macro","macro.lancerfrigate_macro")
        deck.find("loadout").set("loadout","$fitL")
        commands=commands[:2]+[(6,'carrier','bombardment','LongRange'),
            (8,'carrier','bombardment','Autonomous'),(30,'carrier','bombardment','Auto'),
            (32,'boss','follow','Vanilla'),(54,'carrier','bombardment','Vanilla')]
        finish.set("value","$seconds ge 58")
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
    for sec,ship in ([(12,"boss"),(80,"carrier")] if phase=="deck" else [(36,"carrier")]):
        at(sec,f"""<create_order object="${ship}" id="'Attack'" name="$leadAttack" immediate="true">
          <param name="primarytarget" value="$distant"/><param name="squad_attack" value="false"/>
        </create_order>""")
    if phase=="deck":at(32,"""<do_if value="@$leadAttack.exists"><cancel_order order="$leadAttack"/></do_if>""")
    at(6,"""<set_relation_boost object="$distant" faction="faction.player" value="-1.0" silent="true"/>
      <set_relation_boost object="$distant" otherobject="$carrier" value="-1.0" silent="true"/>
      <set_relation_boost object="$carrier" otherobject="$distant" value="-1.0" silent="true"/>
      <do_for_each name="$pair" in="$pickets">
        <set_relation_boost object="$distant" otherobject="$pair.{2}" value="-1.0" silent="true"/>
        <set_relation_boost object="$pair.{2}" otherobject="$distant" value="-1.0" silent="true"/>
      </do_for_each>""")
    at(94 if phase=="deck" else 48,"""<create_order object="$carrier" id="'MoveWait'" immediate="true"><param name="destination" value="[$sector,$center]"/></create_order>""")
    fight.extend(E.fromstring("""<actions>
      <debug_to_file name="'JFR.log'" output="true" append="true" text="'[JFR] mode sec=%1 plans=%2 launch=%3 radius=%4 gap=%5 carrier=%6 boss=%7 offers=%8 marks=%9'.[$seconds,player.entity.$JFD_View,@player.entity.$JFD_Launch,@player.entity.$JFD_Range,$carrier.distanceto.{$distant},@$carrier.order.id,@$boss.order.id,@player.entity.$JFD_Offers,@player.entity.$JFD_Marks]"/>
      <do_for_each name="$duty" in="player.entity.$JFD_Slots">
        <set_value name="$unit" exact="$duty.{2}"/>
        <debug_to_file name="'JFR.log'" output="true" append="true" text="'[JFR] duty sec=%1 ship=%2 role=%3 state=%4 dock=%5 correct=%6 order=%7 next=%8 ammo=%9'.[$seconds,$unit.idcode,$duty.{24},$duty.{3},@$unit.dock.container == $carrier,@$duty.{4}.$primarytarget == $distant,@$unit.order.id,@$unit.nextorder.id,$unit.ammostorage.missile.count]"/>
      </do_for_each>
    </actions>"""))
    fight.append(finish)
    E.indent(doc)
    doc.write(file,encoding='utf-8',xml_declaration=True)
    (stage/'groups.lua').write_text(lua,encoding='utf8')

if __name__=='__main__':build(*map(Path,sys.argv[1:3]),*sys.argv[3:])
