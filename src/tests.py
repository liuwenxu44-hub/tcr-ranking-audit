import sys,tempfile,unittest,shutil,random,subprocess
from diagnose import *
root=Path(__file__).resolve().parent.parent
class Test(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name);self.f=self.p/'input';shutil.copytree(root/'example',self.f)
 def tearDown(self):self.tmp.cleanup()
 def runit(self,k='out'):
  o=self.p/k;o.mkdir();general(self.f,o);return o
 def test_anchors(self):
  r=loadcsv(self.runit()/'by_query.csv')
  self.assertAlmostEqual(float(r[0]['ties']),.625);self.assertAlmostEqual(float(r[0]['ap']),.75)
  self.assertTrue(any(x['status']=='single_class' for x in r));self.assertTrue(any(x['status']=='empty' for x in r))
  self.assertTrue(any(x['absent']=='1' and x['missing_score']=='1' for x in r))
  self.assertTrue(any(x['status']=='ok' and float(x['ties'])==float(x['ap'])==.5 for x in r))
 def test_other_order(self):self.assertAlmostEqual(stat([(0,2),(0,2),(1,2),(1,1)])['ties'],13/24)
 def test_exact(self):
  r=stat([(1,score('1.000000000000000001')),(0,score('1.0'))]);self.assertEqual(r['ap'],1);self.assertEqual(r['ties'],r['strict'])
 def test_shuffle(self):
  a=self.runit()
  for n in ['roster.csv','scores.csv']:
   f=self.f/n;rows=loadcsv(f);random.Random(5).shuffle(rows);f.write_text('',encoding='utf8')
   with f.open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
  b=self.runit('b')
  for n in ['by_query.csv','summary.csv','frequency.csv','coverage_changes.csv','tie_blocks.csv']:self.assertEqual((a/n).read_bytes(),(b/n).read_bytes())
 def test_duplicate(self):
  with (self.f/'scores.csv').open('a') as f:f.write('Q1,one,A,1\n')
  self.assertRaises(ValueError,self.runit)
 def test_conflict(self):
  with (self.f/'roster.csv').open('a') as f:f.write('Q1,one,0\n')
  self.assertRaises(ValueError,self.runit)
 def test_wrong_label(self):
  (self.f/'scores.csv').write_text('query,candidate,method,score,label\nQ1,one,A,2,0\n');self.assertRaises(ValueError,self.runit)
 def test_unmatched(self):
  with (self.f/'scores.csv').open('a') as f:f.write('Q1,other,A,2\n')
  self.assertRaises(ValueError,self.runit)
 def test_empty_intersection(self):
  (self.f/'scores.csv').write_text('query,candidate,method,score\nQ1,one,A,1\nQ1,two,B,1\n')
  x=loadcsv(self.runit()/'summary.csv');self.assertTrue(all(z['ap']=='' for z in x))
 def test_unknown_denominator(self):
  p=self.f/'config.json';x=json.loads(p.read_text());x['complete_roster']=False;dump(p,x)
  self.assertTrue(all(z['score_coverage']=='' for z in loadcsv(self.runit()/'summary.csv')))
 def test_invalid_number(self):self.assertRaises(ValueError,score,'oops');self.assertIsNone(score('Infinity'))
 def test_direction(self):
  p=self.f/'config.json';x=json.loads(p.read_text());x['direction']='lower';dump(p,x)
  self.assertAlmostEqual(float(loadcsv(self.runit()/'by_query.csv')[0]['ap']),(1/3+1/2)/2)
 def test_scope(self):
  e=additive_check({});self.assertEqual(e['status'],'insufficient_evidence')
  self.assertEqual(additive_check({e['required'][0]:'no'})['status'],'not_met')
  self.assertEqual(additive_check({k:'yes' for k in e['required']})['status'],'insufficient_evidence')
if __name__=='__main__':unittest.main(verbosity=2)
