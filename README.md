# ma-diligence

On-prem M&A due-diligence Q&A. Boutique investment banks and corp-dev
teams index the deal data-room locally; ask questions; never expose
target-company documents to a cloud LLM.

## Pricing

- **$2,000-10,000 per engagement** (one deal, install-and-train)
- **$5,000/mo** retainer for active deal-flow (5-10 deals/mo)
- **$50K/yr** white-label license for boutique IBs

## Hard compliance

`qa.py` REFUSES to start unless `MA_LOCAL_LLM_URL` resolves to a local
network address. The deal-room contents never reach a cloud API by
design.

## Run

```powershell
cd C:\openclaw-products\ma-diligence
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .

# LM Studio with Qwen running locally

diligence index C:\deals\projectAcme\dataroom --out dataroom.idx
diligence ask --index dataroom.idx "What is the customer concentration risk?"
```

## Roadmap
- [ ] Embedding retrieval (local BGE / nomic)
- [ ] Pre-built diligence-question library (M&A 200-question checklist)
- [ ] Auto-flag suspicious clauses (change-of-control, MAC, etc.)
- [ ] Cross-doc reconciliation (revenue in P&L vs MRR sheet)
- [ ] Audit log of every question asked (for engagement records)
- [ ] PDF export of Q&A session (post-deal artifact)
