(function (window, document) {
  "use strict";

  function initBusinessOnboarding() {
    var form = document.getElementById("wf-form-Contact-Form");
    if (!form || !window.RegulensAPI) return;

    var status = form.querySelector("[data-regulens-status]");
    var done = form.parentElement && form.parentElement.querySelector(".w-form-done");
    var fail = form.parentElement && form.parentElement.querySelector(".w-form-fail");
    var submit = form.querySelector('[type="submit"]');

    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      event.stopImmediatePropagation();
      // The backend requires at least one operating state. The form uses novalidate
      // to preserve the custom drawer UI, so trigger native constraints explicitly.
      if (!form.reportValidity()) return;
      if (status) status.textContent = "Creating your business profile…";
      if (submit) { submit.disabled = true; submit.value = "Please wait…"; submit.textContent = "Please wait…"; }

      try {
        var fd = new FormData(form);
        var state = String(fd.get("operating_state") || "").trim();
        var payload = {
          business_name: String(fd.get("business_name") || "").trim(),
          primary_activity: "packaged_snacks_manufacturing",
          operating_states: state ? [state] : [],
          preferred_lang: String(fd.get("preferred_lang") || "en")
        };
        var entity = fd.get("entity_type");
        if (entity) payload.entity_type = String(entity);

        var result = await window.RegulensAPI.createBusiness(payload);
        if (!result || !result.business_id) throw new Error("The API response did not include a business profile ID.");

        try { sessionStorage.setItem("regulens.businessId", result.business_id); } catch (_) {}
        try { sessionStorage.setItem("regulens.preferredLanguage", payload.preferred_lang); } catch (_) {}

        form.style.display = "none";
        if (fail) fail.style.display = "none";
        if (done) {
          done.style.display = "block";
          var message = done.querySelector("div") || done;
          message.textContent = "Business profile created. ";
          var link = document.createElement("a");
          link.href = "approach.html?business_id=" + encodeURIComponent(result.business_id);
          link.textContent = "Continue to the REGULENS Navigator";
          link.className = "link-underline";
          message.appendChild(link);
        }
      } catch (error) {
        if (status) status.textContent = error && error.message ? error.message : "Unable to create the business profile.";
        if (fail) {
          fail.style.display = "block";
          var failMessage = fail.querySelector("div") || fail;
          failMessage.textContent = error && error.message ? error.message : "Unable to create the business profile.";
        }
      } finally {
        if (submit) { submit.disabled = false; submit.value = "Create business profile"; submit.textContent = "Create business profile"; }
      }
    }, true);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initBusinessOnboarding);
  else initBusinessOnboarding();
})(window, document);
