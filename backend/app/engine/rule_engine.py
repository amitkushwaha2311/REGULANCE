"""Pure deterministic FSSAI regulatory rule engine (P1-P6 precedence, UQ-01 safe)."""

import hashlib
import json
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from backend.app.corpus.loader import compute_source_hash

TIER_ORDER: dict[str, int] = {"BASIC": 1, "STATE": 2, "CENTRAL": 3}
ORDER_TO_TIER: dict[int, str] = {1: "BASIC", 2: "STATE", 3: "CENTRAL"}

TURNOVER_BASIC_MAX = 15_000_000      # Rs 1.5 Crore (effective 2026-04-01)
TURNOVER_STATE_MAX = 500_000_000     # Rs 50 Crore (effective 2026-04-01)
CAPACITY_BASIC_MAX_KG = 100.0        # 100 kg/day
CAPACITY_STATE_MAX_KG = 2000.0       # 2 MT/day (2,000 kg/day)

REQUIRED_FACT_KEYS = (
    "annual_turnover_inr",
    "daily_capacity_kg",
    "entity_type",
    "multi_state_operations",
    "import_export",
)

CLARIFICATION_PROMPTS: dict[str, dict[str, str]] = {
    "annual_turnover_inr": {
        "en": "What is your estimated or actual annual turnover (in INR)?",
        "hi": "आपका अनुमानित या वास्तविक वार्षिक टर्नओवर (रुपये में) कितना है?",
        "gu": "તમારું અંદાજિત કે વાસ્તવિક વાર્ષિક ટર્નઓવર (રૂપિયામાં) કેટલું છે?",
        "mr": "तुमचा अंदाजे किंवा प्रत्यक्ष वार्षिक टर्नओव्हर (रुपयांमध्ये) किती आहे?",
        "bn": "আপনার আনুমানিক বা প্রকৃত বার্ষিক টার্নওভার (টাকায়) কত?",
        "ta": "உங்கள் மதிப்பிடப்பட்ட அல்லது உண்மையான ஆண்டு வருமானம் (ரூபாயில்) எவ்வளவு?",
    },
    "daily_capacity_kg": {
        "en": "What is your installed daily production capacity (in kg/day)?",
        "hi": "आपकी दैनिक उत्पादन क्षमता (किलो प्रतिदिन) कितनी है?",
        "gu": "તમારી દૈનિક ઉત્પાદન ક્ષમતા (કિલો પ્રતિદિન) કેટલી છે?",
        "mr": "तुमची दैनिक उत्पादन क्षमता (किलो प्रतिदिन) किती आहे?",
        "bn": "আপনার দৈনিক উৎপাদন ক্ষমতা (কেজি/দিন) কত?",
        "ta": "உங்கள் தினசரி உற்பத்தி திறன் (கிலோ/நாள்) எவ்வளவு?",
    },
    "entity_type": {
        "en": "What is your business entity type (Proprietorship, Partnership, Pvt Ltd, LLP)?",
        "hi": "आपका व्यवसाय किस प्रकार का है (प्रोपराइटरशिप, पार्टनरशिप, प्राइवेट लिमिटेड)?",
        "gu": "તમારા વ્યવસાયનો પ્રકાર શું છે (પ્રોપરાઇટરશિપ, પાર્ટનરશિપ, પ્રાઇવેટ લિમિટેડ)?",
        "mr": "तुमच्या व्यवसायाचा प्रकार कोणता आहे (प्रोप्रायटरशिप, पार्टनरशिप, प्रायव्हेट लिमिटेड)?",
        "bn": "আপনার ব্যবসার ধরন কী (প্রোপ্রাইটরশিপ, পার্টনারশিপ, প্রাইভেট লিমিটেড)?",
        "ta": "உங்கள் நிறுவனத்தின் வகை என்ன (தனிநபர், கூட்டாண்மை, பிரைவேட் லிமிடெட்)?",
    },
    "multi_state_operations": {
        "en": "Do you operate manufacturing units or offices in more than one state?",
        "hi": "क्या आपका व्यवसाय एक से अधिक राज्यों में संचालित होता है?",
        "gu": "શું તમારો વ્યવસાય એક કરતાં વધુ રાજ્યોમાં કાર્યરત છે?",
        "mr": "तुमचा व्यवसाय एकापेक्षा जास्त राज्यांत चालतो का?",
        "bn": "আপনার ব্যবসা কি একাধিক রাজ্যে পরিচালিত হয়?",
        "ta": "உங்கள் வணிகம் ஒன்றுக்கும் மேற்பட்ட மாநிலங்களில் செயல்படுகிறதா?",
    },
    "import_export": {
        "en": "Do you import ingredients/food or export finished snacks outside India?",
        "hi": "क्या आप भारत के बाहर से सामग्री आयात या उत्पाद निर्यात करते हैं?",
        "gu": "શું તમે ભારતની બહારથી કાચો માલ આયાત કે ઉત્પાદન નિકાસ કરો છો?",
        "mr": "तुम्ही भारताबाहेरून साहित्य आयात किंवा उत्पादन निर्यात करता का?",
        "bn": "আপনি কি ভারতের বাইরে থেকে উপাদান আমদানি বা পণ্য রপ্তানি করেন?",
        "ta": "நீங்கள் இந்தியாவிற்கு வெளியே இருந்து மூலப்பொருள் இறக்குமதி அல்லது ஏற்றுமதி செய்கிறீர்களா?",
    },
}


@dataclass(frozen=True)
class EvidenceSpec:
    rule_id: str
    source_id: str
    provision_id: str
    is_conflict_flag: bool = False
    supporting_fact_keys: tuple[str, ...] = ()


@dataclass
class EngineResult:
    pathway_tier: str
    status: str
    normalized_facts: dict[str, Any]
    normalized_facts_hash: str
    evidence_specs: list[EvidenceSpec] = field(default_factory=list)
    clarifications: list[dict[str, Any]] = field(default_factory=list)
    escalation: dict[str, Any] | None = None
    future_advisories: list[str] = field(default_factory=list)
    superseded_notes: list[str] = field(default_factory=list)


def compute_facts_hash(facts: dict[str, Any]) -> str:
    """Deterministic SHA-256 hash of canonical sorted confirmed facts."""
    payload = json.dumps(facts, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def eval_turnover_tier(annual_turnover_inr: float) -> str:
    if annual_turnover_inr <= TURNOVER_BASIC_MAX:
        return "BASIC"
    if annual_turnover_inr <= TURNOVER_STATE_MAX:
        return "STATE"
    return "CENTRAL"


def eval_capacity_tier(capacity_kg_day: float) -> str:
    if capacity_kg_day <= CAPACITY_BASIC_MAX_KG:
        return "BASIC"
    if capacity_kg_day <= CAPACITY_STATE_MAX_KG:
        return "STATE"
    return "CENTRAL"


def max_tier(tier_a: str, tier_b: str) -> str:
    return ORDER_TO_TIER[max(TIER_ORDER[tier_a], TIER_ORDER[tier_b])]


def evaluate_rules(
    confirmed_facts: dict[str, Any],
    sources_by_id: dict[str, dict[str, Any]],
    eval_date: date,
) -> EngineResult:
    """Execute P1-P6 deterministic regulatory evaluation."""
    facts_hash = compute_facts_hash(confirmed_facts)

    # Collect future advisories (e.g. 2027-07-01) and superseded notices (12L) without enforcing them
    future_advisories: list[str] = []
    superseded_notes: list[str] = []
    for src in sources_by_id.values():
        eff = date.fromisoformat(src["effective_date"])
        if src["superseded_status"] == "FUTURE" or eff > eval_date:
            future_advisories.append(
                f"{src['source_id']} ({src['title']}) takes effect on {src['effective_date']} — not enforced as of {eval_date.isoformat()}."
            )
        elif src["superseded_status"] == "SUPERSEDED":
            superseded_notes.append(
                f"{src['source_id']} ({src['title']}) is SUPERSEDED and excluded from active evaluation."
            )

    # P1: Missing or unconfirmed required facts -> Fail closed
    missing_keys = [k for k in REQUIRED_FACT_KEYS if confirmed_facts.get(k) is None]
    if missing_keys:
        clarifications = [
            {
                "missing_fact_key": k,
                "question_by_lang": CLARIFICATION_PROMPTS.get(k, {"en": f"Please confirm {k}."}),
            }
            for k in missing_keys
        ]
        return EngineResult(
            pathway_tier="NEEDS_CLARIFICATION",
            status="UNRESOLVED",
            normalized_facts=confirmed_facts,
            normalized_facts_hash=facts_hash,
            clarifications=clarifications,
            future_advisories=future_advisories,
            superseded_notes=superseded_notes,
        )

    # P2: Source integrity & staleness check (verify SHA-256, verification_status, & effective dates on active sources)
    for sid in ("SRC-01", "SRC-02", "SRC-03", "SRC-07", "SRC-08", "SRC-09"):
        src = sources_by_id.get(sid)
        if not src or src.get("verification_status") != "VERIFIED":
            return EngineResult(
                pathway_tier="ESCALATE",
                status="UNRESOLVED",
                normalized_facts=confirmed_facts,
                normalized_facts_hash=facts_hash,
                escalation={
                    "trigger_type": "CONFLICT",
                    "summary": f"Required regulatory source {sid} is missing or unverified.",
                    "conflicting_source_ids": [sid],
                    "recommended_authority": "FSSAI Helpdesk / Regulatory Verification Lead",
                },
                future_advisories=future_advisories,
                superseded_notes=superseded_notes,
            )
        if src.get("sha256_hash") != compute_source_hash(src):
            return EngineResult(
                pathway_tier="ESCALATE",
                status="UNRESOLVED",
                normalized_facts=confirmed_facts,
                normalized_facts_hash=facts_hash,
                escalation={
                    "trigger_type": "CONFLICT",
                    "summary": f"Source integrity SHA-256 mismatch detected for {sid}. Failing closed.",
                    "conflicting_source_ids": [sid],
                    "recommended_authority": "System Administrator / Regulatory Verification Lead",
                },
                future_advisories=future_advisories,
                superseded_notes=superseded_notes,
            )
        eff_date_str = src.get("effective_date")
        is_future_or_superseded = src.get("superseded_status") in {"FUTURE", "SUPERSEDED"} or (
            isinstance(eff_date_str, str) and date.fromisoformat(eff_date_str) > eval_date
        )
        if is_future_or_superseded:
            return EngineResult(
                pathway_tier="ESCALATE",
                status="UNRESOLVED",
                normalized_facts=confirmed_facts,
                normalized_facts_hash=facts_hash,
                escalation={
                    "trigger_type": "CONFLICT",
                    "summary": (
                        f"Required regulatory source {sid} is not active as of {eval_date.isoformat()} "
                        f"(effective_date={eff_date_str}, status={src.get('superseded_status')}). Failing closed."
                    ),
                    "conflicting_source_ids": [sid],
                    "recommended_authority": "FSSAI Helpdesk / Regulatory Verification Lead",
                },
                future_advisories=future_advisories,
                superseded_notes=superseded_notes,
            )

    # P3: Out-of-scope / Specialized Category Gate (Nutraceuticals / NSF / Therapeutic claims)
    has_nutra = confirmed_facts.get("has_nutraceutical_or_therapeutic_claim") is True
    uses_nsf = confirmed_facts.get("uses_non_specified_ingredient") is True
    if has_nutra or uses_nsf:
        p3_evidence: list[EvidenceSpec] = []
        if has_nutra:
            p3_evidence.append(
                EvidenceSpec(
                    rule_id="ELIG-07",
                    source_id="SRC-08",
                    provision_id="SRC-08:NUTRA",
                    supporting_fact_keys=("has_nutraceutical_or_therapeutic_claim",),
                )
            )
        if uses_nsf:
            p3_evidence.append(
                EvidenceSpec(
                    rule_id="ELIG-07",
                    source_id="SRC-09",
                    provision_id="SRC-09:NSF",
                    supporting_fact_keys=("uses_non_specified_ingredient",),
                )
            )
        return EngineResult(
            pathway_tier="ESCALATE",
            status="UNRESOLVED",
            normalized_facts=confirmed_facts,
            normalized_facts_hash=facts_hash,
            evidence_specs=p3_evidence,
            escalation={
                "trigger_type": "OUT_OF_SCOPE",
                "summary": "Product involves nutraceutical/botanical extracts, non-specified ingredients, or therapeutic health claims outside standard packaged-snacks MVP.",
                "conflicting_source_ids": ["SRC-08", "SRC-09"],
                "recommended_authority": "FSSAI Central Licensing Authority / Qualified Food Regulatory Specialist",
            },
            future_advisories=future_advisories,
            superseded_notes=superseded_notes,
        )

    # P4: UQ-01 Non-Bypassable Capacity vs Turnover Conflict Gate
    turnover = float(confirmed_facts["annual_turnover_inr"])
    installed_cap = float(confirmed_facts.get("installed_capacity_kg_day") or confirmed_facts["daily_capacity_kg"])
    actual_cap = confirmed_facts.get("actual_production_kg_day")

    t_tier = eval_turnover_tier(turnover)
    c_tier = eval_capacity_tier(installed_cap)

    crosses_2mt_actual_vs_installed = (
        actual_cap is not None
        and (
            (installed_cap > CAPACITY_STATE_MAX_KG and float(actual_cap) <= CAPACITY_STATE_MAX_KG)
            or (installed_cap <= CAPACITY_STATE_MAX_KG and float(actual_cap) > CAPACITY_STATE_MAX_KG)
        )
    )
    if (c_tier == "CENTRAL" and t_tier in {"BASIC", "STATE"}) or crosses_2mt_actual_vs_installed:
        return EngineResult(
            pathway_tier="ESCALATE",
            status="UNRESOLVED",
            normalized_facts=confirmed_facts,
            normalized_facts_hash=facts_hash,
            evidence_specs=[
                EvidenceSpec(
                    rule_id="ELIG-03",
                    source_id="SRC-01",
                    provision_id="SRC-01:SCH1_CENTRAL",
                    is_conflict_flag=True,
                    supporting_fact_keys=("daily_capacity_kg",),
                ),
                EvidenceSpec(
                    rule_id="ELIG-04" if t_tier == "STATE" else "ELIG-06",
                    source_id="SRC-02",
                    provision_id="SRC-02:TURNOVER_TIERS",
                    is_conflict_flag=True,
                    supporting_fact_keys=("annual_turnover_inr",),
                ),
            ],
            escalation={
                "trigger_type": "CONFLICT",
                "summary": "UQ-01 Unresolved Conflict: Schedule 1 (> 2 MT/day capacity) vs. revised 2026 turnover band (<= Rs 50 Cr) or installed vs. actual production discrepancy.",
                "conflicting_source_ids": ["SRC-01", "SRC-02"],
                "recommended_authority": "State/Central FSSAI Licensing Authority or Food Safety Mitra",
            },
            future_advisories=future_advisories,
            superseded_notes=superseded_notes,
        )

    # P5: Special Category Mandatory Central Overrides (Note: marketplace_seller does NOT force Central)
    if (
        confirmed_facts.get("import_export") is True
        or confirmed_facts.get("is_100_pct_eou") is True
        or confirmed_facts.get("multi_state_operations") is True
    ):
        return EngineResult(
            pathway_tier="CENTRAL",
            status="APPLICABLE",
            normalized_facts=confirmed_facts,
            normalized_facts_hash=facts_hash,
            evidence_specs=[
                EvidenceSpec(
                    rule_id="ELIG-01",
                    source_id="SRC-01",
                    provision_id="SRC-01:SCH1_CENTRAL",
                    supporting_fact_keys=("import_export", "multi_state_operations"),
                )
            ],
            future_advisories=future_advisories,
            superseded_notes=superseded_notes,
        )

    # P6: Standard Turnover & Capacity Max-Tier
    final_tier = max_tier(t_tier, c_tier)
    evidence: list[EvidenceSpec] = []
    if final_tier == "CENTRAL":
        evidence.append(EvidenceSpec("ELIG-02", "SRC-02", "SRC-02:TURNOVER_TIERS", False, ("annual_turnover_inr",)))
    elif final_tier == "STATE":
        if t_tier == "STATE":
            evidence.append(EvidenceSpec("ELIG-04", "SRC-02", "SRC-02:TURNOVER_TIERS", False, ("annual_turnover_inr",)))
        if c_tier == "STATE":
            evidence.append(EvidenceSpec("ELIG-05", "SRC-03", "SRC-03:MFG_CAP", False, ("daily_capacity_kg",)))
    else:
        evidence.append(EvidenceSpec("ELIG-06", "SRC-02", "SRC-02:TURNOVER_TIERS", False, ("annual_turnover_inr", "daily_capacity_kg")))

    if confirmed_facts.get("marketplace_seller") is True:
        evidence.append(EvidenceSpec("ELIG-06", "SRC-07", "SRC-07:ECOM_SELLER", False, ("marketplace_seller",)))

    return EngineResult(
        pathway_tier=final_tier,
        status="APPLICABLE",
        normalized_facts=confirmed_facts,
        normalized_facts_hash=facts_hash,
        evidence_specs=evidence,
        future_advisories=future_advisories,
        superseded_notes=superseded_notes,
    )
