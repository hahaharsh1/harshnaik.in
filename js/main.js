/* ==========================================================================
   Page interactions
   Each feature is its own small function, switched on at the bottom of
   this file. To turn one off, comment out its line there.
   ========================================================================== */

/** Words that the "I build ..." line types out, in order. */
const TYPEWRITER_WORDS = [
  "Rust microservices",
  "Angular front ends",
  "search with Elasticsearch",
  "secure auth with OAuth2 and MFA",
  "faster delivery with agentic AI",
];

/** Message shown when someone types "coffee" anywhere on the page. */
const EASTER_EGG_WORD = "coffee";
const EASTER_EGG_MESSAGE = "Coffee detected. Harsh approves.";

const CONFETTI_COLOURS = ["#FF6B6B", "#2F6BFF", "#10B981", "#F59E0B", "#A855F7"];

// Respect visitors who turned off animations in their system settings
const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// Small helpers
const $  = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const easeOutCubic = (t) => 1 - Math.pow(1 - t, 3);


/* Toast: small pop-up message at the bottom ------------------------------- */
function showToast(message) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.classList.add("is-showing");
  clearTimeout(toast.hideTimer);
  toast.hideTimer = setTimeout(() => toast.classList.remove("is-showing"), 2400);
}


/* Scroll progress bar + highlight the nav link of the current section ----- */
function setupScrollProgress() {
  const bar = $("#scroll-progress");
  const navLinks = $$(".nav-links a[href^='#']");

  function update() {
    const doc = document.documentElement;
    const progress = doc.scrollTop / Math.max(1, doc.scrollHeight - doc.clientHeight);
    bar.style.transform = `scaleX(${progress})`;

    let current = null;
    navLinks.forEach((link) => {
      const section = $(link.getAttribute("href"));
      if (section && section.getBoundingClientRect().top < 140) current = link;
    });
    navLinks.forEach((link) => link.classList.toggle("is-active", link === current));
  }

  window.addEventListener("scroll", update, { passive: true });
  update();
}


/* Typewriter: "I build ..." ---------------------------------------------- */
function setupTypewriter() {
  const target = $("#typed");
  if (prefersReducedMotion) return; // keep the first phrase, no animation

  let wordIndex = 0;
  let letterCount = TYPEWRITER_WORDS[0].length; // first word is already on screen
  let deleting = true;

  function tick() {
    const word = TYPEWRITER_WORDS[wordIndex];
    target.textContent = word.slice(0, letterCount);

    if (!deleting && letterCount < word.length) {
      letterCount++;
      setTimeout(tick, 55);             // typing speed
    } else if (!deleting) {
      deleting = true;
      setTimeout(tick, 1800);           // pause on the full word
    } else if (letterCount > 0) {
      letterCount--;
      setTimeout(tick, 28);             // deleting speed
    } else {
      deleting = false;
      wordIndex = (wordIndex + 1) % TYPEWRITER_WORDS.length;
      setTimeout(tick, 300);            // pause before the next word
    }
  }

  setTimeout(tick, 1800);
}


/* Photo tilts slightly towards the mouse ---------------------------------- */
function setupPhotoTilt() {
  const photo = $("#photo");
  if (prefersReducedMotion) return;

  photo.addEventListener("pointermove", (event) => {
    const box = photo.getBoundingClientRect();
    const x = (event.clientX - box.left) / box.width - 0.5;
    const y = (event.clientY - box.top) / box.height - 0.5;
    photo.style.transform = `perspective(900px) rotateX(${-y * 8}deg) rotateY(${x * 10}deg)`;
  });
  photo.addEventListener("pointerleave", () => {
    photo.style.transform = "";
  });
}


/* Numbers that count up from 0 ------------------------------------------- */
function countUp(element) {
  const target = Number(element.dataset.count);
  const duration = prefersReducedMotion ? 0 : 1200;
  const start = performance.now();

  function frame(now) {
    const progress = duration ? Math.min(1, (now - start) / duration) : 1;
    element.textContent = Math.round(target * easeOutCubic(progress));
    if (progress < 1) requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

function animateCgpa() {
  const box = $(".cgpa");
  const number = $("#cgpa-number");
  const cgpa = Number(box.dataset.cgpa);
  box.style.setProperty("--fill", `${cgpa * 10}%`);

  const duration = prefersReducedMotion ? 0 : 1600;
  const start = performance.now();
  function frame(now) {
    const progress = duration ? Math.min(1, (now - start) / duration) : 1;
    number.textContent = (cgpa * easeOutCubic(progress)).toFixed(2);
    if (progress < 1) requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}


/* Fade sections in as they scroll into view ------------------------------- */
function setupScrollReveal() {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      const element = entry.target;
      element.classList.add("is-visible");
      observer.unobserve(element);

      $$("[data-count]", element).forEach(countUp);
      if (element.id === "education") animateCgpa();
    });
  }, { threshold: 0.12 });

  $$(".reveal").forEach((element) => observer.observe(element));
}


/* Experience: filter tabs + skill pills ---------------------------------- */
function setupExperienceFilters() {
  const cards = $$(".highlight");
  const tabs = $$(".tabs button");
  const pills = $$(".pill");
  const note = $("#skill-note");

  function selectTab(tabToSelect) {
    tabs.forEach((tab) => tab.setAttribute("aria-selected", String(tab === tabToSelect)));
  }

  function clearSkillHighlight() {
    pills.forEach((pill) => pill.classList.remove("is-selected"));
    cards.forEach((card) => card.classList.remove("is-dimmed", "is-matched"));
    note.hidden = true;
  }

  // Tabs: show only cards in that category
  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      clearSkillHighlight();
      selectTab(tab);
      const filter = tab.dataset.filter;
      cards.forEach((card) => {
        const categories = card.dataset.category.split(" ");
        card.classList.toggle("is-hidden", filter !== "all" && !categories.includes(filter));
      });
    });
  });

  // Skill pills: highlight cards that use the skill, dim the rest
  pills.forEach((pill) => {
    pill.addEventListener("click", () => {
      const skill = pill.textContent.trim();
      const wasSelected = pill.classList.contains("is-selected");

      clearSkillHighlight();
      selectTab(tabs[0]);
      cards.forEach((card) => card.classList.remove("is-hidden"));
      if (wasSelected) return; // second tap clears it

      pill.classList.add("is-selected");
      let matches = 0;
      cards.forEach((card) => {
        const usesSkill = card.dataset.skills.split("|").includes(skill);
        card.classList.toggle("is-matched", usesSkill);
        card.classList.toggle("is-dimmed", !usesSkill);
        if (usesSkill) matches++;
      });

      note.hidden = false;
      note.textContent = matches
        ? `${skill}: used in ${matches} highlight${matches > 1 ? "s" : ""} below. Tap the skill again to clear.`
        : `${skill} is in Harsh's toolkit, outside these highlights. Ask the chat about it.`;

      $("#experience").scrollIntoView({ behavior: prefersReducedMotion ? "auto" : "smooth" });
    });
  });
}


/* Trophy confetti --------------------------------------------------------- */
function setupConfetti() {
  $("#trophy").addEventListener("click", (event) => {
    showToast("Hackathon champion, Global Fintech Fest 2023");
    if (prefersReducedMotion) return;

    const box = event.currentTarget.getBoundingClientRect();
    const originX = box.left + box.width / 2;
    const originY = box.top + box.height / 2;

    for (let i = 0; i < 80; i++) {
      const piece = document.createElement("span");
      piece.className = "confetti";
      piece.style.background = CONFETTI_COLOURS[i % CONFETTI_COLOURS.length];
      piece.style.left = originX + "px";
      piece.style.top = originY + "px";
      document.body.appendChild(piece);

      const angle = Math.random() * Math.PI * 2;
      const distance = 160 + Math.random() * 260;
      const dx = Math.cos(angle) * distance;
      const dy = Math.sin(angle) * distance + 260; // gravity pulls it down

      piece.animate(
        [
          { transform: "translate(0, 0) rotate(0)", opacity: 1 },
          { transform: `translate(${dx}px, ${dy}px) rotate(${720 * Math.random()}deg)`, opacity: 0 },
        ],
        { duration: 1400 + Math.random() * 600, easing: "cubic-bezier(.2, .7, .4, 1)" }
      ).onfinish = () => piece.remove();
    }
  });
}


/* Copy email button ------------------------------------------------------- */
function setupCopyEmail() {
  const button = $("#copy-email");
  button.addEventListener("click", async () => {
    const email = button.dataset.email;
    try {
      await navigator.clipboard.writeText(email);
      showToast("Email copied. Say hi!");
    } catch {
      showToast(email); // clipboard blocked: just show it
    }
  });
}


/* Easter egg: type a secret word anywhere --------------------------------- */
function setupEasterEgg() {
  let typed = "";
  document.addEventListener("keydown", (event) => {
    if (/INPUT|TEXTAREA/.test(document.activeElement.tagName)) return;
    typed = (typed + event.key).slice(-EASTER_EGG_WORD.length).toLowerCase();
    if (typed === EASTER_EGG_WORD) showToast(EASTER_EGG_MESSAGE);
  });
}


/* Switch everything on ---------------------------------------------------- */
setupScrollProgress();
setupTypewriter();
setupPhotoTilt();
setupScrollReveal();
setupExperienceFilters();
setupConfetti();
setupCopyEmail();
setupEasterEgg();
