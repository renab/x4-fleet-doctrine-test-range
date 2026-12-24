"""Pair two generated A-G fixtures. Never alter a combat script or a save."""
from copy import deepcopy
from pathlib import Path
import xml.etree.ElementTree as E
import sys

def make(src, dst, repeats=5, first=1):
    assert first in (1,6) and repeats >= 1
    tree=E.parse(src)
    primary=tree.find('cues/cue')
    assert primary.get('module')=='renab_jfr_lab'
    assert 'fixture=matrixnear ' in Path(src).read_text(encoding='utf8')
    for parent in list(primary.iter()):
        for child in list(parent):
            if child.tag=='set_value' and child.get('name')=='$round' and child.get('exact')=='1':
                parent.insert(list(parent).index(child),E.Element('set_value',name='$trial',exact='1'))
            if child.get('value')=='$round == $limit':
                parent.insert(list(parent).index(child),E.fromstring(f"""<do_elseif value="$round == $limit and $trial lt {repeats}">
                 <debug_to_file name="'JFR.log'" output="true" append="true" text="'[JFR] repeat finished=%1'.[$trial]"/>
                 <set_value name="$trial" operation="add"/>
                 <set_value name="$round" exact="1"/>
                 <set_value name="$slot" exact="1"/>
                 <set_value name="$retry" exact="0"/>
                 <set_value name="$phase" exact="'arm'"/>
                </do_elseif>"""))
            if child.tag=='do_for_each' and child.get('name') in ('$config','$ticket'):
                assert len(child)==1
                msg=child[0]
                child.remove(msg)
                E.SubElement(child,'do_if',value=child.get('name')+'.{1} == $carrier').append(msg)
            if child.tag!='debug_to_file':continue
            text=child.get('text')
            if '[JFR] begin ' in text:
                child.set('text',text.replace("attention=%5'","attention=%5 clock=%7 trial=%8'").replace('$letter]','$letter,player.age / 1s,$trial]'))
            if '[JFR] fleet ' in text:
                index=list(parent).index(child)
                for var,registry in [('Slots','Slots'),('Groups','Groups')]:
                    tally='$local'+var
                    parent.insert(index,E.Element('set_value',name=tally,exact='0'))
                    parent.insert(index+1,E.fromstring(f"""<do_for_each name="$probe" in="player.entity.$JFD_{registry}">
                      <do_if value="$probe.{{1}} == $carrier"><set_value name="{tally}" operation="add"/></do_if>
                    </do_for_each>"""))
                    index+=2
                    text=text.replace('player.entity.$JFD_'+registry+'.count',tally)
                child.set('text',text)
    remote=deepcopy(primary)
    remote.set('name','JFR_Remote')
    remote.set('instantiate','true')
    cond=remote.find('conditions')
    cond.remove(cond[0])
    cond.insert(0,E.Element('event_cue_signalled'))
    E.SubElement(cond,'check_value',value="player.module == 'renab_jfr_lab'")
    actions=remote.find('actions')
    actions.find("set_value[@name='$launch']").set('exact','true')
    actions.remove(actions.find('show_notification'))
    cues=remote.find('cues')
    cues.remove(cues.find("cue[@name='JFR_RunSaved']"))
    for c in cues:c.set('name','JFR_Remote'+c.get('name')[3:])
    for item in remote.iter():
        if item.get('name')=='$remote':item.set('exact','true')
        if item.tag=='debug_to_file':item.set('text',item.get('text').replace('[JFR]','[JFR_B]').replace('matrixnear','matrixfar'))
    # Offset the UI submissions so each lane reads the latest accepted revision.
    remote.find(".//set_value[@name='$until']").set('exact','player.age + 84s')
    start=primary.find("cues/cue[@name='JFR_RunSaved']/actions/do_if")
    E.SubElement(start,'signal_cue',cue='JFR_Remote')
    tree.find('cues').append(remote)
    for controller in [primary,remote]:
        assert len(controller.findall(".//set_value[@name='$trial']"))==2
        assert len(controller.findall(".//set_value[@name='$localSlots']"))==2
        assert len(controller.findall(".//set_value[@name='$localGroups']"))==2
    # One additional F formation in each sector, outside the priced pairs.
    # Stagger by about 40s so the raids overlap but UI requests are separate.
    for lane,tag,wait in [(primary,'[JFR]',34),(remote,'[JFR_B]',0)]:
        cool=next(el for el in lane.iter() if el.find("do_elseif[@value='$round == $limit']") is not None)
        last=cool.find("do_elseif[@value='$round == $limit']")
        cool.insert(list(cool).index(last), E.fromstring(f"""<do_elseif value="$round == $limit and $trial == {repeats}">
            <debug_to_file name="'JFR.log'" output="true" append="true" text="'{tag} repeat finished=%1'.[$trial]"/>
            <set_value name="$trial" operation="add"/>
            <set_value name="$round" exact="6"/>
            <set_value name="$limit" exact="6"/>
            <set_value name="$retry" exact="0"/>
            <set_value name="$until" exact="player.age + {wait}s"/>
            <set_value name="$phase" exact="'arm'"/>
        </do_elseif>"""))
    # Audit global release as well as the per-commander counters.
    for lane,tag in [(primary,'[JFR]'),(remote,'[JFR_B]')]:
        for action in lane.iter('do_elseif'):
            if action.get('value')=='$round == $limit':
                action.insert(0,E.Element('debug_to_file',name="'JFR.log'",output='true',append='true',
                    text="'"+tag+" final clock=%1 groups=%2 slots=%3'.[player.age / 1s,player.entity.$JFD_Groups.count,player.entity.$JFD_Slots.count]"))
    # A focused F/G regression keeps the original case numbers for all
    # loadout, group and timing predicates.
    if first==6:
        resets=tree.findall(".//set_value[@name='$round'][@exact='1']")
        assert len(resets)==4
        for reset in resets:reset.set('exact','6')
    E.indent(tree)
    tree.write(dst,encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('destination')
    parser.add_argument('--focus',action='store_true',help='Only F and G, then the dual raid')
    args=parser.parse_args()
    make(args.source,args.destination,first=6 if args.focus else 1)
