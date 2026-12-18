(function (window, document) {
  "use strict";

  var root = document.documentElement;
  var configuredBase = window.REGULENS_CONFIG && window.REGULENS_CONFIG.apiBaseUrl;
  var baseUrl = (root.getAttribute("data-api-base") || configuredBase || "http://127.0.0.1:8000/api/v1").replace(/\/+$/, "");

  function requestId() {
    if (window.crypto && typeof window.crypto.randomUUID === "function") return window.crypto.randomUUID();
    return "req-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);
  }

  function makeError(status, payload) {
    var detail = payload && typeof payload === "object" ? payload : {};
    var error = new Error(detail.message || ("REGULENS API request failed (" + status + ")."));
    error.status = status;
    error.code = detail.error_code || "API_ERROR";
    error.details = detail.details || {};
    error.payload = payload;
    return error;
  }

  async function request(path, options) {
    options = options || {};
    var headers = new Headers(options.headers || {});
    headers.set("Accept", "application/json");
    headers.set("X-Request-ID", requestId());

    var body = options.body;
    if (body !== undefined && body !== null && !(body instanceof FormData) && typeof body !== "string") {
      headers.set("Content-Type", "application/json");
      body = JSON.stringify(body);
    }

    var response;
    try {
      response = await fetch(baseUrl + path, {
        method: options.method || "GET",
        headers: headers,
        body: body,
        signal: options.signal
      });
    } catch (cause) {
      var networkError = new Error("REGULENS API is unreachable. Check that the backend is running and the API URL is correct.");
      networkError.code = "NETWORK_ERROR";
      networkError.cause = cause;
      throw networkError;
    }

    var payload = null;
    var raw = await response.text();
    if (raw) {
      try { payload = JSON.parse(raw); }
      catch (_) { payload = { message: raw.slice(0, 500) }; }
    }
    if (!response.ok) throw makeError(response.status, payload);
    return payload;
  }

  function id(value, label) {
    if (!value || typeof value !== "string") throw new TypeError(label + " is required.");
    return encodeURIComponent(value);
  }

  var api = {
    get baseUrl() { return baseUrl; },
    setBaseUrl: function (url) {
      if (typeof url !== "string" || !/^https?:\/\//i.test(url)) throw new TypeError("API base URL must be an absolute HTTP(S) URL.");
      baseUrl = url.replace(/\/+$/, "");
    },
    createBusiness: function (data) {
      return request("/businesses", { method: "POST", body: data });
    },
    getBusiness: function (businessId) {
      return request("/businesses/" + id(businessId, "businessId"));
    },
    updateBusiness: function (businessId, data) {
      return request("/businesses/" + id(businessId, "businessId"), { method: "PATCH", body: data });
    },
    addFacts: function (businessId, data) {
      return request("/businesses/" + id(businessId, "businessId") + "/facts", { method: "POST", body: data });
    },
    confirmFact: function (factId) {
      return request("/facts/" + id(factId, "factId") + "/confirm", { method: "POST", body: { confirmed: true } });
    },
    correctFact: function (factId, correctedValue, unit, reason) {
      var body = { corrected_value: correctedValue };
      if (unit !== undefined) body.unit = unit;
      if (reason !== undefined) body.reason = reason;
      return request("/facts/" + id(factId, "factId") + "/correct", { method: "POST", body: body });
    },
    transcribe: function (formData) {
      return request("/language/transcribe", { method: "POST", body: formData });
    },
    translate: function (data) {
      return request("/language/translate", { method: "POST", body: data });
    },
    synthesize: function (data) {
      return request("/language/synthesize", { method: "POST", body: data });
    },
    evaluate: function (businessId, evalDate) {
      var data = { business_id: idValue(businessId) };
      if (evalDate) data.eval_date = evalDate;
      return request("/evaluations", { method: "POST", body: data });
    },
    getEvaluation: function (evaluationId) {
      return request("/evaluations/" + id(evaluationId, "evaluationId"));
    },
    getRules: function (asOfDate) {
      return request("/rules" + (asOfDate ? "?as_of_date=" + encodeURIComponent(asOfDate) : ""));
    },
    getSources: function (status) {
      return request("/sources" + (status ? "?status=" + encodeURIComponent(status) : ""));
    },
    uploadDocument: function (formData) {
      return request("/documents", { method: "POST", body: formData });
    },
    getDocumentChecklist: function (businessId) {
      return request("/documents/checklist/" + id(businessId, "businessId"));
    },
    createEscalation: function (data) {
      return request("/escalations", { method: "POST", body: data });
    },
    getEscalation: function (escalationId) {
      return request("/escalations/" + id(escalationId, "escalationId"));
    },
    health: {
      live: function () { return requestAbsolute("/health/live"); },
      ready: function () { return requestAbsolute("/health/ready"); }
    }
  };

  function idValue(value) {
    if (!value || typeof value !== "string") throw new TypeError("businessId is required.");
    return value;
  }

  async function requestAbsolute(path) {
    var url = baseUrl.replace(/\/api\/v1$/, "") + path;
    var response = await fetch(url, { headers: { "Accept": "application/json", "X-Request-ID": requestId() } });
    var payload = await response.json().catch(function () { return null; });
    if (!response.ok) throw makeError(response.status, payload);
    return payload;
  }

  window.RegulensAPI = Object.freeze(api);
})(window, document);
