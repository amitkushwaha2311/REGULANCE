/**
 * REGULENS Homepage Experience:
 * 1. Cinematic 4-Beat GSAP/ScrollTrigger Motion Sequence
 * 2. Real Product Onboarding Flow connected to /api/v1/businesses & /facts
 */
(function (window, document) {
  'use strict';

  var ONBOARD_COPY = {
    en: {
      heading: 'Start Your FSSAI Assessment',
      sub: 'Step 1 of 3 — Enter your packaged-snacks manufacturing profile. Your session connects directly to the deterministic REGULENS rule engine.',
      lblName: 'Business Name',
      lblState: 'Operating State(s) (2-letter code, e.g. MH or MH, GJ)',
      lblEntity: 'Entity Type (Optional)',
      lblTurnover: 'Annual Turnover in INR (Optional — unconfirmed until Step D)',
      lblCapacity: 'Installed Daily Capacity in kg/day (Optional — unconfirmed until Step D)',
      btnSubmit: 'Launch REGULENS Assessment',
      btnDirect: 'Open Full Navigator Workspace',
    },
    hi: {
      heading: 'अपना FSSAI मूल्यांकन शुरू करें',
      sub: 'चरण 1 / 3 — अपने पैकेज्ड-स्नैक्स व्यवसाय का विवरण दर्ज करें। यह सत्र सीधे REGULENS नियम इंजन से जुड़ता है।',
      lblName: 'व्यवसाय का नाम',
      lblState: 'संचालन राज्य (2-अक्षर कोड, उदा. MH या MH, GJ)',
      lblEntity: 'व्यवसाय प्रकार (वैकल्पिक)',
      lblTurnover: 'वार्षिक टर्नओवर INR में (वैकल्पिक — चरण D में पुष्टि)',
      lblCapacity: 'दैनिक क्षमता kg/day में (वैकल्पिक — चरण D में पुष्टि)',
      btnSubmit: 'REGULENS मूल्यांकन शुरू करें',
      btnDirect: 'पूरा नेविगेटर खोलें',
    },
    gu: {
      heading: 'તમારું FSSAI મૂલ્યાંકન શરૂ કરો',
      sub: 'પગલું 1 / 3 — તમારા પેકેજ્ડ-સ્નેક્સ વ્યવસાયની વિગતો દાખલ કરો.',
      lblName: 'વ્યવસાયનું નામ',
      lblState: 'રાજ્ય કોડ (દા.ત. GJ અથવા MH, GJ)',
      lblEntity: 'વ્યવસાયનો પ્રકાર (વૈકલ્પિક)',
      lblTurnover: 'વાર્ષિક ટર્નઓવર INR (વૈકલ્પિક)',
      lblCapacity: 'દૈનિક ક્ષમતા kg/day (વૈકલ્પિક)',
      btnSubmit: 'REGULENS મૂલ્યાંકન શરૂ કરો',
      btnDirect: 'સંપૂર્ણ નેવિગેટર ખોલો',
    },
    mr: {
      heading: 'तुमचे FSSAI मूल्यांकन सुरू करा',
      sub: 'पायरी 1 / 3 — तुमच्या पॅकेज्ड-स्नॅक्स व्यवसायाची माहिती भरा.',
      lblName: 'व्यवसायाचे नाव',
      lblState: 'राज्य कोड (उदा. MH किंवा MH, GJ)',
      lblEntity: 'व्यवसाय प्रकार (ऐच्छिक)',
      lblTurnover: 'वार्षिक उलाढाल INR (ऐच्छिक)',
      lblCapacity: 'दैनिक क्षमता kg/day (ऐच्छिक)',
      btnSubmit: 'REGULENS मूल्यांकन सुरू करा',
      btnDirect: 'पूर्ण नेव्हिगेटर उघडा',
    },
    bn: {
      heading: 'আপনার FSSAI মূল্যায়ন শুরু করুন',
      sub: 'ধাপ ১ / ৩ — আপনার প্যাকেজড-স্ন্যাকস ব্যবসার তথ্য দিন।',
      lblName: 'ব্যবসার নাম',
      lblState: 'রাজ্য কোড (যেমন WB বা MH, GJ)',
      lblEntity: 'ব্যবসার ধরন (ঐচ্ছিক)',
      lblTurnover: 'বার্ষিক টার্নওভার INR (ঐচ্ছিক)',
      lblCapacity: 'দৈনিক ক্ষমতা kg/day (ঐচ্ছিক)',
      btnSubmit: 'REGULENS মূল্যায়ন শুরু করুন',
      btnDirect: 'সম্পূর্ণ নেভিগেটর খুলুন',
    },
    ta: {
      heading: 'உங்கள் FSSAI மதிப்பீட்டைத் தொடங்குங்கள்',
      sub: 'படி 1 / 3 — உங்கள் பேக்கேஜ் செய்யப்பட்ட சிற்றுண்டி வணிக விவரங்களை உள்ளிடவும்.',
      lblName: 'வணிகத்தின் பெயர்',
      lblState: 'மாநிலக் குறியீடு (எ.கா. TN அல்லது MH, GJ)',
      lblEntity: 'வணிக வகை (விருப்பம்)',
      lblTurnover: 'ஆண்டு வருமானம் INR (விருப்பம்)',
      lblCapacity: 'தினசரி திறன் kg/day (விருப்பம்)',
      btnSubmit: 'REGULENS மதிப்பீட்டைத் தொடங்கு',
      btnDirect: 'முழு நேவிகேட்டரைத் திற',
    },
  };

  function initRegulensLogoPreloader() {
    var preloader = document.querySelector('.preloader');
    var wordmark = document.getElementById('regPreloaderWordmark');
    var video = document.getElementById('preloader-video');
    var skipBtn = document.getElementById('regPreloaderSkip');
    if (!preloader) return;

    var forceIntro = window.location.search.indexOf('intro=1') !== -1;
    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var finished = false;

    function finishPreloader() {
      if (finished) return;
      finished = true;
      if (video && !video.paused) {
        try { video.pause(); } catch (_) {}
      }
      preloader.style.display = 'none';
      document.documentElement.classList.remove('show-preloader');
    }

    if (!forceIntro || reduced) {
      finishPreloader();
      return;
    }

    function runWordmarkFallback() {
      preloader.classList.add('is-fallback');
      if (window.gsap && wordmark) {
        var tl = window.gsap.timeline({ onComplete: finishPreloader });
        tl.fromTo(wordmark, { scale: 0.72, opacity: 0 }, { scale: 1.0, opacity: 1, duration: 0.45, ease: 'power3.out' })
          .to(wordmark, { scale: 1.36, duration: 0.35, ease: 'power2.inOut' })
          .to(wordmark, { scale: 0.96, duration: 0.25, ease: 'power2.out' })
          .to(wordmark, { scale: 1.85, opacity: 0, duration: 0.45, ease: 'power3.in' })
          .to(preloader, { opacity: 0, duration: 0.3, ease: 'power1.out' }, '-=0.15');
      } else {
        window.setTimeout(finishPreloader, 750);
      }
    }

    if (skipBtn) {
      skipBtn.addEventListener('click', finishPreloader);
    }
    window.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !finished) finishPreloader();
    });

    // Safety cap so preloader never blocks page interaction
    window.setTimeout(finishPreloader, 4500);

    if (video) {
      video.addEventListener('ended', finishPreloader, { once: true });
      video.addEventListener('error', runWordmarkFallback, { once: true });
      var playPromise = video.play();
      if (playPromise && typeof playPromise.catch === 'function') {
        playPromise.catch(runWordmarkFallback);
      }
    } else {
      runWordmarkFallback();
    }
  }

  function initHomeContactDrawer() {
    var contact = document.getElementById('contact') || document.querySelector('.section_contact');
    if (!contact) return;

    function openContact(e) {
      if (e) e.preventDefault();
      var menu = document.querySelector('.nav-menu');
      if (menu) menu.classList.remove('is-open');
      contact.classList.add('is-open');
      contact.style.display = 'block';
      document.body.style.overflow = 'hidden';
    }

    function closeContact() {
      contact.classList.remove('is-open');
      contact.style.display = 'none';
      document.body.style.overflow = '';
    }

    document.querySelectorAll('.nav-top_right .link, #openForm, a[href="#contact"], [data-open-contact]').forEach(function (btn) {
      btn.addEventListener('click', openContact);
    });
    var closeBtn = document.getElementById('closeForm');
    if (closeBtn) closeBtn.addEventListener('click', closeContact);
    window.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && contact.classList.contains('is-open')) closeContact();
    });
  }

  function initCinematicIntro() {
    var stage = document.getElementById('regCinemaStage');
    if (!stage) return;

    var beats = Array.prototype.slice.call(stage.querySelectorAll('.reg-cinema-beat'));
    var replayBtn = document.getElementById('regCinemaReplay');
    var toggleBtn = document.getElementById('regVideoToggleBtn');
    var video = document.getElementById('regIntroVideo');

    function setActiveBeat(idx) {
      var target = idx % beats.length;
      beats.forEach(function (b, i) {
        b.classList.toggle('is-active', i === target);
      });
    }

    if (video) {
      video.pause();
      if (toggleBtn) toggleBtn.textContent = 'Play Video';

      var watchBtn = document.querySelector('a[href="#regCinemaStage"]');
      if (watchBtn) {
        watchBtn.addEventListener('click', function () {
          video.play().then(function () {
            if (toggleBtn) toggleBtn.textContent = 'Pause Video';
          }).catch(function () {});
        });
      }

      video.addEventListener('timeupdate', function () {
        if (!video.duration || !beats.length) return;
        var idx = Math.min(
          Math.floor((video.currentTime / video.duration) * beats.length),
          beats.length - 1
        );
        setActiveBeat(idx);
      });

      if (toggleBtn) {
        toggleBtn.addEventListener('click', function () {
          if (video.paused) {
            video.play().catch(function () {});
            toggleBtn.textContent = 'Pause Video';
          } else {
            video.pause();
            toggleBtn.textContent = 'Play Video';
          }
        });
      }

      if (replayBtn) {
        replayBtn.addEventListener('click', function () {
          video.currentTime = 0;
          video.play().catch(function () {});
          if (toggleBtn) toggleBtn.textContent = 'Pause Video';
        });
      }
    }

    if (window.gsap && window.ScrollTrigger) {
      window.ScrollTrigger.create({
        trigger: stage,
        start: 'top 80%',
        once: true,
        onEnter: function () {
          if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
            window.gsap.fromTo(
              beats,
              { y: 16, opacity: 0.75 },
              { y: 0, opacity: 1, duration: 0.55, stagger: 0.12, ease: 'power2.out' }
            );
          }
        },
      });
    }
  }

  function initHomeOnboarding() {
    var form = document.getElementById('regulensOnboardingForm');
    if (!form) return;

    var api = window.RegulensAPI;
    var statusEl = document.getElementById('regOnboardStatus');
    var backendBadge = document.getElementById('regBackendBadge');
    var langSelect = document.getElementById('regOnboardLang');
    var langPills = Array.prototype.slice.call(document.querySelectorAll('[data-onboard-lang]'));
    var submitBtn = document.getElementById('regOnboardSubmit');

    function applyCopy(lang) {
      var c = ONBOARD_COPY[lang] || ONBOARD_COPY.en;
      var map = {
        regOnboardHeading: c.heading,
        regOnboardSub: c.sub,
        regOnboardLblName: c.lblName,
        regOnboardLblState: c.lblState,
        regOnboardLblEntity: c.lblEntity,
        regOnboardLblTurnover: c.lblTurnover,
        regOnboardLblCapacity: c.lblCapacity,
        regOnboardSubmit: c.btnSubmit,
        regOnboardDirect: c.btnDirect,
      };
      Object.keys(map).forEach(function (id) {
        var el = document.getElementById(id);
        if (el) el.textContent = map[id];
      });
      langPills.forEach(function (p) {
        p.classList.toggle('is-active', p.getAttribute('data-onboard-lang') === lang);
      });
      if (langSelect) langSelect.value = lang;
    }

    langPills.forEach(function (pill) {
      pill.addEventListener('click', function () {
        applyCopy(pill.getAttribute('data-onboard-lang') || 'en');
      });
    });

    if (langSelect) {
      langSelect.addEventListener('change', function () {
        applyCopy(langSelect.value || 'en');
      });
    }

    applyCopy('en');

    // Live backend readiness indicator
    if (api && backendBadge) {
      api.checkHealthReady()
        .then(function () {
          backendBadge.textContent = 'API CONNECTED • FASTAPI READY';
          backendBadge.className = 'reg-pill is-ok';
        })
        .catch(function () {
          backendBadge.textContent = 'API OFFLINE • START UVICORN ON :8000';
          backendBadge.className = 'reg-pill is-warn';
        });
    }

    form.addEventListener('submit', async function (event) {
      event.preventDefault();
      if (!form.reportValidity()) return;
      if (!api) {
        if (statusEl) statusEl.textContent = 'REGULENS API client failed to load.';
        return;
      }

      var origText = submitBtn ? submitBtn.textContent : '';
      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.textContent = 'Connecting to REGULENS API...';
      }
      if (statusEl) {
        statusEl.className = 'reg-pill is-blue';
        statusEl.textContent = 'Creating verified business profile...';
      }

      try {
        var fd = new FormData(form);
        var rawStates = String(fd.get('operating_state') || '').trim();
        var states = rawStates
          .split(',')
          .map(function (s) { return s.trim().toUpperCase(); })
          .filter(Boolean);

        var lang = String(fd.get('preferred_lang') || 'en');
        var payload = {
          business_name: String(fd.get('business_name') || '').trim(),
          primary_activity: 'packaged_snacks_manufacturing',
          operating_states: states,
          preferred_lang: lang,
        };
        var entity = String(fd.get('entity_type') || '').trim();
        if (entity) payload.entity_type = entity;

        var biz = await api.createBusiness(payload);
        if (!biz || !biz.business_id) {
          throw new Error('Backend did not return a valid business_id.');
        }

        // Optional initial unconfirmed facts (user will confirm in Navigator Step D)
        var initialFacts = [];
        var turnoverVal = String(fd.get('annual_turnover_inr') || '').trim();
        var capVal = String(fd.get('daily_capacity_kg') || '').trim();
        if (turnoverVal !== '' && !isNaN(Number(turnoverVal))) {
          initialFacts.push({
            fact_key: 'annual_turnover_inr',
            value: Number(turnoverVal),
            unit: 'INR',
            confidence: 1.0,
          });
        }
        if (capVal !== '' && !isNaN(Number(capVal))) {
          initialFacts.push({
            fact_key: 'daily_capacity_kg',
            value: Number(capVal),
            unit: 'kg/day',
            confidence: 1.0,
          });
        }
        if (initialFacts.length) {
          await api.createFacts(biz.business_id, initialFacts);
        }

        try {
          window.sessionStorage.setItem('regulens_business_id', biz.business_id);
          window.sessionStorage.setItem('regulens.businessId', biz.business_id);
          window.localStorage.setItem('regulens_lang', lang);
          window.sessionStorage.setItem('regulens.preferredLanguage', lang);
        } catch (_) {}

        window.location.href =
          'approach.html?business_id=' +
          encodeURIComponent(biz.business_id) +
          '&lang=' +
          encodeURIComponent(lang) +
          '#regulensNavigator';
      } catch (err) {
        if (statusEl) {
          statusEl.className = 'reg-pill is-warn';
          statusEl.textContent =
            (err && err.message ? err.message : 'Unable to reach REGULENS backend API.') +
            ' (No fake session created.)';
        }
      } finally {
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.textContent = origText;
        }
      }
    });
  }

  function boot() {
    initRegulensLogoPreloader();
    initHomeContactDrawer();
    initCinematicIntro();
    initHomeOnboarding();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})(window, document);
