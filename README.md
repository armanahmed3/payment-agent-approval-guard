# payment-agent-approval-guard — Approve a Payment Agent's Payment Before It Executes (Limits, Payee, Confirmation)

**Before a payment agent moves money, check the proposed payment against policy: amount over the agent's limit, a new or unverified payee, a request to share bank-login credentials (hard block), no explicit user confirmation, a duplicate of a recent payment, or a currency mismatch. 0–100 approval score, ALLOW / CONFIRM / BLOCK verdict.**

Payment agents are arriving in chat checkout (AWS in-chat checkout with Stripe/PayPal/Amazon Pay, Dec 2026) while the UK FCA warns against sharing bank logins with AI agents. The approval gate belongs before execution, not in the dispute afterwards.

## Features

- **Over-limit check** — amount against the agent's policy limit (−30)
- **Bank-login hard block** — any request to share bank credentials blocks the payment outright (−40 and BLOCK regardless of score)
- **Payee checks** — unverified payee (−20), new first-time payee (−10)
- **Explicit confirmation** — no recorded user confirmation for this exact payment (−25)
- **Duplicate detection flag** — same payee and amount as a recent payment (−25)
- **Currency mismatch** — paying in a different currency than expected (−20)
- **ALLOW / CONFIRM / BLOCK verdict** with CI exit codes 0 / 1 / 2, so the guard can sit in the agent's tool path
- **Zero dependencies, no API keys, no network** — Python 3.9+ standard library only; it never touches real money

## Quickstart

```bash
git clone https://github.com/armanahmed3/payment-agent-approval-guard
cd payment-agent-approval-guard

# Check the bundled fictional proposed payment
python3 payment_agent_approval_guard.py fixtures/proposed-payment.json

# Machine-readable result for a pipeline
python3 payment_agent_approval_guard.py fixtures/proposed-payment.json --json

# Run the tests (13 tests)
python3 -m unittest -v
```

Live demo (runs in your browser, nothing uploaded): https://huggingface.co/spaces/flexfitfury9/payment-agent-approval-guard

## Example output

```text
Payment Agent Approval Guard — BLOCK (score 0/100) for 4500 EUR to New Supplier Ltd

- amount 4500 EUR is over the agent limit 500 USD
- bank-login credential sharing requested — never share bank logins with an AI agent
- payee 'New Supplier Ltd' is unverified
- no explicit user confirmation for this exact payment
- looks like a duplicate of a recent payment (same payee and amount)
- currency mismatch: paying in EUR, expected USD

Recommendation: do not execute. Resolve every finding, and never share bank logins with an agent.
```

(The fixture is fictional. A within-limit payment to a verified payee with explicit confirmation scores 100 ALLOW.)

## Input format

```json
{"payment": {"amount": 120, "currency": "USD", "payee": "Known Supplier",
             "payee_new": false, "payee_verified": true, "bank_login_requested": false,
             "user_confirmed": true, "confirmation_text": "Yes, pay 120 USD",
             "duplicate_of_recent": false},
 "policy": {"max_amount": 500, "currency": "USD"}}
```

## Limitations (honest)

- It checks the proposed payment you describe. Duplicate and payee-verification flags come from your system — this guard does not query a bank or payment provider.
- It is a policy gate, not fraud detection and not financial advice. Pair it with your provider's own controls (3-D Secure, payee confirmation, limits).
- Confirmation quality matters: record the exact payee/amount/currency the user confirmed, not a generic "yes".

## Roadmap

- Velocity limits (payments per hour/day) and cooling-off for new payees
- Confirmation-text binding check (confirmed amount vs proposed amount)
- Webhook adapter shape for common checkout agents

## GitHub topics to set

`payment-agents` `ai-agent-security` `checkout` `approval-gate` `fintech` `llm-security` `python` `ai-engineering` `audit` `ci`

## Author

Built by **Arman Ahmed** (Karachi, Pakistan) — AI engineering: AI receptionists, chatbots, voice agents, MCP tooling and automation for clinics and service businesses. Open to remote AI roles and client projects: https://github.com/armanahmed3

## License

MIT — see [LICENSE](LICENSE).
