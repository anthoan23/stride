/* ==========================================================================
   Stride — index.js
   Interacciones y animaciones del front servido por el backend.
   El catálogo se alimenta de GET /api/catalogo (fetch nativo, sin
   librerías). Todo lo demás es maqueta visual.
   ========================================================================== */

(() => {
  "use strict";

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const esCO = new Intl.NumberFormat("es-CO");

  /* ------------------- tabs del buscador (texto / foto) ------------------- */
  function initTabs() {
    const tabTexto = document.getElementById("tab-texto");
    const tabFoto = document.getElementById("tab-foto");
    const panelTexto = document.getElementById("panel-texto");
    const panelFoto = document.getElementById("panel-foto");
    if (!tabTexto || !tabFoto || !panelTexto || !panelFoto) return;

    const activar = (activo, inactivo, panelActivo, panelInactivo) => {
      activo.classList.add("text-on-surface", "font-semibold", "border-primary-container");
      activo.classList.remove("text-on-surface-variant", "border-transparent");
      inactivo.classList.remove("text-on-surface", "font-semibold", "border-primary-container");
      inactivo.classList.add("text-on-surface-variant", "border-transparent");
      panelActivo.classList.remove("hidden");
      panelInactivo.classList.add("hidden");
    };

    tabTexto.addEventListener("click", () => activar(tabTexto, tabFoto, panelTexto, panelFoto));
    tabFoto.addEventListener("click", () => activar(tabFoto, tabTexto, panelFoto, panelTexto));
  }

  /* --------------------- sugerencias del buscador ------------------------- */
  function initQuickQueries() {
    const searchInput = document.getElementById("search-input");
    const tabTexto = document.getElementById("tab-texto");
    $$(".quick-query").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (tabTexto) tabTexto.click();
        if (searchInput) {
          searchInput.value = btn.dataset.query;
          searchInput.focus();
        }
      });
    });
  }

  /* ------------------- placeholder rotativo (typing) ---------------------- */
  function initRotatingPlaceholder() {
    const input = document.getElementById("search-input");
    if (!input || reduceMotion) return;

    const words = ["botas negras", "sneakers blancas", "mocasines de cuero", "sandalias beige"];
    const base = "Busca por modelo, marca o estilo...";
    let wordIndex = 0;
    let charIndex = 0;
    let deleting = false;
    let timer = 0;

    const idle = () => document.activeElement !== input && input.value === "";

    const tick = () => {
      const word = words[wordIndex];
      charIndex += deleting ? -1 : 1;
      input.placeholder = deleting || charIndex > 0 ? `Busca ${word.slice(0, charIndex)}...` : base;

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
        input.placeholder = base;
        timer = window.setTimeout(tick, 900);
      }
    };

    timer = window.setTimeout(tick, 900);
    window.addEventListener("pagehide", () => window.clearTimeout(timer));
  }

  /* ---------------- catálogo desde el backend (/api/catalogo) ------------- */

  const ETIQUETAS = {
    colores: {
      black: "Negro", white: "Blanco", brown: "Marrón", beige: "Beige",
      grey: "Gris", red: "Rojo", pink: "Rosa", green: "Verde",
      blue: "Azul", silver: "Plata", yellow: "Amarillo", purple: "Morado",
      orange: "Naranja", other: "Multicolor",
    },
    materiales: {
      leather: "Cuero", suede: "Gamuza", mesh: "Malla", synthetic: "Sintético",
      canvas: "Lona", knit: "Punto", textile: "Textil", rubber: "Goma",
      unknown: "No especificado",
    },
  };

  /* Tarjeta idéntica al diseño de Stitch (Selección Stride). */
  function cardHTML(producto, badge) {
    const color = ETIQUETAS.colores[producto.color] || producto.color;
    const material = ETIQUETAS.materiales[producto.material] || producto.material;
    const badgeHTML = badge
      ? `<span class="absolute top-4 left-4 bg-tertiary-fixed text-on-tertiary-fixed font-label-sm text-label-sm px-2.5 py-0.5 rounded-lg">${badge}</span>`
      : "";
    return `
      <article class="group bg-surface-container-lowest border border-outline-variant/60 rounded-xl overflow-hidden flex flex-col hover:border-outline transition-colors">
        <div class="relative aspect-square bg-surface-container-lowest p-8 border-b border-outline-variant/40">
          ${badgeHTML}
          <img alt="${producto.brand} ${producto.name}" class="w-full h-full object-contain group-hover:scale-105 transition-transform duration-300" src="${producto.image_url}">
        </div>
        <div class="p-5 flex-1 flex flex-col justify-between">
          <div>
            <span class="font-label-sm text-[10px] uppercase tracking-[0.14em] text-on-surface-variant block mb-1">${producto.brand}</span>
            <h3 class="font-headline-sm text-[18px] leading-[24px] text-on-surface mb-1">${producto.name}</h3>
            <p class="font-body-sm text-[12px] text-on-surface-variant">${color} · ${material}</p>
          </div>
          <div class="mt-4 pt-3 border-t border-outline-variant/30 flex items-baseline justify-between">
            <span class="font-headline-sm text-[16px] text-on-surface">$${Number(producto.price_demo).toFixed(2)}</span>
            <span class="font-label-sm text-[10px] text-outline">Precio demo</span>
          </div>
        </div>
      </article>`;
  }

  function initCatalogo() {
    const grid = document.querySelector("[data-catalogo-grid]");
    if (!grid) return;

    const endpoint = grid.dataset.endpoint || "/api/catalogo";
    const totalNode = document.querySelector("[data-catalogo-total]");
    const errorNode = document.querySelector("[data-catalogo-error]");
    const retryNode = document.querySelector("[data-catalogo-retry]");
    const skeletons = Array.from(grid.children);

    async function cargar() {
      if (errorNode) errorNode.classList.add("hidden");
      grid.innerHTML = skeletons.map((nodo) => nodo.outerHTML).join("");

      try {
        const resp = await fetch(endpoint);
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const data = await resp.json();

        if (totalNode) totalNode.textContent = esCO.format(data.total);

        grid.innerHTML = data.productos
          .map((producto, index) => cardHTML(producto, index === 0 ? "Nuevo" : null))
          .join("");

        /* Entrada en cascada de las tarjetas (animación). */
        if (!reduceMotion) {
          $$("article", grid).forEach((card, index) => {
            card.style.opacity = "0";
            card.style.transform = "translateY(14px)";
            card.style.transition = "opacity 0.5s ease, transform 0.5s ease";
            card.style.transitionDelay = `${Math.min(index * 40, 400)}ms`;
            window.requestAnimationFrame(() => {
              card.style.opacity = "1";
              card.style.transform = "translateY(0)";
            });
          });
        }
      } catch (error) {
        grid.innerHTML = "";
        if (errorNode) errorNode.classList.remove("hidden");
      }
    }

    if (retryNode) retryNode.addEventListener("click", cargar);
    cargar();
  }

  /* ------------------------------------------------------------------ init */
  document.addEventListener("DOMContentLoaded", () => {
    initTabs();
    initQuickQueries();
    initRotatingPlaceholder();
    initCatalogo();
  });
})();
