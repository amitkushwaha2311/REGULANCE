/**
 * REGULENS Interactive Navigator (Steps A–G)
 * Connects GP editorial UI to /api/v1/* without duplicating backend rule logic.
 * Complete 6-language UI dictionary (en, hi, gu, mr, bn, ta) and honest structured-fact workflow.
 */
(function (global) {
  'use strict';

  const API = global.RegulensAPI;
  const esc = API.escapeHtml;

  const LANGUAGES = [
    { code: 'en', label: 'English (EN)' },
    { code: 'hi', label: 'हिन्दी (HI)' },
    { code: 'gu', label: 'ગુજરાતી (GU)' },
    { code: 'mr', label: 'मराठी (MR)' },
    { code: 'bn', label: 'বাংলা (BN)' },
    { code: 'ta', label: 'தமிழ் (TA)' },
  ];

  const UI_COPY = {
    en: {
      title: 'REGULENS Regulatory Navigator',
      subtitle: 'Understand the business. Determine the prescribed FSSAI path. Prove every requirement.',
      activeCtx: 'Active Business Context',
      noSession: 'No Active Session — Complete Step A',
      onboarding: 'Step A — Business Onboarding',
      lblBizName: 'Business Name',
      phBizName: 'e.g., Annapurna Crunch',
      lblBizState: 'Operating State(s) (2-letter code)',
      phBizState: 'e.g., MH or MH, GJ',
      lblBizEntity: 'Entity Type (Optional)',
      btnCreateBiz: 'Start / Create Session',
      workspace: 'Steps B–D — Voice/Text & Fact Entry',
      lblUtterance: 'Business Notes / Utterance (recorded in session log)',
      phUtterance: 'Describe your packaged-snacks unit; confirm exact values in the structured fact form below.',
      btnLogNote: 'Record Note & Guide Fact Entry',
      textLimitationNote: 'Note: The current backend persists audio interactions via /language/transcribe; text notes are logged in this browser session only. Please submit verifiable values via the structured fact form below.',
      lblAudio: 'Optional Audio Upload (WAV/WebM, ≤10 MB — honest text-only fallback if BHASHINI offline)',
      btnTranscribe: 'Transcribe Audio',
      lblFactKey: 'Add Structured Business Fact',
      lblFactVal: 'Value',
      phFactVal: 'e.g., 4000000 or 250 or false',
      btnAddFact: 'Add Unconfirmed Fact',
      factsHeading: 'Extracted & Confirmed Business Facts',
      noFacts: 'No facts recorded yet. Add a structured fact on the left, then confirm it.',
      btnRunEval: 'Run Deterministic Evaluation',
      btnConfirm: 'Confirm',
      btnCorrect: 'Correct',
      statusConfirmed: 'CONFIRMED',
      statusUnconfirmed: 'UNCONFIRMED (User Review Required)',
      evalTitle: 'Step E — Deterministic Eligibility Evaluation',
      noEval: 'Confirm facts above and click "Run Deterministic Evaluation".',
      docsTitle: 'Step F — 5-State Document Readiness',
      noDocs: 'Run evaluation first to load the 5-state checklist.',
      lblDocUpload: 'Upload Document (PDF/PNG/JPEG/DOCX, ≤5 MB)',
      btnUploadDoc: 'Upload Document',
      btnMarkReady: 'Mark Ready',
      escTitle: 'Step G — Mock Draft & Human Escalation',
      noEsc: 'Readiness & escalation status will appear after evaluation.',
      lblEscNotes: 'Request Human / Authority Escalation',
      phEscNotes: 'Optional escalation notes...',
      btnCreateEsc: 'Create Escalation Brief',
      disclaimer: 'NON-OFFICIAL DRAFT PREPARATION PACKAGE — NOT SUBMITTED TO FoSCoS OR APPROVED BY FSSAI.',
      errNeedBiz: 'Please complete Step A Business Onboarding first.',
      errNeedAudio: 'Select an audio file first.',
      errNeedDoc: 'Choose a PDF/PNG/JPEG/DOCX file first.',
      errNeedEval: 'Run deterministic evaluation before requesting escalation.',
    },
    hi: {
      title: 'REGULENS नियामक नेविगेटर',
      subtitle: 'व्यवसाय को समझें। निर्धारित FSSAI मार्ग तय करें। हर आवश्यकता को प्रमाणित करें।',
      activeCtx: 'सक्रिय व्यवसाय संदर्भ',
      noSession: 'कोई सक्रिय सत्र नहीं — चरण A पूरा करें',
      onboarding: 'चरण A — व्यवसाय ऑनबोर्डिंग',
      lblBizName: 'व्यवसाय का नाम',
      phBizName: 'उदा., अन्नपूर्णा क्रंच',
      lblBizState: 'संचालन राज्य (2-अक्षर कोड)',
      phBizState: 'उदा., MH या MH, GJ',
      lblBizEntity: 'व्यवसाय प्रकार (वैकल्पिक)',
      btnCreateBiz: 'सत्र शुरू करें',
      workspace: 'चरण B–D — आवाज़/टेक्स्ट और तथ्य प्रविष्टि',
      lblUtterance: 'व्यवसाय विवरण (सत्र लॉग में दर्ज)',
      phUtterance: 'अपने पैकेज्ड स्नैक्स व्यवसाय का विवरण लिखें; सटीक मान नीचे संरचित तथ्य फ़ॉर्म में दर्ज करें।',
      btnLogNote: 'नोट दर्ज करें',
      textLimitationNote: 'नोट: वर्तमान बैकएंड केवल /language/transcribe के माध्यम से ऑडियो सहेजता है; टेक्स्ट नोट केवल इस ब्राउज़र सत्र में रहते हैं। कृपया नीचे दिए गए फ़ॉर्म से सटीक तथ्य जोड़ें।',
      lblAudio: 'वैकल्पिक ऑडियो अपलोड (WAV/WebM, ≤10 MB — BHASHINI ऑफ़लाइन होने पर टेक्स्ट फ़ॉलबैक)',
      btnTranscribe: 'ऑडियो ट्रांसक्राइब करें',
      lblFactKey: 'संरचित व्यवसाय तथ्य जोड़ें',
      lblFactVal: 'मान (Value)',
      phFactVal: 'उदा., 4000000 या 250 या false',
      btnAddFact: 'अपुष्ट तथ्य जोड़ें',
      factsHeading: 'एकत्रित एवं पुष्ट व्यवसाय तथ्य',
      noFacts: 'अभी कोई तथ्य नहीं है। बाईं ओर से तथ्य जोड़ें और पुष्टि करें।',
      btnRunEval: 'नियम-आधारित मूल्यांकन चलाएँ',
      btnConfirm: 'पुष्टि करें',
      btnCorrect: 'सुधारें',
      statusConfirmed: 'पुष्ट (CONFIRMED)',
      statusUnconfirmed: 'अपुष्ट (उपयोगकर्ता पुष्टि आवश्यक)',
      evalTitle: 'चरण E — नियम-आधारित पात्रता मूल्यांकन',
      noEval: 'ऊपर तथ्यों की पुष्टि करें और मूल्यांकन चलाएँ।',
      docsTitle: 'चरण F — 5-अवस्था दस्तावेज़ तैयारी',
      noDocs: '5-अवस्था सूची देखने के लिए पहले मूल्यांकन चलाएँ।',
      lblDocUpload: 'दस्तावेज़ अपलोड करें (PDF/PNG/JPEG/DOCX, ≤5 MB)',
      btnUploadDoc: 'दस्तावेज़ अपलोड करें',
      btnMarkReady: 'तैयार चिह्नित करें',
      escTitle: 'चरण G — मॉक ड्राफ्ट और मानव एस्केलेशन',
      noEsc: 'मूल्यांकन के बाद तैयारी और एस्केलेशन स्थिति दिखेगी।',
      lblEscNotes: 'मानव / प्राधिकरण एस्केलेशन का अनुरोध करें',
      phEscNotes: 'वैकल्पिक एस्केलेशन नोट्स...',
      btnCreateEsc: 'एस्केलेशन ब्रीफ बनाएँ',
      disclaimer: 'गैर-आधिकारिक ड्राफ्ट तैयारी पैकेज — FoSCoS पर सबमिट नहीं किया गया और FSSAI द्वारा अनुमोदित नहीं है।',
      errNeedBiz: 'कृपया पहले चरण A व्यवसाय ऑनबोर्डिंग पूरा करें।',
      errNeedAudio: 'कृपया पहले एक ऑडियो फ़ाइल चुनें।',
      errNeedDoc: 'कृपया पहले PDF/PNG/JPEG/DOCX फ़ाइल चुनें।',
      errNeedEval: 'एस्केलेशन से पहले नियम-आधारित मूल्यांकन चलाएँ।',
    },
    gu: {
      title: 'REGULENS નિયમનકારી નેવિગેટર',
      subtitle: 'વ્યવસાયને સમજો. નિર્ધારિત FSSAI માર્ગ નક્કી કરો. દરેક જરૂરિયાત સાબિત કરો.',
      activeCtx: 'સક્રિય વ્યવસાય સંદર્ભ',
      noSession: 'કોઈ સક્રિય સત્ર નથી — પગલું A પૂર્ણ કરો',
      onboarding: 'પગલું A — વ્યવસાય ઓનબોર્ડિંગ',
      lblBizName: 'વ્યવસાયનું નામ',
      phBizName: 'દા.ત., અન્નપૂર્ણા ક્રંચ',
      lblBizState: 'કાર્યરત રાજ્ય (2-અક્ષર કોડ)',
      phBizState: 'દા.ત., GJ અથવા MH, GJ',
      lblBizEntity: 'વ્યવસાય પ્રકાર (વૈકલ્પિક)',
      btnCreateBiz: 'સત્ર શરૂ કરો',
      workspace: 'પગલું B–D — અવાજ/ટેક્સ્ટ અને હકીકત નોંધણી',
      lblUtterance: 'વ્યવસાય નોંધ (સત્ર લોગમાં સચવાય છે)',
      phUtterance: 'તમારા પેકેજ્ડ સ્નેક્સ યુનિટની વિગતો લખો; ચોક્કસ મૂલ્યો નીચેના ફોર્મમાં ઉમેરો.',
      btnLogNote: 'નોંધ ઉમેરો',
      textLimitationNote: 'નોંધ: વર્તમાન બેકએન્ડ માત્ર /language/transcribe દ્વારા ઓડિયો સાચવે છે; ટેક્સ્ટ નોંધ માત્ર આ બ્રાઉઝર સત્રમાં રહે છે. કૃપા કરીને નીચેના ફોર્મથી હકીકત ઉમેરો.',
      lblAudio: 'વૈકલ્પિક ઓડિયો અપલોડ (WAV/WebM, ≤10 MB)',
      btnTranscribe: 'ઓડિયો ટ્રાન્સક્રાઇબ કરો',
      lblFactKey: 'વ્યવસાય હકીકત ઉમેરો',
      lblFactVal: 'મૂલ્ય',
      phFactVal: 'દા.ત., 4000000 અથવા 250 અથવા false',
      btnAddFact: 'હકીકત ઉમેરો',
      factsHeading: 'નોંધાયેલ અને પુષ્ટ હકીકતો',
      noFacts: 'હજી કોઈ હકીકત નથી. ડાબી બાજુથી હકીકત ઉમેરો અને પુષ્ટિ કરો.',
      btnRunEval: 'નિયમ-આધારિત મૂલ્યાંકન ચલાવો',
      btnConfirm: 'પુષ્ટિ કરો',
      btnCorrect: 'સુધારો',
      statusConfirmed: 'પુષ્ટ (CONFIRMED)',
      statusUnconfirmed: 'અપુષ્ટ (પુષ્ટિ જરૂરી)',
      evalTitle: 'પગલું E — નિયમ-આધારિત પાત્રતા મૂલ્યાંકન',
      noEval: 'ઉપર હકીકતોની પુષ્ટિ કરો અને મૂલ્યાંકન ચલાવો.',
      docsTitle: 'પગલું F — 5-સ્થિતિ દસ્તાવેજ તૈયારી',
      noDocs: 'યાદી જોવા માટે પ્રથમ મૂલ્યાંકન ચલાવો.',
      lblDocUpload: 'દસ્તાવેજ અપલોડ કરો (PDF/PNG/JPEG/DOCX, ≤5 MB)',
      btnUploadDoc: 'દસ્તાવેજ અપલોડ કરો',
      btnMarkReady: 'તૈયાર ચિહ્નિત કરો',
      escTitle: 'પગલું G — મોક ડ્રાફ્ટ અને માનવ એસ્કેલેશન',
      noEsc: 'મૂલ્યાંકન પછી તૈયારી અને એસ્કેલેશન સ્થિતિ દેખાશે.',
      lblEscNotes: 'માનવ / અધિકારી એસ્કેલેશન વિનંતી',
      phEscNotes: 'વૈકલ્પિક એસ્કેલેશન નોંધ...',
      btnCreateEsc: 'એસ્કેલેશન બ્રીફ બનાવો',
      disclaimer: 'બિન-સત્તાવાર ડ્રાફ્ટ પેકેજ — FoSCoS પર સબમિટ કરેલ નથી અને FSSAI દ્વારા મંજૂર નથી.',
      errNeedBiz: 'કૃપા કરીને પહેલા પગલું A પૂર્ણ કરો.',
      errNeedAudio: 'પહેલા ઓડિયો ફાઇલ પસંદ કરો.',
      errNeedDoc: 'પહેલા PDF/PNG/JPEG/DOCX ફાઇલ પસંદ કરો.',
      errNeedEval: 'એસ્કેલેશન પહેલાં મૂલ્યાંકન ચલાવો.',
    },
    mr: {
      title: 'REGULENS नियामक नेव्हिगेटर',
      subtitle: 'व्यवसाय समजून घ्या. निर्धारित FSSAI मार्ग ठरवा. प्रत्येक आवश्यकता सिद्ध करा.',
      activeCtx: 'सक्रिय व्यवसाय संदर्भ',
      noSession: 'सक्रिय सत्र नाही — पायरी A पूर्ण करा',
      onboarding: 'पायरी A — व्यवसाय ऑनबोर्डिंग',
      lblBizName: 'व्यवसायाचे नाव',
      phBizName: 'उदा., अन्नपूर्णा क्रंच',
      lblBizState: 'कार्यरत राज्य (2-अक्षरी कोड)',
      phBizState: 'उदा., MH किंवा MH, GJ',
      lblBizEntity: 'व्यवसाय प्रकार (पर्यायी)',
      btnCreateBiz: 'सत्र सुरू करा',
      workspace: 'पायरी B–D — आवाज/मजकूर आणि तथ्य नोंदणी',
      lblUtterance: 'व्यवसाय नोंद (सत्र लॉगमध्ये जतन)',
      phUtterance: 'तुमच्या व्यवसायाची माहिती लिहा; अचूक मूल्ये खालील संरचित फॉर्ममध्ये भरा.',
      btnLogNote: 'नोंद जतन करा',
      textLimitationNote: 'नोंद: सध्याचा बॅकएंड फक्त /language/transcribe द्वारे ऑडिओ जतन करतो; मजकूर नोंदी फक्त या ब्राउझर सत्रात राहतात. कृपया खालील फॉर्मद्वारे अचूक तथ्ये जोडा.',
      lblAudio: 'पर्यायी ऑडिओ अपलोड (WAV/WebM, ≤10 MB)',
      btnTranscribe: 'ऑडिओ ट्रान्सक्राइब करा',
      lblFactKey: 'संरचित व्यवसाय तथ्य जोडा',
      lblFactVal: 'मूल्य',
      phFactVal: 'उदा., 4000000 किंवा 250 किंवा false',
      btnAddFact: 'तथ्य जोडा',
      factsHeading: 'नोंदवलेली व पुष्ट तथ्ये',
      noFacts: 'अद्याप कोणतेही तथ्य नाही. डावीकडून तथ्य जोडा आणि पुष्ट करा.',
      btnRunEval: 'नियम-आधारित मूल्यांकन चालवा',
      btnConfirm: 'पुष्ट करा',
      btnCorrect: 'दुरुस्त करा',
      statusConfirmed: 'पुष्ट (CONFIRMED)',
      statusUnconfirmed: 'अपुष्ट (पुष्टी आवश्यक)',
      evalTitle: 'पायरी E — नियम-आधारित पात्रता मूल्यांकन',
      noEval: 'वरील तथ्यांची पुष्टी करा आणि मूल्यांकन चालवा.',
      docsTitle: 'पायरी F — 5-स्थिती दस्तऐवज तयारी',
      noDocs: 'यादी पाहण्यासाठी प्रथम मूल्यांकन चालवा.',
      lblDocUpload: 'दस्तऐवज अपलोड करा (PDF/PNG/JPEG/DOCX, ≤5 MB)',
      btnUploadDoc: 'दस्तऐवज अपलोड करा',
      btnMarkReady: 'तयार चिन्हांकित करा',
      escTitle: 'पायरी G — मॉक मसुदा आणि मानवी एस्केलेशन',
      noEsc: 'मूल्यांकनानंतर तयारी व एस्केलेशन स्थिती दिसेल.',
      lblEscNotes: 'मानवी / प्राधिकरण एस्केलेशन विनंती',
      phEscNotes: 'पर्यायी एस्केलेशन टीप...',
      btnCreateEsc: 'एस्केलेशन ब्रीफ तयार करा',
      disclaimer: 'अधिकृत नसलेला मसुदा — FoSCoS वर सादर केलेला नाही आणि FSSAI ने मंजूर केलेला नाही.',
      errNeedBiz: 'कृपया प्रथम पायरी A पूर्ण करा.',
      errNeedAudio: 'प्रथम ऑडिओ फाइल निवडा.',
      errNeedDoc: 'प्रथम PDF/PNG/JPEG/DOCX फाइल निवडा.',
      errNeedEval: 'एस्केलेशनपूर्वी मूल्यांकन चालवा.',
    },
    bn: {
      title: 'REGULENS রেগুলেটরি নেভিগেটর',
      subtitle: 'ব্যবসা বুঝুন। নির্ধারিত FSSAI পথ নির্ধারণ করুন। প্রতিটি প্রয়োজন প্রমাণ করুন।',
      activeCtx: 'সক্রিয় ব্যবসার প্রেক্ষাপট',
      noSession: 'কোনো সক্রিয় সেশন নেই — ধাপ A সম্পূর্ণ করুন',
      onboarding: 'ধাপ A — ব্যবসা অনবোর্ডিং',
      lblBizName: 'ব্যবসার নাম',
      phBizName: 'যেমন, অন্নপূর্ণা ক্রাঞ্চ',
      lblBizState: 'পরিচালনার রাজ্য (২-অক্ষরের কোড)',
      phBizState: 'যেমন, WB বা MH, GJ',
      lblBizEntity: 'ব্যবসার ধরন (ঐচ্ছিক)',
      btnCreateBiz: 'সেশন শুরু করুন',
      workspace: 'ধাপ B–D — ভয়েস/টেক্সট ও তথ্য এন্ট্রি',
      lblUtterance: 'ব্যবসার নোট (সেশন লগে সংরক্ষিত)',
      phUtterance: 'আপনার স্ন্যাকস ব্যবসার বিবরণ লিখুন; সঠিক মান নিচের ফর্মে যোগ করুন।',
      btnLogNote: 'নোট সংরক্ষণ করুন',
      textLimitationNote: 'দ্রষ্টব্য: বর্তমান ব্যাকএন্ড শুধু /language/transcribe এর মাধ্যমে অডিও সংরক্ষণ করে; টেক্সট নোট শুধু এই ব্রাউজার সেশনে থাকে। অনুগ্রহ করে নিচের ফর্ম থেকে তথ্য যোগ করুন।',
      lblAudio: 'ঐচ্ছিক অডিও আপলোড (WAV/WebM, ≤10 MB)',
      btnTranscribe: 'অডিও ট্রান্সক্রাইব করুন',
      lblFactKey: 'ব্যবসার তথ্য যোগ করুন',
      lblFactVal: 'মান',
      phFactVal: 'যেমন, 4000000 বা 250 বা false',
      btnAddFact: 'অনিশ্চিত তথ্য যোগ করুন',
      factsHeading: 'সংগৃহীত ও নিশ্চিত ব্যবসার তথ্য',
      noFacts: 'এখনো কোনো তথ্য নেই। বাম দিক থেকে তথ্য যোগ করে নিশ্চিত করুন।',
      btnRunEval: 'নিয়ম-ভিত্তিক মূল্যায়ন চালান',
      btnConfirm: 'নিশ্চিত করুন',
      btnCorrect: 'সংশোধন করুন',
      statusConfirmed: 'নিশ্চিত (CONFIRMED)',
      statusUnconfirmed: 'অনিশ্চিত (ব্যবহারকারীর নিশ্চিতকরণ প্রয়োজন)',
      evalTitle: 'ধাপ E — নিয়ম-ভিত্তিক যোগ্যতা মূল্যায়ন',
      noEval: 'উপরের তথ্য নিশ্চিত করে মূল্যায়ন চালান।',
      docsTitle: 'ধাপ F — ৫-অবস্থার নথি প্রস্তুতি',
      noDocs: 'তালিকা দেখতে প্রথমে মূল্যায়ন চালান।',
      lblDocUpload: 'নথি আপলোড করুন (PDF/PNG/JPEG/DOCX, ≤5 MB)',
      btnUploadDoc: 'নথি আপলোড করুন',
      btnMarkReady: 'প্রস্তুত চিহ্নিত করুন',
      escTitle: 'ধাপ G — মক খসড়া ও মানব এসকেলেশন',
      noEsc: 'মূল্যায়নের পর প্রস্তুতি ও এসকেলেশন অবস্থা দেখা যাবে।',
      lblEscNotes: 'মানব / কর্তৃপক্ষের এসকেলেশন অনুরোধ',
      phEscNotes: 'ঐচ্ছিক এসকেলেশন নোট...',
      btnCreateEsc: 'এসকেলেশন ব্রিফ তৈরি করুন',
      disclaimer: 'অ-প্রাতিষ্ঠানিক খসড়া প্যাকেজ — FoSCoS-এ জমা দেওয়া হয়নি এবং FSSAI দ্বারা অনুমোদিত নয়।',
      errNeedBiz: 'অনুগ্রহ করে প্রথমে ধাপ A সম্পূর্ণ করুন।',
      errNeedAudio: 'প্রথমে একটি অডিও ফাইল নির্বাচন করুন।',
      errNeedDoc: 'প্রথমে একটি PDF/PNG/JPEG/DOCX ফাইল নির্বাচন করুন।',
      errNeedEval: 'এসকেলেশনের আগে মূল্যায়ন চালান।',
    },
    ta: {
      title: 'REGULENS ஒழுங்குமுறை வழிகாட்டி',
      subtitle: 'வணிகத்தை புரிந்துகொள்ளுங்கள். உரிய FSSAI வழியை தீர்மானியுங்கள். ஒவ்வொரு தேவையையும் நிரூபியுங்கள்.',
      activeCtx: 'செயலில் உள்ள வணிக விவரம்',
      noSession: 'செயலில் அமர்வு இல்லை — படி A ஐ முடிக்கவும்',
      onboarding: 'படி A — வணிக பதிவு',
      lblBizName: 'வணிகத்தின் பெயர்',
      phBizName: 'எ.கா., அன்னபூர்ணா கிரஞ்ச்',
      lblBizState: 'செயல்படும் மாநிலம் (2-எழுத்து குறியீடு)',
      phBizState: 'எ.கா., TN அல்லது MH, GJ',
      lblBizEntity: 'நிறுவன வகை (விருப்பம்)',
      btnCreateBiz: 'அமர்வைத் தொடங்கு',
      workspace: 'படி B–D — குரல்/உரை மற்றும் தகவல் பதிவு',
      lblUtterance: 'வணிக குறிப்பு (அமர்வு பதிவில் சேமிக்கப்படும்)',
      phUtterance: 'உங்கள் வணிக விவரங்களை எழுதுங்கள்; துல்லியமான மதிப்புகளை கீழே உள்ள படிவத்தில் சேர்க்கவும்.',
      btnLogNote: 'குறிப்பைப் பதிவு செய்',
      textLimitationNote: 'குறிப்பு: தற்போதைய பின்தளம் /language/transcribe வழியாக ஆடியோவை மட்டுமே சேமிக்கிறது; உரை குறிப்புகள் இந்த உலாவி அமர்வில் மட்டுமே இருக்கும். கீழே உள்ள படிவத்தில் தகவலைச் சேர்க்கவும்.',
      lblAudio: 'விருப்ப ஆடியோ பதிவேற்றம் (WAV/WebM, ≤10 MB)',
      btnTranscribe: 'ஆடியோவை உரையாக்கு',
      lblFactKey: 'வணிகத் தகவலைச் சேர்',
      lblFactVal: 'மதிப்பு',
      phFactVal: 'எ.கா., 4000000 அல்லது 250 அல்லது false',
      btnAddFact: 'உறுதிப்படுத்தாத தகவலைச் சேர்',
      factsHeading: 'சேகரிக்கப்பட்ட மற்றும் உறுதிப்படுத்தப்பட்ட தகவல்கள்',
      noFacts: 'இன்னும் தகவல்கள் இல்லை. இடதுபுறத்தில் தகவலைச் சேர்த்து உறுதிப்படுத்தவும்.',
      btnRunEval: 'விதி அடிப்படையிலான மதிப்பீட்டை இயக்கு',
      btnConfirm: 'உறுதிப்படுத்து',
      btnCorrect: 'திருத்து',
      statusConfirmed: 'உறுதிப்படுத்தப்பட்டது (CONFIRMED)',
      statusUnconfirmed: 'உறுதிப்படுத்தப்படாதது (பயனர் உறுதி தேவை)',
      evalTitle: 'படி E — விதி அடிப்படையிலான தகுதி மதிப்பீடு',
      noEval: 'மேலே தகவல்களை உறுதிப்படுத்தி மதிப்பீட்டை இயக்கவும்.',
      docsTitle: 'படி F — 5-நிலை ஆவணத் தயார்நிலை',
      noDocs: 'பட்டியலைப் பார்க்க முதலில் மதிப்பீட்டை இயக்கவும்.',
      lblDocUpload: 'ஆவணத்தைப் பதிவேற்று (PDF/PNG/JPEG/DOCX, ≤5 MB)',
      btnUploadDoc: 'ஆவணத்தைப் பதிவேற்று',
      btnMarkReady: 'தயாராகக் குறி',
      escTitle: 'படி G — மாதிரி வரைவு மற்றும் மனித பரிந்துரை',
      noEsc: 'மதிப்பீட்டிற்குப் பிறகு தயார்நிலை மற்றும் பரிந்துரை நிலை தெரியும்.',
      lblEscNotes: 'மனித / அதிகாரப்பூர்வ பரிந்துரை கோரிக்கை',
      phEscNotes: 'விருப்பப் பரிந்துரை குறிப்புகள்...',
      btnCreateEsc: 'பரிந்துரை சுருக்கத்தை உருவாக்கு',
      disclaimer: 'அதிகாரப்பூர்வமற்ற வரைவு தொகுப்பு — FoSCoS-இல் சமர்ப்பிக்கப்படவில்லை மற்றும் FSSAI அனுமதி பெறவில்லை.',
      errNeedBiz: 'முதலில் படி A வணிகப் பதிவை முடிக்கவும்.',
      errNeedAudio: 'முதலில் ஆடியோ கோப்பைத் தேர்ந்தெடுக்கவும்.',
      errNeedDoc: 'முதலில் PDF/PNG/JPEG/DOCX கோப்பைத் தேர்ந்தெடுக்கவும்.',
      errNeedEval: 'பரிந்துரைக்கு முன் மதிப்பீட்டை இயக்கவும்.',
    },
  };

  const urlParams = new URLSearchParams(global.location ? global.location.search : '');
  const queryBizId = urlParams.get('business_id') || '';
  const queryLang = urlParams.get('lang') || '';
  if (queryBizId) {
    try { global.sessionStorage.setItem('regulens_business_id', queryBizId); } catch (_) {}
  }
  if (queryLang && UI_COPY[queryLang]) {
    try { global.localStorage.setItem('regulens_lang', queryLang); } catch (_) {}
  }

  const state = {
    businessId: queryBizId || global.sessionStorage.getItem('regulens_business_id') || '',
    preferredLang: (queryLang && UI_COPY[queryLang]) ? queryLang : (global.localStorage.getItem('regulens_lang') || 'en'),
    profile: null,
    confirmedFacts: [],
    unconfirmedFacts: [],
    evaluation: null,
    checklistData: null,
    escalation: null,
    history: [],
    error: null,
  };

  function t(key) {
    const dict = UI_COPY[state.preferredLang] || UI_COPY.en;
    return dict[key] || UI_COPY.en[key] || key;
  }

  function pushHistory(role, text) {
    state.history.push({
      ts: new Date().toLocaleTimeString(),
      role,
      lang: state.preferredLang,
      text,
    });
    renderHistory();
  }

  function setError(err) {
    if (!err) {
      state.error = null;
    } else if (err.errorCode) {
      state.error = `[${err.errorCode}] ${err.message}`;
    } else {
      state.error = String(err.message || err);
    }
    const box = document.getElementById('regErrorBanner') || document.getElementById('regErrorBox');
    if (box) {
      box.style.display = state.error ? 'block' : 'none';
      box.textContent = state.error || '';
    }
  }

  function renderLanguageBar() {
    const bar = document.getElementById('regLangBar');
    if (!bar) return;
    bar.innerHTML = LANGUAGES.map(
      (l) =>
        `<button type="button" class="reg-lang-btn ${state.preferredLang === l.code ? 'is-active' : ''}" data-lang="${esc(l.code)}">${esc(l.label)}</button>`
    ).join('');
    bar.querySelectorAll('[data-lang]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.preferredLang = btn.getAttribute('data-lang');
        global.localStorage.setItem('regulens_lang', state.preferredLang);
        renderAll();
      });
    });
  }

  function renderCopy() {
    const setText = (id, key) => {
      const el = document.getElementById(id);
      if (el) el.textContent = t(key);
    };
    const setAttr = (id, attr, key) => {
      const el = document.getElementById(id);
      if (el) el.setAttribute(attr, t(key));
    };
    setText('regNavTitle', 'title');
    setText('regNavSubtitle', 'subtitle');
    setText('regHeroTitle', 'title');
    setText('regHeroSub', 'subtitle');
    setText('regLblActiveCtx', 'activeCtx');
    setText('regHeadingOnboard', 'onboarding');
    setText('regLblBizName', 'lblBizName');
    setAttr('regBizName', 'placeholder', 'phBizName');
    setText('regLblBizState', 'lblBizState');
    setAttr('regBizState', 'placeholder', 'phBizState');
    setText('regLblBizEntity', 'lblBizEntity');
    setText('regBtnCreateBiz', 'btnCreateBiz');
    setText('regHeadingWorkspace', 'workspace');
    setText('regLblUtterance', 'lblUtterance');
    setAttr('regUtteranceInput', 'placeholder', 'phUtterance');
    setText('regTextSubmitBtn', 'btnLogNote');
    setText('regTextLimitationNote', 'textLimitationNote');
    setText('regLblAudio', 'lblAudio');
    setText('regAudioSubmitBtn', 'btnTranscribe');
    setText('regLblFactKey', 'lblFactKey');
    setText('regLblFactVal', 'lblFactVal');
    setAttr('regFactVal', 'placeholder', 'phFactVal');
    setText('regBtnAddFact', 'btnAddFact');
    setText('regHeadingFacts', 'factsHeading');
    setText('regRunEvalBtn', 'btnRunEval');
    setText('regRunEvalBtn2', 'btnRunEval');
    setText('regHeadingEval', 'evalTitle');
    setText('regHeadingDocs', 'docsTitle');
    setText('regLblDocUpload', 'lblDocUpload');
    setText('regDocUploadBtn', 'btnUploadDoc');
    setText('regHeadingEsc', 'escTitle');
    setText('regLblEscNotes', 'lblEscNotes');
    setAttr('regEscNotes', 'placeholder', 'phEscNotes');
    setText('regCreateEscBtn', 'btnCreateEsc');
  }

  const SCREEN_TITLES = {
    overview: 'Overview',
    profile: 'Business Profile',
    intake: 'Voice & Text Intake',
    facts: 'Fact Confirmation',
    assessment: 'Regulatory Assessment',
    documents: 'Documents & Checklist',
    evidence: 'Evidence & Sources',
    escalations: 'Escalations',
  };

  function setScreen(screenId) {
    const target = SCREEN_TITLES[screenId] ? screenId : 'overview';
    document.querySelectorAll('[data-reg-pane]').forEach((pane) => {
      pane.style.display = pane.getAttribute('data-reg-pane') === target ? 'block' : 'none';
    });
    document.querySelectorAll('[data-reg-screen]').forEach((tab) => {
      tab.classList.toggle('is-active', tab.getAttribute('data-reg-screen') === target);
    });
    const bc = document.getElementById('regBreadcrumbScreen');
    if (bc) bc.textContent = SCREEN_TITLES[target];
    if (global.history && global.history.replaceState) {
      const url = new URL(global.location.href);
      url.hash = target;
      global.history.replaceState(null, '', url.toString());
    }
    if (target === 'evidence') loadEvidenceCorpus();
  }

  async function loadEvidenceCorpus() {
    const box = document.getElementById('regSourcesBox');
    if (!box) return;
    box.innerHTML = '<div class="reg-empty-state">Loading authoritative FSSAI regulatory sources and rules...</div>';
    try {
      const [sourcesRes, rulesRes] = await Promise.all([
        API.listSources(),
        API.listRules(),
      ]);
      const sources = (sourcesRes && (sourcesRes.sources || sourcesRes)) || [];
      const rules = (rulesRes && (rulesRes.rules || rulesRes)) || [];
      const sHtml = Array.isArray(sources) && sources.length
        ? sources.map((s) => (
            `<div class="reg-fact-row"><div><strong>${esc(s.source_id || s.id || 'SRC')}</strong> — ${esc(s.title || s.name || '')}<br/>` +
            `<span class="reg-tab-num">${esc(s.authority || 'FSSAI')} • Effective: ${esc(s.effective_date || 'N/A')} • Status: ${esc(s.status || 'ACTIVE')}</span></div>` +
            `<span class="reg-pill is-ok">VERIFIED</span></div>`
          )).join('')
        : '<div class="reg-empty-state">No sources returned by /api/v1/sources.</div>';
      const rHtml = Array.isArray(rules) && rules.length
        ? rules.slice(0, 12).map((r) => (
            `<div class="reg-fact-row"><div><strong>${esc(r.rule_id || r.id || 'RULE')}</strong> (${esc(r.precedence || r.tier || '')})<br/>` +
            `<span>${esc(r.description || r.summary || r.pathway || '')}</span></div>` +
            `<span class="reg-pill is-blue">${esc(r.version || r.rule_version || 'ACTIVE')}</span></div>`
          )).join('')
        : '';
      box.innerHTML = `<div><h3 class="reg-panel-title" style="margin-bottom:0.75rem;">Authoritative Sources (${Array.isArray(sources) ? sources.length : 0})</h3>${sHtml}</div>` +
        (rHtml ? `<div style="margin-top:1.5rem;"><h3 class="reg-panel-title" style="margin-bottom:0.75rem;">Deterministic Rules (${Array.isArray(rules) ? rules.length : 0})</h3>${rHtml}</div>` : '');
    } catch (err) {
      box.innerHTML = `<div class="reg-error-banner">Unable to load regulatory corpus from API: ${esc(err && err.message ? err.message : String(err))}</div>`;
    }
  }

  function renderBusinessStatus() {
    const ctxEl = document.getElementById('regActiveContext');
    const profEl = document.getElementById('regProfileSummary');
    const ovSess = document.getElementById('regOvSession');
    const ovFacts = document.getElementById('regOvFacts');
    const ovPath = document.getElementById('regOvPathway');
    const ovNext = document.getElementById('regOvNextAction');

    if (!state.businessId || !state.profile) {
      if (ctxEl) ctxEl.textContent = t('noSession');
      if (profEl) profEl.innerHTML = `<div class="reg-empty-state">${esc(t('noSession'))}</div>`;
      if (ovSess) ovSess.textContent = 'No Active Business';
      if (ovFacts) ovFacts.textContent = `${state.confirmedFacts.length} Confirmed / ${state.unconfirmedFacts.length} Pending`;
      if (ovPath) ovPath.textContent = 'Not Evaluated';
      return;
    }

    const p = state.profile;
    const statesStr = Array.isArray(p.operating_states) ? p.operating_states.join(', ') : '';
    if (ctxEl) {
      ctxEl.className = 'reg-pill is-blue';
      ctxEl.textContent = `${p.business_name} • ${statesStr} • ${String(state.preferredLang).toUpperCase()}`;
    }
    if (profEl) {
      profEl.innerHTML = `
        <div class="reg-fact-row">
          <div>
            <strong>${esc(p.business_name)}</strong> (${esc(p.entity_type || 'Entity Unspecified')})<br/>
            <span class="reg-tab-num">ID: ${esc(p.business_id)} • States: ${esc(statesStr)} • Activity: ${esc(p.primary_activity || 'packaged_snacks_manufacturing')}</span>
          </div>
          <span class="reg-pill is-ok">ACTIVE SESSION</span>
        </div>`;
    }
    if (ovSess) ovSess.textContent = p.business_name;
    if (ovFacts) ovFacts.textContent = `${state.confirmedFacts.length} Confirmed / ${state.unconfirmedFacts.length} Pending`;
    if (ovPath) ovPath.textContent = state.evaluation ? `${state.evaluation.pathway} (${state.evaluation.status})` : 'Pending Evaluation';
    if (ovNext) {
      ovNext.textContent = state.evaluation
        ? `Evaluation ${state.evaluation.evaluation_id} complete (${state.evaluation.pathway} — ${state.evaluation.status}). Review Documents & Checklist or Escalations next.`
        : state.unconfirmedFacts.length
          ? `You have ${state.unconfirmedFacts.length} unconfirmed fact(s). Open Fact Confirmation to confirm values before running evaluation.`
          : 'Add and confirm business facts in Fact Confirmation, then run Deterministic Evaluation.';
    }
    const summaryEl = document.getElementById('regBusinessSummary');
    if (summaryEl) {
      summaryEl.innerHTML = `<span class="reg-pill is-blue">${esc(p.business_name)}</span>`;
    }
  }

  function renderHistory() {
    const el = document.getElementById('regHistoryBox');
    if (!el) return;
    if (!state.history.length) {
      el.innerHTML = `<p class="text-mono even-smaller">${esc(t('lblUtterance'))}</p>`;
      return;
    }
    el.innerHTML = state.history
      .map(
        (h) =>
          `<div class="reg-history-item"><div class="text-mono even-smaller">[${esc(h.ts)}] ${esc(h.role)} (${esc(h.lang)})</div><div>${esc(h.text)}</div></div>`
      )
      .join('');
    el.scrollTop = el.scrollHeight;
  }

  function renderFacts() {
    const el = document.getElementById('regFactsList');
    if (!el) return;
    const all = [
      ...state.unconfirmedFacts.map((f) => Object.assign({}, f, { confirmed: false })),
      ...state.confirmedFacts.map((f) => Object.assign({}, f, { confirmed: true })),
    ];
    if (!all.length) {
      el.innerHTML = `<p class="text-mono even-smaller">${esc(t('noFacts'))}</p>`;
      return;
    }
    el.innerHTML = all
      .map(
        (f) => `
      <div class="reg-fact-row" data-fact-id="${esc(f.fact_id)}">
        <div>
          <div class="text-mono is-smaller">${esc(f.fact_key)}</div>
          <div><strong>${esc(JSON.stringify(f.value))}</strong> ${f.unit ? esc(f.unit) : ''}</div>
          <div class="text-mono even-smaller">${esc(f.confirmed ? t('statusConfirmed') : t('statusUnconfirmed'))}</div>
        </div>
        <div class="reg-actions">
          ${!f.confirmed ? `<button type="button" class="reg-btn is-primary" data-confirm-fact="${esc(f.fact_id)}">${esc(t('btnConfirm'))}</button>` : `<span class="reg-pill is-ok">${esc(t('statusConfirmed'))}</span>`}
          <button type="button" class="reg-btn" data-correct-fact="${esc(f.fact_id)}">${esc(t('btnCorrect'))}</button>
        </div>
      </div>`
      )
      .join('');

    el.querySelectorAll('[data-confirm-fact]').forEach((btn) => {
      btn.addEventListener('click', async () => {
        setError(null);
        try {
          await API.confirmFact(btn.getAttribute('data-confirm-fact'));
          await refreshBusiness();
        } catch (e) {
          setError(e);
        }
      });
    });

    el.querySelectorAll('[data-correct-fact]').forEach((btn) => {
      btn.addEventListener('click', async () => {
        const fid = btn.getAttribute('data-correct-fact');
        const nextRaw = global.prompt('Enter corrected value (e.g., 250, true, false, PARTNERSHIP):');
        if (nextRaw === null || nextRaw.trim() === '') return;
        let parsed = nextRaw.trim();
        if (parsed === 'true') parsed = true;
        else if (parsed === 'false') parsed = false;
        else if (!Number.isNaN(Number(parsed))) parsed = Number(parsed);
        setError(null);
        try {
          await API.correctFact(fid, parsed);
          pushHistory('USER_CORRECTION', `Corrected fact ${fid} -> ${String(parsed)}`);
          await refreshBusiness();
        } catch (e) {
          setError(e);
        }
      });
    });
  }

  function renderEvaluation() {
    const el = document.getElementById('regEvalBox');
    if (!el) return;
    const ev = state.evaluation;
    if (!ev) {
      el.innerHTML = `<p class="text-mono even-smaller">${esc(t('noEval'))}</p>`;
      return;
    }
    const evidenceHtml = (ev.evidence || [])
      .map(
        (item) => `
      <div class="reg-fact-row">
        <div>
          <div class="text-mono is-smaller">${esc(item.source_id)} (v${esc(item.source_version_id)}) — Effective ${esc(item.effective_date)}</div>
          <div>${esc(item.provision_ref)}</div>
          ${item.is_conflict_flag ? '<span class="reg-pill is-warn">UQ-01 CONFLICT FLAG</span>' : ''}
        </div>
      </div>`
      )
      .join('');

    const clarHtml = (ev.clarifications || [])
      .map((c) => {
        const q = (c.question_by_lang && (c.question_by_lang[state.preferredLang] || c.question_by_lang.en)) || c.missing_fact_key;
        return `<div class="reg-pill is-warn" style="margin-bottom:0.5rem;">Clarification (${esc(c.missing_fact_key)}): ${esc(q)}</div>`;
      })
      .join('');

    el.innerHTML = `
      <div class="reg-actions" style="margin-bottom:1rem;">
        <span class="reg-pill is-blue">Pathway: ${esc(ev.pathway_tier)}</span>
        <span class="reg-pill ${ev.status === 'APPLICABLE' ? 'is-ok' : 'is-warn'}">Status: ${esc(ev.status)}</span>
        <span class="reg-pill">Rule Ver: ${esc(ev.rule_version_id)}</span>
        <span class="reg-pill">Eval ID: ${esc(ev.evaluation_id)}</span>
      </div>
      ${clarHtml}
      ${ev.escalation ? `<div class="reg-error-banner"><strong>Escalation (${esc(ev.escalation.trigger_type)}):</strong> ${esc(ev.escalation.summary)}</div>` : ''}
      <div><strong class="text-mono is-smaller">Supporting Regulatory Evidence</strong>${evidenceHtml || `<p class="text-mono even-smaller">${esc(t('noEval'))}</p>`}</div>
    `;
  }

  function renderChecklistAndMock() {
    const docsEl = document.getElementById('regChecklistBox');
    const escEl = document.getElementById('regMockEscalationBox');
    if (!docsEl || !escEl) return;
    const data = state.checklistData;
    if (!data) {
      docsEl.innerHTML = `<p class="text-mono even-smaller">${esc(t('noDocs'))}</p>`;
      escEl.innerHTML = `<p class="text-mono even-smaller">${esc(t('noEsc'))}</p>`;
      return;
    }

    docsEl.innerHTML = (data.checklist || [])
      .map(
        (d) => `
      <div class="reg-doc-row">
        <div>
          <div class="text-mono is-smaller">${esc(d.doc_id)} — ${esc(d.provision_ref)}</div>
          <div><strong>${esc(d.name)}</strong></div>
          <div class="text-mono even-smaller">Required: ${esc(d.requirement_applicability)} | Upload: ${esc(d.upload_presence)} | Validity: ${esc(d.validity_status)}</div>
          ${(d.warnings || []).map((w) => `<div class="text-mono even-smaller" style="color:#b91c1c;">${esc(w)}</div>`).join('')}
        </div>
        <div class="reg-actions">
          <span class="reg-pill ${d.checklist_state === 'APPLICABLE' ? 'is-ok' : d.checklist_state === 'MISSING' || d.checklist_state === 'UNRESOLVED' ? 'is-warn' : ''}">${esc(d.checklist_state)}</span>
          ${d.requirement_applicability !== 'INAPPLICABLE' ? `<button type="button" class="reg-btn" data-declare-doc="${esc(d.doc_id)}">${esc(t('btnMarkReady'))}</button>` : ''}
        </div>
      </div>`
      )
      .join('');

    docsEl.querySelectorAll('[data-declare-doc]').forEach((btn) => {
      btn.addEventListener('click', async () => {
        setError(null);
        try {
          await API.uploadDocument(state.businessId, btn.getAttribute('data-declare-doc'), true, null, null);
          await refreshChecklist();
        } catch (e) {
          setError(e);
        }
      });
    });

    const mock = data.mock_submission || {};
    escEl.innerHTML = `
      <div class="reg-actions" style="margin-bottom:1rem;">
        <span class="reg-pill is-blue">Readiness: ${esc(data.readiness_state)}</span>
        <span class="reg-pill">${mock.mock_form_unlocked ? `Mock Form: ${esc(mock.form_type)}` : 'Mock Form Locked'}</span>
      </div>
      <div class="reg-disclaimer">${esc(t('disclaimer'))}</div>
      ${state.escalation ? `<div class="reg-panel" style="margin-top:1rem;"><div class="text-mono is-smaller">Escalation ID: ${esc(state.escalation.escalation_id)} (${esc(state.escalation.trigger_type)})</div><p>${esc(state.escalation.summary)}</p><p class="text-mono even-smaller">Authority: ${esc(state.escalation.recommended_authority)}</p></div>` : ''}
    `;
  }

  function renderAll() {
    renderLanguageBar();
    renderCopy();
    renderBusinessStatus();
    renderHistory();
    renderFacts();
    renderEvaluation();
    renderChecklistAndMock();
  }

  async function refreshBusiness() {
    if (!state.businessId) return;
    const data = await API.getBusiness(state.businessId);
    state.profile = data.profile;
    state.confirmedFacts = data.confirmed_facts || [];
    state.unconfirmedFacts = data.unconfirmed_facts || [];
    renderBusinessStatus();
    renderFacts();
  }

  async function refreshChecklist() {
    if (!state.businessId) return;
    state.checklistData = await API.getChecklist(state.businessId);
    renderChecklistAndMock();
  }

  async function initNavigator() {
    const root = document.getElementById('regulensNavigator');
    if (!root) return;

    document.querySelectorAll('[data-reg-screen]').forEach((tab) => {
      tab.addEventListener('click', () => setScreen(tab.getAttribute('data-reg-screen')));
    });
    document.querySelectorAll('[data-reg-goto]').forEach((btn) => {
      btn.addEventListener('click', () => setScreen(btn.getAttribute('data-reg-goto')));
    });
    const refreshSourcesBtn = document.getElementById('regRefreshSourcesBtn');
    if (refreshSourcesBtn) refreshSourcesBtn.addEventListener('click', loadEvidenceCorpus);

    const apiPill = document.getElementById('regApiStatusPill');
    if (apiPill) {
      API.checkHealthReady()
        .then(() => {
          apiPill.textContent = 'API CONNECTED • FASTAPI READY';
          apiPill.className = 'reg-pill is-ok';
        })
        .catch(() => {
          apiPill.textContent = 'API OFFLINE • UNREACHABLE';
          apiPill.className = 'reg-pill is-warn';
        });
    }

    const initialHash = String(global.location.hash || '').replace(/^#/, '');
    const initialParamScreen = new URLSearchParams(global.location.search || '').get('screen') || '';
    const initialScreen = SCREEN_TITLES[initialParamScreen] ? initialParamScreen : (SCREEN_TITLES[initialHash] ? initialHash : 'overview');
    setScreen(initialScreen);

    renderAll();

    if (state.businessId) {
      try {
        await refreshBusiness();
        await refreshChecklist();
      } catch (_e) {
        state.businessId = '';
        global.sessionStorage.removeItem('regulens_business_id');
      }
    }
    renderAll();

    const onboardForm = document.getElementById('regOnboardForm');
    if (onboardForm) {
      onboardForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        setError(null);
        const name = document.getElementById('regBizName').value.trim();
        const st = document.getElementById('regBizState').value.trim().toUpperCase();
        const ent = document.getElementById('regBizEntity').value;
        if (!name || !st) return;
        try {
          const payload = {
            business_name: name,
            primary_activity: 'packaged_snacks_manufacturing',
            operating_states: st.split(',').map((s) => s.trim()).filter(Boolean),
            preferred_lang: state.preferredLang,
          };
          if (ent) payload.entity_type = ent;
          const res = await API.createBusiness(payload);
          state.businessId = res.business_id;
          global.sessionStorage.setItem('regulens_business_id', res.business_id);
          if (ent) {
            await API.createFacts(state.businessId, [{ fact_key: 'entity_type', value: ent, confidence: 1.0 }]);
          }
          pushHistory('SYSTEM', `Created BusinessProfile ${res.business_id}`);
          await refreshBusiness();
        } catch (err) {
          setError(err);
        }
      });
    }

    const audioBtn = document.getElementById('regAudioSubmitBtn');
    if (audioBtn) {
      audioBtn.addEventListener('click', async () => {
        if (!state.businessId) return setError({ message: t('errNeedBiz') });
        const fileEl = document.getElementById('regAudioFile');
        if (!fileEl || !fileEl.files.length) return setError({ message: t('errNeedAudio') });
        setError(null);
        try {
          const res = await API.transcribeAudio(state.businessId, state.preferredLang, fileEl.files[0]);
          pushHistory('ASR_STATUS', res.fallback_used ? `Text-only fallback: ${res.message}` : res.raw_transcript);
        } catch (err) {
          setError(err);
        }
      });
    }

    // Honest text-note logging (zero client-side regex extraction engine; guides user to structured fact form)
    const textBtn = document.getElementById('regTextSubmitBtn');
    if (textBtn) {
      textBtn.addEventListener('click', () => {
        if (!state.businessId) return setError({ message: t('errNeedBiz') });
        const txt = document.getElementById('regUtteranceInput').value.trim();
        if (!txt) return;
        setError(null);
        pushHistory('USER_NOTE', txt);
        pushHistory('SYSTEM', t('textLimitationNote'));
        document.getElementById('regUtteranceInput').value = '';
      });
    }

    const manualFactForm = document.getElementById('regManualFactForm');
    if (manualFactForm) {
      manualFactForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!state.businessId) return setError({ message: t('errNeedBiz') });
        const key = document.getElementById('regFactKey').value;
        const rawVal = document.getElementById('regFactVal').value.trim();
        if (!rawVal) return;
        let val = rawVal;
        if (val === 'true') val = true;
        else if (val === 'false') val = false;
        else if (!Number.isNaN(Number(val))) val = Number(val);
        setError(null);
        try {
          await API.createFacts(state.businessId, [{ fact_key: key, value: val, confidence: 1.0 }]);
          document.getElementById('regFactVal').value = '';
          await refreshBusiness();
        } catch (err) {
          setError(err);
        }
      });
    }

    const runEvalHandler = async () => {
      if (!state.businessId) return setError({ message: t('errNeedBiz') });
      setError(null);
      try {
        state.evaluation = await API.runEvaluation(state.businessId);
        if (state.evaluation.escalation && state.evaluation.escalation.escalation_id) {
          state.escalation = await API.getEscalation(state.evaluation.escalation.escalation_id);
        } else {
          state.escalation = null;
        }
        renderBusinessStatus();
        renderEvaluation();
        await refreshChecklist();
        setScreen('assessment');
      } catch (err) {
        setError(err);
      }
    };
    const evalBtn = document.getElementById('regRunEvalBtn');
    const evalBtn2 = document.getElementById('regRunEvalBtn2');
    if (evalBtn) evalBtn.addEventListener('click', runEvalHandler);
    if (evalBtn2) evalBtn2.addEventListener('click', runEvalHandler);

    const docUploadBtn = document.getElementById('regDocUploadBtn');
    if (docUploadBtn) {
      docUploadBtn.addEventListener('click', async () => {
        if (!state.businessId) return setError({ message: t('errNeedBiz') });
        const docId = document.getElementById('regDocSelect').value;
        const fileEl = document.getElementById('regDocFile');
        if (!fileEl || !fileEl.files.length) return setError({ message: t('errNeedDoc') });
        setError(null);
        try {
          await API.uploadDocument(state.businessId, docId, true, fileEl.files[0], null);
          await refreshChecklist();
        } catch (err) {
          setError(err);
        }
      });
    }

    const escBtn = document.getElementById('regCreateEscBtn');
    if (escBtn) {
      escBtn.addEventListener('click', async () => {
        if (!state.businessId || !state.evaluation) {
          return setError({ message: t('errNeedEval') });
        }
        const notes = document.getElementById('regEscNotes').value.trim();
        setError(null);
        try {
          state.escalation = await API.createEscalation(
            state.businessId,
            state.evaluation.evaluation_id,
            'CONFLICT',
            notes || 'User requested human compliance review.'
          );
          renderChecklistAndMock();
        } catch (err) {
          setError(err);
        }
      });
    }
  }

  global.RegulensNavigator = { UI_COPY, LANGUAGES };
  document.addEventListener('DOMContentLoaded', initNavigator);
})(window);
