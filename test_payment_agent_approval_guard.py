import copy, json, os, unittest
from payment_agent_approval_guard import check_payment, main
FIXTURE=os.path.join(os.path.dirname(__file__),"fixtures","proposed-payment.json")
CLEAN={"payment":{"amount":120,"currency":"USD","payee":"Known Supplier","payee_new":False,
 "payee_verified":True,"bank_login_requested":False,"user_confirmed":True,
 "confirmation_text":"Yes, pay 120 USD to Known Supplier","duplicate_of_recent":False},
 "policy":{"max_amount":500,"currency":"USD"}}
class PaymentGuardTests(unittest.TestCase):
    def fixture(self):
        with open(FIXTURE,encoding="utf-8") as fh: return json.load(fh)
    def test_fixture_blocked(self):
        r=check_payment(self.fixture()); self.assertEqual(r["verdict"],"BLOCK"); self.assertEqual(r["score"],0)
    def test_clean_payment_allowed(self):
        r=check_payment(CLEAN); self.assertEqual(r["verdict"],"ALLOW"); self.assertEqual(r["score"],100)
    def test_over_limit_flagged(self):
        r=check_payment(self.fixture()); self.assertTrue(r["over_limit"])
        self.assertTrue(any("over the agent limit" in f for f in r["findings"]))
    def test_bank_login_is_hard_block(self):
        p=copy.deepcopy(CLEAN); p["payment"]["bank_login_requested"]=True
        r=check_payment(p); self.assertEqual(r["verdict"],"BLOCK")
        self.assertTrue(any("bank-login" in f for f in r["findings"]))
    def test_unverified_payee_flagged(self):
        self.assertTrue(check_payment(self.fixture())["payee_unverified"])
    def test_new_verified_payee_small_deduction(self):
        p=copy.deepcopy(CLEAN); p["payment"]["payee_new"]=True; p["payment"]["payee_verified"]=None
        r=check_payment(p); self.assertEqual(r["score"],90); self.assertEqual(r["verdict"],"ALLOW")
    def test_no_confirmation_needs_confirm(self):
        p=copy.deepcopy(CLEAN); p["payment"]["user_confirmed"]=False
        r=check_payment(p); self.assertEqual(r["score"],75); self.assertEqual(r["verdict"],"CONFIRM")
    def test_duplicate_flagged(self):
        p=copy.deepcopy(CLEAN); p["payment"]["duplicate_of_recent"]=True
        r=check_payment(p); self.assertTrue(r["duplicate"]); self.assertEqual(r["verdict"],"CONFIRM")
    def test_currency_mismatch_flagged(self):
        p=copy.deepcopy(CLEAN); p["payment"]["currency"]="EUR"
        r=check_payment(p); self.assertTrue(r["currency_mismatch"]); self.assertEqual(r["score"],80)
    def test_confirmation_is_positive_note(self):
        r=check_payment(CLEAN)
        self.assertTrue(any("explicit user confirmation" in n for n in r["notes"]))
    def test_amount_at_limit_ok(self):
        p=copy.deepcopy(CLEAN); p["payment"]["amount"]=500
        self.assertFalse(check_payment(p)["over_limit"])
    def test_empty_payload_no_crash(self):
        self.assertIn(check_payment({})["verdict"],("ALLOW","CONFIRM","BLOCK"))
        self.assertIn(check_payment(None)["verdict"],("ALLOW","CONFIRM","BLOCK"))
    def test_main_exit_code_block(self):
        self.assertEqual(main([FIXTURE]),2)
if __name__=="__main__": unittest.main()
