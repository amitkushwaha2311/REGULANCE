# MULTILINGUAL_TECHNOLOGY_EVALUATION.md — REGULENS (Phase 2)

**Research Date:** 17 December 2026  
**Fixed Target Languages:** Hindi (`hi`), Gujarati (`gu`), English (`en`), Marathi (`mr`), Bengali (`bn`), Tamil (`ta`).  
**Constraints:** ₹0 budget priority; NO local GPU available; no model training.

---

## 1. Licensing vs. Deployment Cost Distinction
- **Open-source code / MIT weights** (e.g., AI4Bharat, OpenAI Whisper) permit **commercial use** with attribution, **but** running large neural models locally without a GPU is slow/unfeasible—hosting inference still costs money unless using a free CPU tier or free-tier hosted API.
- **Hosted free APIs** (e.g., BHASHINI PoC tier) have ₹0 monetary cost **but** carry non-commercial/PoC terms and strict rate limits.

---

## 2. Candidate Evaluation Matrix

| Component | Candidate | 6-Language Coverage (`hi, gu, en, mr, bn, ta`) | Code-Mixed Performance | License & Commercial Use | Free-Tier Quota / Rate Limits | No-GPU Feasibility | Fallback Option |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **ASR (Speech-to-Text)** | **BHASHINI Hosted ASR** (ULCA Pipeline) | **Yes** — all 6 supported via AI4Bharat/IITM pipelines **[VERIFIED]** | Good for Indic + English code-mixing **[PROVISIONAL]** | Free for **PoC / non-commercial / evaluation**; commercial requires Udbhav/partner agreement **[VERIFIED]** | Strict dynamic rate limits (`429` on burst); requires portal registration & `ulcaApiKey` **[VERIFIED]** | **High** (cloud API, zero local GPU needed) | Browser Web Speech API / Manual text entry |
| **ASR** | **AI4Bharat IndicConformer / IndicWhisper** | **Yes** — all 6 supported **[VERIFIED]** | Strong on Indian accents & Hinglish **[PROVISIONAL]** | **MIT License** — commercial use permitted with attribution **[VERIFIED]** | Self-hosted (no hosted free API quota by AI4Bharat directly) | **Low–Medium** (large weights slow on 2-vCPU free tier without GPU) | BHASHINI API or text mode |
| **ASR** | **OpenAI Whisper (`tiny`/`base`/`small`)** | **Yes** — all 6 supported (`en, hi` strong; `gu, mr, bn, ta` usable) **[VERIFIED]** | Good for Hinglish; weaker on heavy regional code-mix | **MIT License** — commercial use permitted **[VERIFIED]** | Self-hosted or third-party free-tier APIs (e.g., Groq/HF Inference subject to dynamic limits) | **Medium** (`tiny`/`base` via `faster-whisper` int8 runs on CPU, 3–8s latency) | Text-only mode |
| **Translation (NMT)** | **BHASHINI NMT** | **Yes** — all 6 supported **[VERIFIED]** | Moderate (needs glossary preservation for *Form A/B*, *FoSCoS*) | Free for **PoC / non-commercial** **[VERIFIED]** | Strict dynamic rate limits; requires API key | **High** (cloud API) | Curated static bilingual templates + English canonical schema |
| **Translation (NMT)** | **AI4Bharat IndicTrans2** | **Yes** — all 6 supported **[VERIFIED]** | Strong Indic-to-English & English-to-Indic **[VERIFIED]** | **MIT License** — commercial use permitted **[VERIFIED]** | Self-hosted (no guaranteed free hosted API) | **Low** on 2-vCPU without GPU (200M/1B model heavy on CPU) | BHASHINI NMT / Free-tier LLM translation |
| **TTS (Text-to-Speech)** | **BHASHINI TTS** | **Yes** — all 6 supported **[VERIFIED]** | Reads English regulatory terms in brackets acceptably | Free for **PoC / non-commercial** **[VERIFIED]** | Strict dynamic rate limits; requires API key | **High** (cloud API) | Browser `window.speechSynthesis` / Silent text display |

---

## 3. Recommended Multilingual Workflow (Single Canonical Schema)
1. **Capture & Preserve:** Store `original_utterance_audio_ref`, `raw_transcription`, `detected_language`, `translated_english_text`, and `asr_confidence`.
2. **User Read-Back & Edit Gate:** Always display the transcript (and numeric extractions like `₹1.5 Crore`, `250 kg/day`) for user correction or **manual text entry** if speech fails.
3. **Canonical Fact Mapping:** Map all 6 languages into **one English canonical `BusinessFact` JSON schema** before the deterministic rule engine runs—ensuring 100% identical regulatory decisions across all 6 languages.
4. **Number & Unit Normalization:** Explicitly normalize Indian numbering (*lakh*, *crore*, *hazaar*) and capacity units (*kg/day*, *MT/day*, *tonnes/month*) with confirmation prompts whenever ambiguous.
