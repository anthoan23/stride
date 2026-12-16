/* ==========================================================================
   Stride — index.js
   Solo animaciones y micro-interacciones de maqueta sobre el HTML que
   sirve el backend. Sin búsqueda, sin datos, sin llamadas de red.
   ========================================================================== */

(() => {
  "use strict";

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ------------------------------------------------ entrada escalonada */
  function initHeroEntrance() {
    const items = $$("[data-animate]");
    if (items.length === 0) return;
    // El CSS hace la transición; el JS solo revela en el orden marcado.
    window.requestAnimationFrame(() => {
      items.forEach((item) => item.classList.add("is-visible"));
    });
  }

  /* ------------------------------------------ reveal al hacer scroll */
  function initScrollReveal() {
    const targets = $$("[data-reveal]");
    if (targets.length === 0) return;

    if (reduceMotion || !("IntersectionObserver" in window)) {
      targets.forEach((el) => el.classList.add("is-visible"));
      return;
    }

    const observer = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      }
    }, { threshold: 0.18 });

    targets.forEach((el) => observer.observe(el));
  }

  /* -------------------------------- parallax sutil de los ornamentos */
  function initParallax() {
    if (reduceMotion) return;
    const layers = $$("[data-parallax]");
    if (layers.length === 0) return;

    let frame = 0;
    let targetX = 0;
    let targetY = 0;

    const apply = () => {
      frame = 0;
      layers.forEach((layer) => {
        const depth = Number(layer.dataset.parallax) || 0;
        const base = layer.classList.contains("hero__arc--big") ? "translateY(-50%) " : "";
        layer.style.transform = `${base}translate3d(${(-targetX * depth).toFixed(1)}px, ${(-targetY * depth).toFixed(1)}px, 0)`;
      });
    };

    window.addEventListener("mousemove", (event) => {
      const x = event.clientX / window.innerWidth - 0.5;
      const y = event.clientY / window.innerHeight - 0.5;
      targetX = x;
      targetY = y;
      if (!frame) frame = window.requestAnimationFrame(apply);
    }, { passive: true });

    window.addEventListener("mouseleave", () => {
      targetX = 0;
      targetY = 0;
      if (!frame) frame = window.requestAnimationFrame(apply);
    });
  }

  /* --------------------------- placeholder rotativo (typing effect) */
  function initRotatingPlaceholder() {
    const input = $("[data-rotating-placeholder]");
    if (!input || reduceMotion) {
      if (input) input.placeholder = "Busca por modelo, marca o estilo...";
      return;
    }

    const words = ["botas negras", "sneakers blancas", "mocasines de cuero", "sandalias beige"];
    let wordIndex = 0;
    let charIndex = 0;
    let deleting = false;
    let timer = 0;

    const idle = () => document.activeElement !== input && input.value === "";

    const tick = () => {
      const word = words[wordIndex];
      if (deleting) {
        charIndex -= 1;
      } else {
        charIndex += 1;
      }
      input.placeholder = "Busca " + word.slice(0, charIndex) + "...";

      let delay = deleting ? 38 : 74;
      if (!deleting && charIndex === word.length) {
        delay = 1600;
        deleting = true;
      } else if (deleting && charIndex === 0) {
        deleting = false;
        wordIndex = (wordIndex + 1) % words.length;
        delay = 420;
      }

      if (idle()) {
        timer = window.setTimeout(tick, delay);
      } else {
        input.placeholder = "Busca por modelo, marca o estilo...";
        timer = window.setTimeout(tick, 900);
      }
    };

    timer = window.setTimeout(tick, 900);
    window.addEventListener("pagehide", () => window.clearTimeout(timer));
  }

  /* ----------------------------- tabs del buscador (solo maqueta) */
  function initSearchTabs() {
    const tabs = $$(".search-tab");
    if (tabs.length === 0) return;

    tabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        const mode = tab.dataset.mode;
        tabs.forEach((other) => {
          const active = other === tab;
          other.classList.toggle("is-active", active);
          other.setAttribute("aria-selected", active ? "true" : "false");
          const panel = document.getElementById(
            other.dataset.mode === "texto" ? "panel-texto" : "panel-foto",
          );
          if (panel) panel.hidden = other.dataset.mode !== mode;
        });
      });
    });
  }

  /* --------------------------------------------------------------- init */
  document.addEventListener("DOMContentLoaded", () => {
    initHeroEntrance();
    initScrollReveal();
    initParallax();
    initRotatingPlaceholder();
    initSearchTabs();
  });
})();
