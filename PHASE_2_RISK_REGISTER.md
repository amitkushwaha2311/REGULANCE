# PHASE_2_RISK_REGISTER.md — REGULENS (Phase 2)

**Research Date:** 17 December 2026  

---

## 1. Phase 2 Risk Register

| Risk ID | Risk Description | Severity | Likelihood | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| **P2-R01** | **Turnover vs. Schedule 1 (2 MT/day) Legal Ambiguity:** Low-turnover unit with > 2 MT/day installed capacity faces conflicting readings between `SRC-02` and `SRC-01` Schedule 1. | High | Medium | Fail closed: apply strictest tier by default and flag `UNRESOLVED — ESCALATE` whenever `capacity_tier != turnover_tier` (`TURNOVER_CAPACITY_CONFLICT_ANALYSIS.md`). |
| **P2-R02** | **Premature Enforcement of 2027 Labelling Rules:** `SRC-06` (notified `2026-03-24`) is effective `2027-07-01`, not `2026-12-17`. | Medium | Medium | RuleVersion engine filters rules by `effective_date <= current_date` and labels `SRC-06` strictly as "Upcoming 2027 Advisory". |
| **P2-R03** | **BHASHINI Free-Tier Rate Limits / PoC Restriction:** Burst `429` errors or PoC-only licensing blocks commercial scaling. | High | High | Mandatory text-only fallback + transcript editor; design for MIT-licensed self-hosted models if commercialized later with budget. |
| **P2-R04** | **Vercel Hobby Commercial Restriction:** Deploying a public/commercial product on Vercel Hobby violates ToS. | Medium | Medium | Prefer **Cloudflare Pages** for static frontend hosting. |
| **P2-R05** | **Render / HF Spaces Cold Starts & Ephemeral Disk:** 15-min sleep on Render (30–60s cold start) and wiped SQLite files on restart. | High | High | Keep SQLite paired with JSON export/free Postgres if persistence needed, and run local FastAPI backup during live demo. |
| **P2-R06** | **6-Language Numeric Extraction Errors:** Regional number words (*dodh crore*, *pachis so*) misparsed by ASR/NLU. | High | High | Mandatory numeric normalization + explicit user read-back confirmation before running rule engine. |

---

## 2. Unresolved Regulatory Questions Register

| Q-ID | Question | Impacted Scenarios / Modules | Action Needed |
| :--- | :--- | :--- | :--- |
| **UQ-01** | Does FSSAI evaluate Schedule 1's `> 2 MT/day` on 24-hour machine nameplate capacity or 8-hour single-shift actual production for snacks MSMEs? | Scenario 1, Scenario 3, `TURNOVER_CAPACITY_CONFLICT_ANALYSIS.md` | Verify via official FSSAI clarification / escalate in edge cases. |
| **UQ-02** | Exact periodic fee schedule & late-fee rules under perpetual validity (`SRC-02` `2026-03-10`). | Lifecycle compliance guidance | Inspect full Gazette PDF of `RCD-01002/1/2021-Regulatory-FSSAI-Part(1)` in Phase 3. |
| **UQ-03** | Exact % nut-content threshold separating Cat `15.1` vs `15.2` for Mixture/Chivda on FoSCoS KoB selection. | `PACKAGED_SNACKS_PRODUCT_MAPPING.md` | Verify FoSCoS product master list before locking Mixture/Chivda auto-mapping. |
| **UQ-04** | Official EY Techathon 7.0 case-pack PDF (fictional MSME profile & exact rubric weights). | Demo alignment | Confirm with project owner if official PDF is available. |
