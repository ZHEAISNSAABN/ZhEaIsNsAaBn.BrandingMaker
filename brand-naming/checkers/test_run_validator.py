import unittest
from run_validator import validate
class T(unittest.TestCase):
 def test_blocks(self):
  self.assertTrue(validate({"winner":"X","stages":{}})["block_delivery"])
 def test_assumed(self):
  r={"winner":"X","label":"provisional","capabilities":{},"stages":{s:{} for s in ["homework","rooms","provenance","dirty","orbit_search","availability","decision","skipped_gates_disclosure"]}}
  r["stages"]["intake"]={"approver":{"source":"assumed"},"timing":{"source":"user-stated"}}
  r["stages"]["winner_checked"]=["X"]
  self.assertFalse(validate(r)["ok"])
if __name__=="__main__": unittest.main()
