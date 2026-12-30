import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from packet import validate, projection
class PacketTest(unittest.TestCase):
 def setUp(self):self.p=json.loads((ROOT/'demo/packet.json').read_text())
 def check(self):return validate(self.p,ROOT)
 def test_numeric(self):
  r=self.check();self.assertTrue(r['fit_holdout_pass']);self.assertTrue(r['scale_verified']);self.assertFalse(r['technical_ready'])
 def test_qa_missing(self):self.assertFalse(self.check()['qa_evidence_pass'])
 def test_moving_excluded(self):self.assertEqual(self.check()['excluded_moving'],['movable-decoration'])
 def test_moving_fit_rejected(self):self.p['landmarks'][0]['moving']=True;self.assertRaises(ValueError,self.check)
 def test_holdout_absent(self):self.p['landmarks']=[v for v in self.p['landmarks'] if v['role']!='holdout'];self.assertFalse(self.check()['fit_holdout_pass'])
 def test_bad_holdout(self):self.p['landmarks'][3]['observed'][0]+=10;self.assertFalse(self.check()['fit_holdout_pass'])
 def test_unknown_scale(self):self.p['scale']['status']='unknown';self.assertFalse(self.check()['scale_verified'])
 def test_bad_hash(self):self.p['evidence']['scene']['sha256']='0'*64;self.assertRaises(ValueError,self.check)
 def test_unsafe_path(self):self.p['evidence']['scene']['path']='../outside';self.assertRaises(ValueError,self.check)
 def test_duplicate(self):self.p['landmarks'].append(copy.deepcopy(self.p['landmarks'][0]));self.assertRaises(ValueError,self.check)
 def test_shared_holdout_anchor(self):self.p["landmarks"][3]["world"]=self.p["landmarks"][0]["world"];self.assertRaises(ValueError,self.check)
 def test_line_sliding(self):self.p['landmarks'][2]['observed'][0][1]+=30;self.assertFalse(self.check()['fit_holdout_pass'])
 def test_behind_camera(self):self.p['landmarks'][0]['world']=[20,14,22];self.assertRaises(ValueError,self.check)
 def test_technical_ready_fixture(self):
  for k in self.p['qa']:self.p['qa'][k]={'status':'pass','evidence_id':'scene','scope':'synthetic fixture only'}
  r=self.check();self.assertTrue(r['technical_ready']);self.assertFalse(r['release_authorized'])
if __name__=='__main__':unittest.main()
