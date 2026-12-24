from pathlib import Path
import unittest,tempfile,xml.etree.ElementTree as ET
from report import report,plan,read
root=Path(__file__).resolve().parents[1]/'fleet_doctrine_range'
md=ET.parse(root/'md/JFR_Range.xml')
def fake(mode):
    p=plan(mode)
    yield f'[JFR] batch id=7 plan={len(p)}'
    for n,(m,c) in enumerate(p,1):
        key=f'id=7 n={n}'
        yield f'[JFR] begin {key} case={c} mode={m} flag=TEST guard=TEST'
        yield f'[JFR] battery {key} sec=0 antiFighter=20'
        yield f'[JFR] sample {key} sec=0 alive=12'
        yield f'[JFR] metrics {key} peakLoss=50 minShield=80 hull=100 guardMin=95 guardHull=100 maxMetres=2000 fighterHullLoss=0'
        yield f'[JFR] end {key} sec=120 lost=0 events={int(c=="D")} first=-1 incoming=1 reason=timeout'
    yield f'[JFR] complete id=7 runs={len(p)}'

class Range(unittest.TestCase):
    def test_isolation(self):
        start=ET.parse(root/'libraries/gamestarts.xml').find('.//gamestart')
        ctrl=md.find('cues/cue')
        self.assertEqual(ctrl.get('module'),start.get('id'))
        self.assertEqual(start.find('location').get('galaxy'),'sws_galaxy_macro')
        for x in ('jobs','god'):self.assertEqual(start.find('universe/'+x).get('enabled'),'false')
        self.assertEqual(ET.parse(root/'content.xml').getroot().get('enabled'),'0')
        self.assertEqual([e.get('exact') for e in md.iter('append_to_list') if e.get('name')=='$owned'],['$flag','$guard','$tie'])
        self.assertEqual(len(md.findall('.//destroy_object')),1)
        self.assertIsNotNone(md.find(".//do_for_each[@in='$owned']/do_if/destroy_object[@object='$unit']"))
        self.assertFalse(md.findall('.//set_faction_relation'))
        self.assertFalse(md.findall('.//trigger_autosave'))
    def test_fits(self):
        self.assertEqual({f.get('result'):sum(int(t.get('exact')) for t in f.findall('groups/turrets')) for f in md.iter('create_loadout')},{'$fitI':0,'$fitT':0,'$fitL':20})
        self.assertEqual(len(md.findall('.//create_loadout/macros/weapon')),2)
        self.assertEqual(len(md.findall('.//do_all[@exact="12"]')),1)
    def test_plans(self):
        for mode,n in zip(('TRACE','VERIFY','CHECK','QUICK','NEAR','REMOTE','PILOT','FULL'),(6,4,2,2,30,30,12,60)):
            lines=list(fake(mode))
            self.assertEqual(len(read(lines)[1]),n)
            with tempfile.TemporaryDirectory() as t:
                self.assertFalse(report(lines,Path(t)))
                self.assertTrue((Path(t)/'summary.md').is_file())
    def test_rejection(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertTrue(report(fake('PILOT'),Path(t),['Review checks.md']))
            self.assertIn('withheld',(Path(t)/'summary.md').read_text(encoding='utf-8'))
        lines=list(fake('QUICK'))
        for log in (lines[:-1],lines[:-1]+['[JFR] abort id=7 n=2 reason=traffic'],lines[:2]+lines[1:], [x.replace('events=1','events=0') for x in lines]):
            self.assertTrue(read(log)[3])
        self.assertTrue(read(lines+lines[:2])[3])
if __name__=='__main__':unittest.main()





