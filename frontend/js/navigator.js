/**
 * REGULENS Interactive Navigator (Steps A–G)
 * Connects GP editorial UI to /api/v1/* without duplicating backend rule logic.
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
      onboarding: 'Step A — Business Onboarding',
      workspace: 'Steps B–D — Voice/Text & Fact Confirmation',
      evalTitle: 'Step E — Deterministic Eligibility Evaluation',
      docsTitle: 'Step F — 5-State Document Readiness',
      escTitle: 'Step G — Mock Draft & Human Escalation',
    },
    hi: {
      title: 'REGULENS नियामक नेविगेटर',
      subtitle: 'व्यवसाय को समझें। निर्धारित FSSAI मार्ग तय करें। हर आवश्यकता को प्रमाणित करें।',
      onboarding: 'चरण A — व्यवसाय ऑनबोर्डिंग',
      workspace: 'चरण B–D — आवाज़/टेक्स्ट और तथ्य पुष्टि',
      evalTitle: 'चरण E — नियम-आधारित पात्रता मूल्यांकन',
      docsTitle: 'चरण F — 5-अवस्था दस्तावेज़ तैयारी',
      escTitle: 'चरण G — मॉक ड्राफ्ट और मानव एस्केलेशन',
    },
    gu: {
      title: 'REGULENS નિયમનકારી નેવિગેટર',
      subtitle: 'વ્યવસાયને સમજો. નિર્ધારિત FSSAI માર્ગ નક્કી કરો. દરેક જરૂરિયાત સાબિત કરો.',
      onboarding: 'પગલું A — વ્યવસાય ઓનબોર્ડિંગ',
      workspace: 'પગલું B–D — અવાજ/ટેક્સ્ટ અને હકીકત પુષ્ટિ',
      evalTitle: 'પગલું E — નિયમ-આધારિત પાત્રતા મૂલ્યાંકન',
      docsTitle: 'પગલું F — 5-સ્થિતિ દસ્તાવેજ તૈયારી',
      escTitle: 'પગલું G — મોક ડ્રાફ્ટ અને માનવ એસ્કેલેશન',
    },
    mr: {
      title: 'REGULENS नियामक नेव्हिगेटर',
      subtitle: 'व्यवसाय समजून घ्या. निर्धारित FSSAI मार्ग ठरवा. प्रत्येक आवश्यकता सिद्ध करा.',
      onboarding: 'पायरी A — व्यवसाय ऑनबोर्डिंग',
      workspace: 'पायरी B–D — आवाज/मजकूर आणि तथ्य पुष्टी',
      evalTitle: 'पायरी E — नियम-आधारित पात्रता मूल्यांकन',
      docsTitle: 'पायरी F — 5-स्थिती दस्तऐवज तयारी',
      escTitle: 'पायरी G — मॉक मसुदा आणि मानवी एस्केलेशन',
    },
    bn: {
      title: 'REGULENS রেগুলেটরি নেভিগেটর',
      subtitle: 'ব্যবসা বুঝুন। নির্ধারিত FSSAI পথ নির্ধারণ করুন। প্রতিটি প্রয়োজন প্রমাণ করুন।',
      onboarding: 'ধাপ A — ব্যবসা অনবোর্ডিং',
      workspace: 'ধাপ B–D — ভয়েস/টেক্সট এবং তথ্য নিশ্চিতকরণ',
      evalTitle: 'ধাপ E — নিয়ম-ভিত্তিক যোগ্যতা মূল্যায়ন',
      docsTitle: 'ধাপ F — ৫-অবস্থার নথি প্রস্তুতি',
      escTitle: 'ধাপ G — মক খসড়া এবং মানব এসকেলেশন',
    },
    ta: {
      title: 'REGULENS ஒழுங்குமுறை வழிகாட்டி',
      subtitle: 'வணிகத்தை புரிந்துகொள்ளுங்கள். உரிய FSSAI வழியை தீர்மானியுங்கள். ஒவ்வொரு தேவையையும் நிரூபியுங்கள்.',
      onboarding: 'படி A — வணிக பதிவு',
      workspace: 'படி B–D — குரல்/உரை மற்றும் தகவல் உறுதிப்படுத்தல்',
      evalTitle: 'படி E — விதி அடிப்படையிலான தகுதி மதிப்பீடு',
      docsTitle: 'படி F — 5-நிலை ஆவணத் தயார்நிலை',
      escTitle: 'படி G — மாதிரி வரைவு மற்றும் மனித பரிந்துரை',
    },
  };

  const state = {
    businessId: global.sessionStorage.getItem('regulens_business_id') || '',
    preferredLang: global.localStorage.getItem('regulens_lang') || 'en',
    profile: null,
    confirmedFacts: [],
    unconfirmedFacts: [],
    evaluation: null,
    checklistData: null,
    escalation: null,
    history: [],
    loading: false,
    error: null,
  };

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
    const box = document.getElementById('regErrorBox');
    if (box) {
      if (state.error) {
        box.style.display = 'block';
        box.textContent = state.error;
      } else {
        box.style.display = 'none';
        box.textContent = '';
      }
    }
  }

  function parseCandidateFactsClient(text) {
    const facts = [];
    const lower = text.toLowerCase();
    // Do not guess ambiguous ranges
    if (/\b\d+(?:\.\d+)?\s*(?:or|to|-|के|से)\s*\d+(?:\.\d+)?\b/i.test(lower)) {
      return facts;
    }
    const cr = text.match(/(\d+(?:\.\d+)?)\s*(?:crore|cr|करोड़|કરોડ|कोटी|কোটি|கோடி)/i);
    const lakh = text.match(/(\d+(?:\.\d+)?)\s*(?:lakh|lac|lakhs|लाख|લાખ|লক্ষ|লাখ|லட்சம்)/i);
    if (cr) {
      facts.push({ fact_key: 'annual_turnover_inr', value: parseFloat(cr[1]) * 10000000, unit: 'INR', confidence: 0.9 });
    } else if (lakh) {
      facts.push({ fact_key: 'annual_turnover_inr', value: parseFloat(lakh[1]) * 100000, unit: 'INR', confidence: 0.9 });
    }
    const mt = text.match(/(\d+(?:\.\d+)?)\s*(?:mt|tonne|tonnes|ton|टन)/i);
    const kg = text.match(/(\d+(?:\.\d+)?)\s*(?:kg|kilo|किलो|કિલો|কেজি|கிலோ)/i);
    if (mt) {
      facts.push({ fact_key: 'daily_capacity_kg', value: parseFloat(mt[1]) * 1000, unit: 'kg/day', confidence: 0.9 });
    } else if (kg) {
      facts.push({ fact_key: 'daily_capacity_kg', value: parseFloat(kg[1]), unit: 'kg/day', confidence: 0.9 });
    }
    if (/(import|export|dubai|malaysia|आयात|निर्यात)/i.test(lower)) {
      facts.push({ fact_key: 'import_export', value: true, confidence: 0.85 });
    }
    if (/(ashwagandha|immunity|blood sugar|nutraceutical)/i.test(lower)) {
      facts.push({ fact_key: 'has_nutraceutical_or_therapeutic_claim', value: true, confidence: 0.9 });
    }
    return facts;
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
        renderLanguageBar();
        renderCopy();
      });
    });
  }

  function renderCopy() {
    const c = UI_COPY[state.preferredLang] || UI_COPY.en;
    const set = (id, val) => {
      const el = document.getElementById(id);
      if (el) el.textContent = val;
    };
    set('regHeroTitle', c.title);
    set('regHeroSub', c.subtitle);
    set('regHeadingOnboard', c.onboarding);
    set('regHeadingWorkspace', c.workspace);
    set('regHeadingEval', c.evalTitle);
    set('regHeadingDocs', c.docsTitle);
    set('regHeadingEsc', c.escTitle);
  }

  function renderBusinessStatus() {
    const el = document.getElementById('regBusinessSummary');
    if (!el) return;
    if (!state.businessId || !state.profile) {
      el.innerHTML = '<span class="reg-pill">No Active Session — Complete Step A</span>';
      return;
    }
    el.innerHTML = `
      <div class="reg-actions">
        <span class="reg-pill is-blue">${esc(state.profile.business_name)}</span>
        <span class="reg-pill">ID: ${esc(state.businessId.slice(0, 8))}...</span>
        <span class="reg-pill">States: ${esc((state.profile.operating_states || []).join(', '))}</span>
        <span class="reg-pill">Lang: ${esc(state.preferredLang.toUpperCase())}</span>
        ${state.profile.entity_type ? `<span class="reg-pill">${esc(state.profile.entity_type)}</span>` : ''}
      </div>
    `;
  }

  function renderHistory() {
    const el = document.getElementById('regHistoryBox');
    if (!el) return;
    if (!state.history.length) {
      el.innerHTML = '<p class="text-mono even-smaller">Conversation history will appear here.</p>';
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
      el.innerHTML = '<p class="text-mono even-smaller">No facts extracted yet. Submit voice/text or add a structured fact below.</p>';
      return;
    }
    el.innerHTML = all
      .map(
        (f) => `
      <div class="reg-fact-row" data-fact-id="${esc(f.fact_id)}">
        <div>
          <div class="text-mono is-smaller">${esc(f.fact_key)}</div>
          <div><strong>${esc(JSON.stringify(f.value))}</strong> ${f.unit ? esc(f.unit) : ''}</div>
          <div class="text-mono even-smaller">Status: ${f.confirmed ? 'CONFIRMED' : 'UNCONFIRMED (User Review Required)'}</div>
        </div>
        <div class="reg-actions">
          ${!f.confirmed ? `<button type="button" class="reg-btn is-primary" data-confirm-fact="${esc(f.fact_id)}">Confirm</button>` : '<span class="reg-pill is-ok">Confirmed</span>'}
          <button type="button" class="reg-btn" data-correct-fact="${esc(f.fact_id)}">Correct</button>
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
      el.innerHTML = '<p class="text-mono even-smaller">Confirm facts above and click "Run Deterministic Evaluation".</p>';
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
      ${ev.escalation ? `<div class="reg-error-banner"><strong>Escalation Triggered (${esc(ev.escalation.trigger_type)}):</strong> ${esc(ev.escalation.summary)}</div>` : ''}
      <div><strong class="text-mono is-smaller">Supporting Regulatory Evidence</strong>${evidenceHtml || '<p class="text-mono even-smaller">Awaiting clarifications.</p>'}</div>
    `;
  }

  function renderChecklistAndMock() {
    const docsEl = document.getElementById('regChecklistBox');
    const escEl = document.getElementById('regMockEscalationBox');
    if (!docsEl || !escEl) return;
    const data = state.checklistData;
    if (!data) {
      docsEl.innerHTML = '<p class="text-mono even-smaller">Run evaluation first to load the 5-state checklist.</p>';
      escEl.innerHTML = '<p class="text-mono even-smaller">Readiness & escalation status will appear after evaluation.</p>';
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
          ${d.requirement_applicability !== 'INAPPLICABLE' ? `<button type="button" class="reg-btn" data-declare-doc="${esc(d.doc_id)}">Mark Ready</button>` : ''}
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
      <div class="reg-disclaimer">${esc(mock.disclaimer || 'NON-OFFICIAL DRAFT PREPARATION PACKAGE — NOT SUBMITTED TO FoSCoS OR APPROVED BY FSSAI.')}</div>
      ${state.escalation ? `<div class="reg-panel" style="margin-top:1rem;"><div class="text-mono is-smaller">Escalation ID: ${esc(state.escalation.escalation_id)} (${esc(state.escalation.trigger_type)})</div><p>${esc(state.escalation.summary)}</p><p class="text-mono even-smaller">Authority: ${esc(state.escalation.recommended_authority)}</p></div>` : ''}
    `;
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

    renderLanguageBar();
    renderCopy();
    renderHistory();

    if (state.businessId) {
      try {
        await refreshBusiness();
        await refreshChecklist();
      } catch (_e) {
        state.businessId = '';
        global.sessionStorage.removeItem('regulens_business_id');
      }
    }
    renderBusinessStatus();
    renderFacts();
    renderEvaluation();
    renderChecklistAndMock();

    // Step A: Business Onboarding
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

    // Step C: Audio Upload (Honest BHASHINI Fallback)
    const audioBtn = document.getElementById('regAudioSubmitBtn');
    if (audioBtn) {
      audioBtn.addEventListener('click', async () => {
        if (!state.businessId) return setError({ message: 'Please complete Step A Business Onboarding first.' });
        const fileEl = document.getElementById('regAudioFile');
        if (!fileEl || !fileEl.files.length) return setError({ message: 'Select an audio file first.' });
        setError(null);
        try {
          const res = await API.transcribeAudio(state.businessId, state.preferredLang, fileEl.files[0]);
          pushHistory('ASR_STATUS', res.fallback_used ? `Text-only fallback: ${res.message}` : res.raw_transcript);
        } catch (err) {
          setError(err);
        }
      });
    }

    // Step C/D: Text Utterance -> Candidate Draft Facts (Unconfirmed)
    const textBtn = document.getElementById('regTextSubmitBtn');
    if (textBtn) {
      textBtn.addEventListener('click', async () => {
        if (!state.businessId) return setError({ message: 'Please complete Step A Business Onboarding first.' });
        const txt = document.getElementById('regUtteranceInput').value.trim();
        if (!txt) return;
        setError(null);
        pushHistory('USER', txt);
        const candidates = parseCandidateFactsClient(txt);
        if (!candidates.length) {
          pushHistory('SYSTEM', 'No unambiguous numeric facts extracted. Please add structured facts below.');
          return;
        }
        try {
          await API.createFacts(state.businessId, candidates);
          document.getElementById('regUtteranceInput').value = '';
          await refreshBusiness();
        } catch (err) {
          setError(err);
        }
      });
    }

    // Manual Structured Fact Submission
    const manualFactForm = document.getElementById('regManualFactForm');
    if (manualFactForm) {
      manualFactForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!state.businessId) return setError({ message: 'Please complete Step A Business Onboarding first.' });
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

    // Step E: Deterministic Evaluation
    const evalBtn = document.getElementById('regRunEvalBtn');
    if (evalBtn) {
      evalBtn.addEventListener('click', async () => {
        if (!state.businessId) return setError({ message: 'Please complete Step A Business Onboarding first.' });
        setError(null);
        try {
          state.evaluation = await API.runEvaluation(state.businessId);
          if (state.evaluation.escalation && state.evaluation.escalation.escalation_id) {
            state.escalation = await API.getEscalation(state.evaluation.escalation.escalation_id);
          } else {
            state.escalation = null;
          }
          renderEvaluation();
          await refreshChecklist();
        } catch (err) {
          setError(err);
        }
      });
    }

    // Step F: Document File Upload
    const docUploadBtn = document.getElementById('regDocUploadBtn');
    if (docUploadBtn) {
      docUploadBtn.addEventListener('click', async () => {
        if (!state.businessId) return setError({ message: 'Please complete Step A Business Onboarding first.' });
        const docId = document.getElementById('regDocSelect').value;
        const fileEl = document.getElementById('regDocFile');
        if (!fileEl || !fileEl.files.length) return setError({ message: 'Choose a PDF/PNG/JPEG/DOCX file first.' });
        setError(null);
        try {
          await API.uploadDocument(state.businessId, docId, true, fileEl.files[0], null);
          await refreshChecklist();
        } catch (err) {
          setError(err);
        }
      });
    }

    // Step G: Manual Escalation
    const escBtn = document.getElementById('regCreateEscBtn');
    if (escBtn) {
      escBtn.addEventListener('click', async () => {
        if (!state.businessId || !state.evaluation) {
          return setError({ message: 'Run deterministic evaluation before requesting escalation.' });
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

  document.addEventListener('DOMContentLoaded', initNavigator);
})(window);
