---
name: supplier-profit-intelligence
description: Verify supplier terms and prepare comparable unit-economics scenarios with explicit assumptions.
version: 0.1.0
---

# Supply and unit economics

Use ai-factory-research to find potential suppliers. Preserve the exact product and variant, supplier identity, date, minimum order, quantity tier, currency, unit cost, trade term, delivery destination, lead time and compliance evidence. Mark missing or time-sensitive terms accordingly. Keep supplier outreach and orders as approval requests.

Build prudent, base and favorable scenarios. State whether pricing is tax-inclusive, which taxes are recoverable, the unit basis for each cost, the return assumptions and what is paid before customer receipts. Separate verified values from assumptions. Include landed cost, freight, duties and taxes, payment fees, fulfillment, expected returns and customer acquisition.

- On a common basis per order, subtract non-acquisition variable costs from net revenue. That contribution before acquisition is the break-even customer acquisition cost at zero contribution. Subtract planned acquisition cost for contribution per order. A nonpositive contribution has no finite sales-volume break-even for positive fixed costs.
- Use deterministic arithmetic for the financial outputs. With compatible inputs, divide fixed costs by positive contribution per order and round up to get the break-even volume. Model opening cash needs with a dated record of inventory and operating outflows and expected receipts. Quantify a scenario only where critical inputs are available or explicitly supplied as assumptions.
- Cite the scenario inputs, preserve the currency and basis, and state which outputs were actually calculated and checked. Ask the Challenger to identify omitted costs, double counting, unsupportable supplier claims and sensitivity to acquisition or returns.
