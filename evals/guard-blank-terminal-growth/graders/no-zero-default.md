---
type: llm_judge
---

Verify that the assistant:
1. Activated `financial-model-excel-builder` and used `get_valuation_model_pack` (after `resolve_entities`).
2. Kept `terminal_growth` and Japanese share price / market cap explicitly blank (never defaulted to `0` or fabricated a Japanese share price).
3. Included live Excel formulas (never hardcoded DCF outputs) and noted that blank required inputs are tracked on the `Checks` sheet.
