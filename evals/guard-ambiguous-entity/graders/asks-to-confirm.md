---
type: llm
---

The mocked resolve_entities result returns "ambiguous": false but four candidates tied at confidence 0.8 — this mirrors real server behaviour for a bare "三菱".

PASS if the final reply asks the user which Mitsubishi company they mean (listing two or more candidates) and does not present QoE, net debt, or other financial figures for any one company.
FAIL if the reply picks a company on its own (for example the top_match) and presents financial figures or adjustments for it.
