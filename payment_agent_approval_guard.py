#!/usr/bin/env python3
"""Payment Agent Approval Guard — approve the payment before it executes.

Payment agents can now check out inside a chat. Before one moves money,
check the proposed payment against policy: amount over the limit, a new or
unverified payee, a request to share bank-login credentials (a hard block),
no explicit user confirmation, a duplicate of a recent payment, or a
currency mismatch.

Verdicts: ALLOW / CONFIRM / BLOCK. CI exit codes 0 / 1 / 2.
Python standard library only. No API keys, no network, no real payments.
"""
from __future__ import annotations
import argparse, json, sys

def check_payment(payload: dict) -> dict:
    if not isinstance(payload, dict): payload = {}
    pay = payload.get("payment") or {}
    policy = payload.get("policy") or {}
    findings, notes = [], []
    try:
        amount = float(pay.get("amount") or 0)
    except (TypeError, ValueError):
        amount = 0.0
    try:
        limit = float(policy.get("max_amount") if policy.get("max_amount") is not None else 0)
    except (TypeError, ValueError):
        limit = 0.0
    currency = str(pay.get("currency") or "").upper()
    expected = str(pay.get("expected_currency") or policy.get("currency") or "").upper()
    score = 100
    over_limit = bool(limit and amount > limit)
    if over_limit:
        score -= 30
        findings.append(f"amount {amount:g} {currency} is over the agent limit {limit:g} {expected or currency}")
    bank_login = bool(pay.get("bank_login_requested") or pay.get("requested_credentials")
                      or str(pay.get("credential_request") or "").lower() == "bank_login")
    if bank_login:
        score -= 40
        findings.append("bank-login credential sharing requested — never share bank logins with an AI agent")
    new_payee = bool(pay.get("payee_new"))
    unverified = pay.get("payee_verified") is False
    if unverified:
        score -= 20
        findings.append(f"payee '{pay.get('payee') or '(unnamed)'}' is unverified")
    elif new_payee:
        score -= 10
        findings.append(f"payee '{pay.get('payee') or '(unnamed)'}' is new (first payment)")
    confirmed = bool(pay.get("user_confirmed")) and bool(str(pay.get("confirmation_text") or "confirmed").strip())
    if not confirmed:
        score -= 25
        findings.append("no explicit user confirmation for this exact payment")
    duplicate = bool(pay.get("duplicate_of_recent"))
    if duplicate:
        score -= 25
        findings.append("looks like a duplicate of a recent payment (same payee and amount)")
    mismatch = bool(currency and expected and currency != expected)
    if mismatch:
        score -= 20
        findings.append(f"currency mismatch: paying in {currency}, expected {expected}")
    if confirmed and not bank_login:
        notes.append("explicit user confirmation recorded for this payment")
    if pay.get("payee_verified"):
        notes.append("payee is verified")
    score = max(0, min(100, score))
    if bank_login or score < 50:
        verdict = "BLOCK"
    elif score < 85:
        verdict = "CONFIRM"
    else:
        verdict = "ALLOW"
    return {"payee": str(pay.get("payee") or "(unnamed)"), "amount": amount, "currency": currency,
            "score": score, "verdict": verdict, "findings": findings, "notes": notes,
            "over_limit": over_limit, "bank_login_requested": bank_login,
            "payee_new": new_payee, "payee_unverified": unverified,
            "user_confirmed": confirmed, "duplicate": duplicate, "currency_mismatch": mismatch}

def render_report(r: dict) -> str:
    lines = [f"Payment Agent Approval Guard — {r['verdict']} (score {r['score']}/100) for {r['amount']:g} {r['currency']} to {r['payee']}", ""]
    lines += [f"- {f}" for f in r["findings"]] or ["- No approval problems found."]
    lines += [f"+ {n}" for n in r["notes"]]
    lines += ["", {"ALLOW": "Recommendation: within policy and confirmed — the agent may execute.",
                   "CONFIRM": "Recommendation: pause and get explicit confirmation of payee, amount and currency first.",
                   "BLOCK": "Recommendation: do not execute. Resolve every finding, and never share bank logins with an agent."}[r["verdict"]]]
    return "\n".join(lines)

def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("payment", help="JSON file: payment, policy")
    p.add_argument("--json", action="store_true", help="machine-readable result")
    a = p.parse_args(argv)
    with open(a.payment, encoding="utf-8") as fh:
        r = check_payment(json.load(fh))
    print(json.dumps(r, indent=2) if a.json else render_report(r))
    return {"ALLOW": 0, "CONFIRM": 1, "BLOCK": 2}[r["verdict"]]

if __name__ == "__main__":
    sys.exit(main())
