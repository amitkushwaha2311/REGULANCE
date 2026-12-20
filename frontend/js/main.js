/* ==========================================================================
   REGULENS - MAIN JAVASCRIPT ENGINE
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  initPreloader();
  initCustomCursor();
  initNavigation();
  initContactDrawer();
  initLiveClocks();
  initHeroInteractions();
  initIntroHoverMedia();
  initScrollAnimations();
});

/* ==========================================================================
   1. THEME TOGGLE (LIGHT / DARK)
   ========================================================================== */

function initTheme() {
  const modeSwitch = document.getElementById('modeSwitch');
  const modeSwitch2 = document.getElementById('modeSwitch2');
  const root = document.documentElement;

  const storedTheme = localStorage.getItem('darkMode');
  const isDark = storedTheme === 'enabled';

  applyTheme(isDark);

  function applyTheme(dark) {
    if (dark) {
      root.setAttribute('data-theme', 'dark');
      root.classList.add('is-dark');
      updateSwitchLabels('Light mode');
    } else {
      root.setAttribute('data-theme', 'light');
      root.classList.remove('is-dark');
      updateSwitchLabels('Dark mode');
    }
  }

  function updateSwitchLabels(label) {
    const targets = [modeSwitch, modeSwitch2].filter(Boolean);
    targets.forEach(sw => {
      const first = sw.querySelector('.link_first .text-mono');
      const second = sw.querySelector('.link_second .text-mono');
      if (first) first.textContent = label;
      if (second) second.textContent = label;
    });
  }

  function toggleTheme() {
    const currentlyDark = root.getAttribute('data-theme') === 'dark';
    const nextState = !currentlyDark;
    applyTheme(nextState);
    localStorage.setItem('darkMode', nextState ? 'enabled' : 'disabled');
  }

  if (modeSwitch) modeSwitch.addEventListener('click', toggleTheme);
  if (modeSwitch2) modeSwitch2.addEventListener('click', toggleTheme);
}

/* ==========================================================================
   2. PRELOADER
   ========================================================================== */

function initPreloader() {
  const preloader = document.getElementById('preloader');
  const counter = document.getElementById('preloaderCounter');
  if (!preloader || !counter) return;

  // Check if loader already ran in session
  if (sessionStorage.getItem('loaderDisplayed')) {
    preloader.style.display = 'none';
    return;
  }

  let count = 0;
  const interval = setInterval(() => {
    count += Math.floor(Math.random() * 8) + 3;
    if (count >= 100) {
      count = 100;
      counter.textContent = count + '%';
      clearInterval(interval);
      setTimeout(() => {
        preloader.classList.add('is-loaded');
        sessionStorage.setItem('loaderDisplayed', 'true');
      }, 300);
    } else {
      counter.textContent = count + '%';
    }
  }, 35);
}

/* ==========================================================================
   3. CUSTOM CURSOR
   ========================================================================== */

function initCustomCursor() {
  if (window.matchMedia('(hover: none) or (pointer: coarse) or (max-width: 1024px)').matches) {
    return;
  }

  let cursor = document.getElementById('customCursor');
  if (!cursor) {
    cursor = document.createElement('div');
    cursor.id = 'customCursor';
    cursor.classList.add('custom-cursor');
    document.body.appendChild(cursor);
  }

  let mouseX = -100;
  let mouseY = -100;
  let cursorX = -100;
  let cursorY = -100;
  let isHovering = false;
  let isVisible = false;

  const defaultOffsetX = 20;
  const defaultOffsetY = 20;
  const speed = 0.25;

  window.addEventListener('mousemove', (e) => {
    const isInsideNoCursor = !!e.target.closest('.no-cursor');
    
    if (isHovering) {
      mouseX = e.clientX + 10;
      mouseY = e.clientY + 10;
    } else {
      mouseX = e.clientX + defaultOffsetX;
      mouseY = e.clientY + defaultOffsetY;
    }

    if (!isVisible && !isInsideNoCursor) {
      cursorX = mouseX;
      cursorY = mouseY;
      isVisible = true;
      cursor.style.opacity = '1';
    } else if (isInsideNoCursor) {
      cursor.style.opacity = '0';
    } else {
      cursor.style.opacity = '1';
    }
  });

  window.addEventListener('mouseleave', () => {
    cursor.style.opacity = '0';
    isVisible = false;
  });

  function renderCursor() {
    cursorX += (mouseX - cursorX) * speed;
    cursorY += (mouseY - cursorY) * speed;
    const angle = isHovering ? -7 : 0;
    cursor.style.transform = `translate3d(${cursorX}px, ${cursorY}px, 0) rotate(${angle}deg)`;
    requestAnimationFrame(renderCursor);
  }
  requestAnimationFrame(renderCursor);

  // Global Event Delegation for dynamic/static elements with data-cursor-hover
  document.addEventListener('mouseover', (e) => {
    const hoverEl = e.target.closest('[data-cursor-hover]');
    if (hoverEl) {
      const text = hoverEl.getAttribute('data-cursor-hover');
      if (text) {
        isHovering = true;
        cursor.classList.add('hover');
        cursor.innerHTML = `<span>${text}</span>`;
      }
    }
  });

  document.addEventListener('mouseout', (e) => {
    const hoverEl = e.target.closest('[data-cursor-hover]');
    if (hoverEl) {
      const related = e.relatedTarget;
      if (!related || !hoverEl.contains(related)) {
        isHovering = false;
        cursor.classList.remove('hover');
        cursor.innerHTML = '';
      }
    }
  });
}

/* ==========================================================================
   4. NAVIGATION MENU OVERLAY
   ========================================================================== */

function initNavigation() {
  const menuToggle = document.getElementById('menuToggle');
  const navMenu = document.getElementById('navMenu');
  if (!menuToggle || !navMenu) return;

  let isOpen = false;

  menuToggle.addEventListener('click', (e) => {
    e.preventDefault();
    isOpen = !isOpen;
    if (isOpen) {
      navMenu.classList.add('is-open');
      menuToggle.querySelector('.link_first .text-mono').textContent = 'Close';
      menuToggle.querySelector('.link_second .text-mono').textContent = 'Close';
      document.body.style.overflow = 'hidden';
    } else {
      closeMenu();
    }
  });

  function closeMenu() {
    isOpen = false;
    navMenu.classList.remove('is-open');
    menuToggle.querySelector('.link_first .text-mono').textContent = 'Menu';
    menuToggle.querySelector('.link_second .text-mono').textContent = 'Open';
    document.body.style.overflow = '';
  }

  // Close menu on link click
  const menuLinks = navMenu.querySelectorAll('a');
  menuLinks.forEach(link => {
    link.addEventListener('click', () => {
      closeMenu();
    });
  });

  // ESC to close
  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && isOpen) {
      closeMenu();
    }
  });
}

/* ==========================================================================
   5. SLIDE-OUT CONTACT DRAWER
   ========================================================================== */

function initContactDrawer() {
  const contactDrawer = document.getElementById('contactDrawer') || document.getElementById('contact') || document.querySelector('.section_contact');
  const openButtons = document.querySelectorAll('[data-open-contact], #openContact, #openForm, .contact-trigger, a[href="#contact"], .nav-top_right .link, [data-cursor-hover="Let\'s talk"]');
  const closeButton = document.getElementById('closeForm');
  const continueButton = document.getElementById('closeForm2');
  const contactOverlay = document.querySelector('.contact_overlay');
  const form = document.getElementById('contactForm') || document.getElementById('wf-form-Contact-Form');
  const formBlock = document.querySelector('.contact_form-block');
  const successBlock = document.querySelector('.contact_success');
  const submitBtn = form ? form.querySelector('input[type="submit"], button[type="submit"]') : null;
  let isSubmitting = false;

  if (!contactDrawer) return;

  // Clearly label the contact drawer as a UI prototype (no backend contact endpoint exists)
  if (formBlock && !formBlock.querySelector('.reg-contact-demo-note')) {
    const note = document.createElement('p');
    note.className = 'reg-contact-demo-note text-mono is-smaller';
    note.style.marginBottom = '1rem';
    note.style.opacity = '0.85';
    note.textContent = 'Prototype / Demo Form: No backend contact delivery endpoint is configured; submissions are not transmitted.';
    formBlock.insertBefore(note, formBlock.firstChild);
  }

  const badges = document.querySelectorAll('.contact_radio_badge');

  function resetContactState() {
    if (form) form.reset();
    badges.forEach(b => {
      b.classList.remove('is-selected');
      const r = b.querySelector('input[type="radio"]');
      if (r) r.checked = false;
    });
    document.querySelectorAll('.w-radio-input').forEach(el => {
      el.classList.remove('w--redirected-checked');
    });
    if (formBlock) formBlock.style.display = '';
    if (successBlock) successBlock.classList.remove('is-visible');
    if (submitBtn) submitBtn.disabled = false;
    isSubmitting = false;
  }

  function openDrawer() {
    resetContactState();
    contactDrawer.classList.add('is-open');
    document.body.style.overflow = 'hidden';
  }

  function closeDrawer() {
    contactDrawer.classList.remove('is-open');
    document.body.style.overflow = '';
    resetContactState();
  }

  openButtons.forEach(btn => {
    if (btn.tagName !== 'A' && btn.tagName !== 'BUTTON') {
      if (!btn.hasAttribute('tabindex')) btn.setAttribute('tabindex', '0');
      if (!btn.hasAttribute('role')) btn.setAttribute('role', 'button');
      btn.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          openDrawer();
        }
      });
    }
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      openDrawer();
    });
  });

  if (closeButton) {
    closeButton.setAttribute('tabindex', '0');
    closeButton.setAttribute('role', 'button');
    closeButton.addEventListener('click', closeDrawer);
    closeButton.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); closeDrawer(); }
    });
  }
  if (continueButton) {
    continueButton.setAttribute('tabindex', '0');
    continueButton.setAttribute('role', 'button');
    continueButton.addEventListener('click', closeDrawer);
    continueButton.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); closeDrawer(); }
    });
  }
  if (contactOverlay) contactOverlay.addEventListener('click', closeDrawer);

  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && contactDrawer.classList.contains('is-open')) {
      closeDrawer();
    }
  });

  // Radio button pills (keep native radio input and visual .is-selected in sync)
  badges.forEach(badge => {
    const syncBadge = () => {
      badges.forEach(b => b.classList.remove('is-selected'));
      badge.classList.add('is-selected');
      const radio = badge.querySelector('input[type="radio"]');
      if (radio) radio.checked = true;
    };
    badge.addEventListener('click', syncBadge);
    const radio = badge.querySelector('input[type="radio"]');
    if (radio) radio.addEventListener('change', syncBadge);
  });

  // Form Submission (truthful prototype-only handler; no backend delivery endpoint exists)
  if (form) {
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      if (isSubmitting) return;
      if (typeof form.checkValidity === 'function' && !form.checkValidity()) {
        if (typeof form.reportValidity === 'function') form.reportValidity();
        return;
      }
      isSubmitting = true;
      if (submitBtn) submitBtn.disabled = true;

      try {
        if (formBlock && successBlock) {
          const titleEl = successBlock.querySelector('.heading-style-h2');
          if (titleEl) {
            titleEl.textContent = 'Prototype Notice — Not Sent';
          }
          let detailEl = successBlock.querySelector('.reg-contact-proto-detail');
          if (!detailEl) {
            detailEl = document.createElement('p');
            detailEl.className = 'reg-contact-proto-detail text-mono is-smaller';
            detailEl.style.marginTop = '0.75rem';
            detailEl.style.maxWidth = '38ch';
            const wrapper = successBlock.querySelector('.contact_success_wrapper') || successBlock;
            wrapper.appendChild(detailEl);
          }
          detailEl.textContent =
            'No message was transmitted. This contact drawer is a UI prototype with no backend delivery endpoint. Use the REGULENS Navigator for FSSAI evaluation and escalation.';
          formBlock.style.display = 'none';
          successBlock.classList.add('is-visible');
        }
      } catch (_err) {
        isSubmitting = false;
        if (submitBtn) submitBtn.disabled = false;
      }
    });
  }
}

/* ==========================================================================
   6. LIVE WORLD CLOCKS (TIMEZONE TICKER)
   ========================================================================== */

function initLiveClocks() {
  const clocks = [
    { id: 'timeSwitch1', tz: 'Asia/Kolkata' },
    { id: 'timeSwitch2', tz: 'Asia/Kolkata' },
    { id: 'timeSwitch3', tz: 'Asia/Kolkata' },
    { id: 'timeSwitch4', tz: 'Asia/Kolkata' },
    { id: 'timeSwitch5', tz: 'Asia/Kolkata' }
  ];

  function updateTimes() {
    const now = new Date();
    clocks.forEach(c => {
      const el = document.getElementById(c.id);
      if (el) {
        try {
          const timeStr = now.toLocaleTimeString('en-US', {
            timeZone: c.tz,
            hour: 'numeric',
            minute: '2-digit',
            hour12: true
          });
          el.textContent = timeStr;
        } catch (e) {
          el.textContent = '12:00 PM';
        }
      }
    });
  }

  updateTimes();
  setInterval(updateTimes, 1000);
}

/* ==========================================================================
   7. HERO INTERACTIONS (LANG TOGGLE & CAPSULE PARALLAX)
   ========================================================================== */

function initHeroInteractions() {
  const langSwitch = document.getElementById('heroLangSwitch');
  const enTitle = document.getElementById('heroTitleEn');
  const frTitle = document.getElementById('heroTitleFr');
  const capsule = document.getElementById('heroCapsule');

  if (langSwitch && enTitle && frTitle) {
    let isFrench = false;
    langSwitch.addEventListener('click', () => {
      isFrench = !isFrench;
      if (isFrench) {
        enTitle.style.display = 'none';
        frTitle.style.display = 'block';
        langSwitch.querySelector('.text-mono').textContent = 'English / EN';
      } else {
        enTitle.style.display = 'block';
        frTitle.style.display = 'none';
        langSwitch.querySelector('.text-mono').textContent = 'Français / FR';
      }
    });
  }

  // Mouse Parallax on Capsule
  const heroSection = document.getElementById('hero-section');
  if (heroSection && capsule) {
    let targetX = 0;
    let targetY = 0;
    let currentX = 0;
    let currentY = 0;

    heroSection.addEventListener('mousemove', (e) => {
      const rect = heroSection.getBoundingClientRect();
      const relX = (e.clientX - rect.left) / rect.width - 0.5;
      const relY = (e.clientY - rect.top) / rect.height - 0.5;
      targetX = relX * 60;
      targetY = relY * 50;
    });

    function updateCapsule() {
      currentX += (targetX - currentX) * 0.1;
      currentY += (targetY - currentY) * 0.1;
      capsule.style.transform = `translate(${currentX}px, ${currentY}px)`;
      requestAnimationFrame(updateCapsule);
    }
    requestAnimationFrame(updateCapsule);
  }
}

/* ==========================================================================
   8. INTRO STATEMENT HOVER MEDIA POPUPS
   ========================================================================== */

function initIntroHoverMedia() {
  const popup = document.getElementById('hoverMediaPopup');
  const popupImg = document.getElementById('hoverMediaImg');
  const triggers = document.querySelectorAll('.home_intro_hover');

  if (!popup || !popupImg || !triggers.length) return;

  const images = {
    detail: ['assets/visuals/evidence-verification.svg'],
    playground: ['assets/visuals/regulatory-compliance.svg']
  };

  let cycleInterval;

  triggers.forEach(trigger => {
    const type = trigger.dataset.type || 'detail';
    trigger.addEventListener('mouseenter', (e) => {
      const list = images[type] || images.detail;
      let idx = 0;
      popupImg.src = list[0];
      popup.classList.add('is-active');

      cycleInterval = setInterval(() => {
        idx = (idx + 1) % list.length;
        popupImg.src = list[idx];
      }, 400);
    });

    trigger.addEventListener('mousemove', (e) => {
      popup.style.left = `${e.clientX + 20}px`;
      popup.style.top = `${e.clientY - 80}px`;
    });

    trigger.addEventListener('mouseleave', () => {
      popup.classList.remove('is-active');
      clearInterval(cycleInterval);
    });
  });
}

/* ==========================================================================
   9. SCROLL REVEAL ANIMATIONS
   ========================================================================== */

function initScrollAnimations() {
  const elements = document.querySelectorAll('.line-appear, .simple-appear, .grow-appear, .heading-appear');

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0) scale(1)';
        entry.target.style.transition = 'opacity 0.8s cubic-bezier(0.16, 1, 0.3, 1), transform 0.8s cubic-bezier(0.16, 1, 0.3, 1)';
        observer.unobserve(entry.target);
      }
    });
  }, {
    threshold: 0.15,
    rootMargin: '0px 0px -50px 0px'
  });

  elements.forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(30px)';
    observer.observe(el);
  });
}
