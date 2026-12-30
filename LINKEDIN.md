# LinkedIn post — payment-agent-approval-guard (attach social-card.png)

Payment agents are arriving in chat checkout — AWS in-chat checkout for payment agents with Stripe, PayPal and Amazon Pay (Dec 2026 roundups). At the same time, the UK FCA is warning people not to share bank logins with AI agents.

Both things are true. So the approval gate has to sit before the payment executes, not in the dispute afterwards.

Built: payment-agent-approval-guard — check a payment agent's proposed payment against policy before it moves money.

What it checks:
• Amount over the agent's limit
• Bank-login credential sharing requested — hard block, always
• New or unverified payee
• No explicit user confirmation for this exact payment
• Duplicate of a recent payment
• Currency mismatch
• 0–100 approval score, ALLOW / CONFIRM / BLOCK, CI exit codes

The bundled fictional payment — 4,500 EUR to a new unverified supplier, over a 500 USD limit, asking for bank logins, unconfirmed, duplicated, wrong currency — scores 0/100 BLOCK. A within-limit payment to a verified payee with explicit confirmation scores 100 ALLOW.

13 tests passing, Python stdlib only, no API keys, never touches real money.

GitHub: https://github.com/armanahmed3/payment-agent-approval-guard
Live demo: https://huggingface.co/spaces/flexfitfury9/payment-agent-approval-guard

I build AI receptionists, chatbots, voice agents and agent tooling for clinics and service businesses, and I'm open to remote AI roles and client projects. Building a checkout or payment agent? Message me.

#PaymentAgents #AIAgentSecurity #Fintech #LLMSecurity #BuildInPublic
