/**
 * REGULENS API Client (/api/v1/*)
 * Strictly follows backend/app/api/v1/routes.py and API_CONTRACT.md.
 * Zero secrets, configurable base URL, timeout handling, XSS-safe escaping.
 */
(function (global) {
  'use strict';

  const LOCAL_FALLBACK_API_BASE = 'http://127.0.0.1:8000/api/v1';
  const SAME_ORIGIN_API_BASE = '/api/v1';
  const DEFAULT_TIMEOUT_MS = 15000;

  function isLocalHost() {
    if (!global.location) return true;
    const host = String(global.location.hostname || '').toLowerCase();
    const proto = String(global.location.protocol || '').toLowerCase();
    return proto === 'file:' || host === '' || host === 'localhost' || host === '127.0.0.1' || host === '[::1]';
  }

  function getConfiguredMetaBase() {
    if (!global.document) return '';
    const meta = global.document.querySelector('meta[name="regulens-api-base"]');
    return meta ? String(meta.getAttribute('content') || '').trim() : '';
  }

  function getApiBase() {
    const stored = global.localStorage ? global.localStorage.getItem('regulens_api_base') : '';
    const raw =
      global.REGULENS_API_BASE ||
      getConfiguredMetaBase() ||
      stored ||
      (isLocalHost() ? LOCAL_FALLBACK_API_BASE : SAME_ORIGIN_API_BASE);
    return String(raw).replace(/\/+$/, '');
  }

  function getHealthBase() {
    return getApiBase().replace(/\/api\/v1$/, '');
  }

  function escapeHtml(value) {
    if (value === null || value === undefined) return '';
    return String(value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  class RegulensApiError extends Error {
    constructor(status, errorCode, message, details) {
      super(message || 'Request failed');
      this.name = 'RegulensApiError';
      this.status = status;
      this.errorCode = errorCode || 'API_ERROR';
      this.details = details || {};
    }
  }

  async function request(path, options) {
    const opts = options || {};
    const controller = new AbortController();
    const timeoutMs = opts.timeoutMs || DEFAULT_TIMEOUT_MS;
    const timer = setTimeout(() => controller.abort(), timeoutMs);

    const isFormData = typeof FormData !== 'undefined' && opts.body instanceof FormData;
    const headers = Object.assign({}, opts.headers || {});
    if (!isFormData && opts.body !== undefined && !headers['Content-Type']) {
      headers['Content-Type'] = 'application/json';
    }

    const url = opts.absoluteUrl ? path : `${getApiBase()}${path}`;
    try {
      const resp = await fetch(url, {
        method: opts.method || 'GET',
        headers,
        body: isFormData ? opts.body : opts.body !== undefined ? JSON.stringify(opts.body) : undefined,
        signal: controller.signal,
      });

      let data = null;
      const ct = resp.headers.get('content-type') || '';
      if (ct.includes('application/json')) {
        data = await resp.json();
      } else {
        data = { message: await resp.text() };
      }

      if (!resp.ok) {
        throw new RegulensApiError(
          resp.status,
          (data && data.error_code) || `HTTP_${resp.status}`,
          (data && data.message) || `Request failed with status ${resp.status}`,
          (data && data.details) || {}
        );
      }
      return data;
    } catch (err) {
      if (err instanceof RegulensApiError) throw err;
      if (err && err.name === 'AbortError') {
        throw new RegulensApiError(408, 'REQUEST_TIMEOUT', 'Backend request timed out.');
      }
      throw new RegulensApiError(0, 'NETWORK_ERROR', 'Unable to reach REGULENS backend API.');
    } finally {
      clearTimeout(timer);
    }
  }

  const RegulensAPI = {
    getApiBase,
    escapeHtml,
    RegulensApiError,

    checkHealthReady() {
      return request(`${getHealthBase()}/health/ready`, { absoluteUrl: true });
    },

    createBusiness(payload) {
      return request('/businesses', { method: 'POST', body: payload });
    },

    getBusiness(businessId) {
      return request(`/businesses/${encodeURIComponent(businessId)}`);
    },

    patchBusiness(businessId, payload) {
      return request(`/businesses/${encodeURIComponent(businessId)}`, { method: 'PATCH', body: payload });
    },

    createFacts(businessId, facts, interactionId) {
      const body = { facts };
      if (interactionId) body.interaction_id = interactionId;
      return request(`/businesses/${encodeURIComponent(businessId)}/facts`, { method: 'POST', body });
    },

    confirmFact(factId) {
      return request(`/facts/${encodeURIComponent(factId)}/confirm`, {
        method: 'POST',
        body: { confirmed: true },
      });
    },

    correctFact(factId, correctedValue, unit, reason) {
      const body = { corrected_value: correctedValue };
      if (unit !== undefined && unit !== null && unit !== '') body.unit = unit;
      if (reason) body.reason = reason;
      return request(`/facts/${encodeURIComponent(factId)}/correct`, { method: 'POST', body });
    },

    transcribeAudio(businessId, lang, file) {
      const fd = new FormData();
      fd.append('business_id', businessId);
      fd.append('lang', lang);
      fd.append('audio', file);
      return request('/language/transcribe', { method: 'POST', body: fd });
    },

    translateText(text, sourceLang, targetLang) {
      return request('/language/translate', {
        method: 'POST',
        body: { text, source_lang: sourceLang, target_lang: targetLang },
      });
    },

    synthesizeSpeech(text, lang) {
      return request('/language/synthesize', {
        method: 'POST',
        body: { text, lang },
      });
    },

    runEvaluation(businessId, evalDate) {
      const body = { business_id: businessId };
      if (evalDate) body.eval_date = evalDate;
      return request('/evaluations', { method: 'POST', body });
    },

    getEvaluation(evaluationId) {
      return request(`/evaluations/${encodeURIComponent(evaluationId)}`);
    },

    listRules(asOfDate) {
      const qs = asOfDate ? `?as_of_date=${encodeURIComponent(asOfDate)}` : '';
      return request(`/rules${qs}`);
    },

    listSources(status) {
      const qs = status ? `?status=${encodeURIComponent(status)}` : '';
      return request(`/sources${qs}`);
    },

    uploadDocument(businessId, docId, declaredReady, file, extractedMeta) {
      const fd = new FormData();
      fd.append('business_id', businessId);
      fd.append('doc_id', docId);
      fd.append('declared_ready', String(Boolean(declaredReady)));
      if (extractedMeta) {
        fd.append('extracted_meta_json', JSON.stringify(extractedMeta));
      }
      if (file) {
        fd.append('file', file);
      }
      return request('/documents', { method: 'POST', body: fd });
    },

    getChecklist(businessId) {
      return request(`/documents/checklist/${encodeURIComponent(businessId)}`);
    },

    createEscalation(businessId, evaluationId, triggerType, notes, conflictingSourceIds) {
      const body = {
        business_id: businessId,
        evaluation_id: evaluationId,
        trigger_type: triggerType,
      };
      if (notes) body.notes = notes;
      if (conflictingSourceIds) body.conflicting_source_ids = conflictingSourceIds;
      return request('/escalations', { method: 'POST', body });
    },

    getEscalation(escalationId) {
      return request(`/escalations/${encodeURIComponent(escalationId)}`);
    },
  };

  global.RegulensAPI = RegulensAPI;
  global.RegulensApiError = RegulensApiError;

  // Bind Contact Drawer open/close reliably on any page loading regulens-api.js
  if (global.document) {
    const bindContact = function () {
      const drawer = global.document.getElementById('contact') || global.document.querySelector('.section_contact');
      if (!drawer) return;
      const openDrawer = function (e) {
        if (e) e.preventDefault();
        drawer.style.display = 'block';
        drawer.classList.add('is-open');
        global.document.body.style.overflow = 'hidden';
      };
      const closeDrawer = function () {
        drawer.classList.remove('is-open');
        drawer.style.display = 'none';
        global.document.body.style.overflow = '';
      };
      global.document.querySelectorAll('.nav-top_right .link, #openForm, a[href="#contact"], [data-cursor-hover="Let\'s talk"]').forEach(function (el) {
        el.addEventListener('click', openDrawer);
      });
      const closeBtn = global.document.getElementById('closeForm');
      if (closeBtn) closeBtn.addEventListener('click', closeDrawer);
      const overlay = drawer.querySelector('.contact_background');
      if (overlay) overlay.addEventListener('click', closeDrawer);
      global.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && drawer.classList.contains('is-open')) closeDrawer();
      });
    };
    if (global.document.readyState === 'loading') {
      global.document.addEventListener('DOMContentLoaded', bindContact);
    } else {
      bindContact();
    }
  }
})(window);
