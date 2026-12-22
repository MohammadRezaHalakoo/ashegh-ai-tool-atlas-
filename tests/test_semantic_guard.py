"""Known development regressions for the source-bound intent guard, no model run."""
import json,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from evaluate_semantic_search import NODE,fuse,evaluate
class GuardRegression(unittest.TestCase):
 def test_v4_known_guard_dispositions(self):
  cases=[]
  for name in ('v4','v5'):cases.extend(json.loads((ROOT/f'tests/search_blind_holdout_{name}.json').read_text())['queries'])
  got=json.loads(subprocess.check_output(['node','-e',NODE],cwd=ROOT,input=json.dumps([v['q'] for v in cases]).encode()))
  for case,row in zip(cases,got):
   self.assertEqual(row['blocked'],not bool(case['relevant']),case['id'])
   if row['blocked']:self.assertEqual(row['results'],[],case['id'])
 def test_rank_and_metrics(self):
  self.assertEqual(fuse(['a','b'],['b','c'])[0],'b')
  result=evaluate([{'relevant':['a','b']},{'relevant':[]}],[['a'],[]])
  self.assertEqual(result['mean_anchor_recall_at5'],.5)
  self.assertEqual(result['negative_abstentions'],1)
if __name__=='__main__':unittest.main()
