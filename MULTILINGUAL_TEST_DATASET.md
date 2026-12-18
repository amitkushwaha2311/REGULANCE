# MULTILINGUAL_TEST_DATASET.md — REGULENS (Phase 2)

**Research Date:** 17 December 2026  
**Coverage:** 30 test utterances across all 6 target languages (`hi`, `gu`, `en`, `mr`, `bn`, `ta`) and all 10 required speech phenomena (ordinary speech, code-mixed, turnover, production quantities, installed capacity, product names, addresses, missing info, corrections, ambiguous numbers).

---

## 30 Multilingual Test Utterances

| ID | Lang | Category | Utterance | Expected Canonical Extraction / System Action |
| :--- | :--- | :--- | :--- | :--- |
| **UTT-01** | `hi` | Ordinary + Product | "मैं इंदौर में आलू चिप्स और भुजिया बनाने का छोटा कारखाना चलाता हूँ।" | `location=Indore, MP`; `products=[potato chips, bhujia]`; `activity=mfg`; ask turnover & capacity. |
| **UTT-02** | `hi` | Turnover | "मेरा सालाना टर्नओवर लगभग अस्सी लाख रुपये है।" | `annual_turnover_inr=8000000` (₹80 lakh). |
| **UTT-03** | `hi` | Production Qty | "हम रोज़ करीब 80 किलो नमकीन बनाते हैं।" | `daily_production_kg=80`; ask installed capacity & state count. |
| **UTT-04** | `hi` | Correction | "माफ़ कीजिए, 80 किलो नहीं, नई मशीन के बाद 250 किलो प्रतिदिन हो गया है।" | Update `daily_capacity_kg=250`; re-run rule engine (Basic → State). |
| **UTT-05** | `hi` | Missing Info | "मेरे पास बस आधार कार्ड और बिजली का बिल है, फॉर्म बी बना दो।" | Status=`NEEDS_CLARIFICATION`; ask turnover, capacity, entity type, blueprint, water report. |
| **UTT-06** | `hi/en` | Code-Mixed | "Sir, mera Pune mein banana chips ka unit hai, turnover 1.2 crore aur capacity 150 kg per day hai." | `city=Pune`; `turnover=12000000`; `capacity=150 kg/day` → State License (capacity > 100 kg/day). |
| **UTT-07** | `gu` | Ordinary + Product | "હું રાજકોટમાં તીખી ગાંઠિયા અને ચવાણું બનાવું છું." | `location=Rajkot, GJ`; `products=[gathiya, chivda/mixture]`; `activity=mfg`. |
| **UTT-08** | `gu` | Turnover + Capacity | "અમારું વાર્ષિક ટર્નઓવર દોઢ કરોડથી ઓછું છે પણ મશીનની ક્ષમતા રોજની 300 કિલો છે." | `turnover <= 15000000`; `installed_capacity=300 kg/day` → State License. |
| **UTT-09** | `gu` | Ambiguous Number | "રોજનું પંદર સો કે પચીસ સો કિલો જેવું બને છે, પાક્કું યાદ નથી." | `daily_capacity=AMBIGUOUS (1500 or 2500 kg/day)` → **Must clarify** (crosses 2 MT/day boundary!). |
| **UTT-10** | `gu/en` | Code-Mixed + Export | "Ahmedabad GIDC ma unit chhe, pan Dubai export karvanu chhe." | `city=Ahmedabad`; `export=true` → Central License override. |
| **UTT-11** | `gu` | Missing Info | "અમારી ભાગીદારી પેઢી છે, લાયસન્સ માટે કયા કાગળો જોઈએ?" | `entity_type=PARTNERSHIP`; ask turnover, capacity, state count before Form A vs Form B. |
| **UTT-12** | `mr` | Ordinary + Address | "माझा नाशिकमध्ये सातपूर एमआयडीसी येथे बटाटा वेफर्सचा कारखाना आहे." | `address=Satpur MIDC, Nashik, MH`; `products=[potato chips]`; `activity=mfg`. |
| **UTT-13** | `mr` | Turnover + Correction | "मागच्या वर्षी टर्नओवर पन्नास लाख होता, पण या वर्षी दोन कोटी होईल." | Confirm projected `turnover=20000000` (₹2 Cr) → State License band. |
| **UTT-14** | `mr/en` | Code-Mixed + E-Commerce | "Aamhi chivda banavto ani Amazon var vikto, Central license lagel ka?" | `product=chivda`; `sales_channel=third_party_marketplace` → clarify turnover/capacity; do NOT auto-classify as e-commerce FBO. |
| **UTT-15** | `mr` | Installed Capacity | "मशीनची क्षमता दिवसाची अडीच टन आहे पण आम्ही फक्त 500 किलोच बनवतो." | `installed_capacity=2500 kg/day (>2 MT)`; `actual_output=500 kg/day` → Flag Schedule 1 vs actual output conflict (`ESCALATE`). |
| **UTT-16** | `mr` | Missing Docs | "आमच्याकडे पाण्याचा टेस्ट रिपोर्ट नाहीये, बोअरवेलचे पाणी वापरतो." | `water_test_report=MISSING` → Block Form B readiness; explain NABL/recognized lab requirement. |
| **UTT-17** | `bn` | Ordinary + Product | "আমি কলকাতায় ঝুরি ভাজা আর চানাচুর তৈরি করি।" | `location=Kolkata, WB`; `products=[bhujia/sev, mixture]`; `activity=mfg`. |
| **UTT-18** | `bn` | Turnover | "আমার বছরে ব্যবসার পরিমাণ প্রায় এক কোটি কুড়ি লক্ষ টাকা।" | `annual_turnover_inr=12000000` (₹1.20 Cr ≤ ₹1.5 Cr). |
| **UTT-19** | `bn/en` | Code-Mixed + Capacity | "Amader machine er daily capacity 90 kg, kintu 2-to state e supply kori." | `capacity=90 kg/day`; `multi_state=true` → Clarify if multi-state branches/HO exist (Central License check). |
| **UTT-20** | `bn` | Ambiguous Number | "মাসে প্রায় দশ থেকে পনেরো লাখ টাকার মাল বিক্রি হয়।" | Monthly ₹10–15L = ₹1.2–1.8 Cr/year (straddles ₹1.5 Cr threshold!) → **Must clarify** exact annual turnover. |
| **UTT-21** | `bn` | Correction | "আগের ঠিকানাটা ভুল ছিল, নতুন ঠিকানা হাওড়া ইন্ডাস্ট্রিয়াল এস্টেট।" | Update `premises_address=Howrah Industrial Estate, WB`. |
| **UTT-22** | `ta` | Ordinary + Product | "நான் மதுரையில் மரவள்ளிக்கிழங்கு சிப்ஸ் மற்றும் மிக்சர் தயாரிக்கிறேன்." | `location=Madurai, TN`; `products=[chips, mixture]`; `activity=mfg`. |
| **UTT-23** | `ta` | Turnover | "எங்கள் வருடாந்திர விற்பனை சுமார் மூன்று கோடி ரூபாய்." | `annual_turnover_inr=30000000` (₹3 Cr → State License band). |
| **UTT-24** | `ta/en` | Code-Mixed + Import | "Coimbatore-la factory irukku, seasoning Malaysia-la irundhu import panrom." | `city=Coimbatore`; `import=true` → Central License override. |
| **UTT-25** | `ta` | Production Qty | "தினமும் 70 கிலோ சிப்ஸ் போடுறோம், வருமானம் 40 லட்சம்." | `capacity=70 kg/day`; `turnover=4000000` → Basic Registration (Form A) candidate. |
| **UTT-26** | `ta` | Missing Info | "நான் வீட்டு மாடியில் சிப்ஸ் தயாரிக்கிறேன், லைசென்ஸ் கிடைக்குமா?" | Flag residential premises zoning/layout check; ask turnover & kg/day capacity. |
| **UTT-27** | `en` | Ordinary + Special Claim | "We are a Pvt Ltd in Noida making ashwagandha protein snacks that control blood sugar." | `entity=PVT_LTD`; `nutraceutical/health_claim=true` → `ESCALATE` (Scenario 5). |
| **UTT-28** | `en` | Conflicting Threshold | "One agent says Basic Registration stops at 12 lakh, my turnover is 25 lakh and capacity is 50 kg/day." | Cite `SRC-02` (₹1.5 Cr effective `2026-04-01`) vs superseded ₹12L rule. |
| **UTT-29** | `en` | Ambiguous Number | "Our turnover is 1.5 crore—maybe 1.55 crore after March." | Straddles ₹1.5 Cr boundary → Clarify exact figure & advise State License buffer if > ₹1.5 Cr. |
| **UTT-30** | `en/hi` | Code-Mixed Correction | "Actually hum Proprietorship nahi, registered Partnership firm hain, Indore mein." | Update `entity_type=PARTNERSHIP`; switch DOC-10 (Inapplicable) → DOC-11 Partnership Deed (Applicable). |
