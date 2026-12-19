/* ==========================================================================
   Stride — index.js
   Interacciones y animaciones del front servido por el backend.
   El catálogo se alimenta de GET /api/catalogo (fetch nativo, sin
   librerías) y el buscador por texto de POST /buscar (búsqueda
   híbrida en Qdrant). La búsqueda por foto sigue en maqueta.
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
  /* Las sugerencias rellenan el input; si el formulario trae
     data-submit-on-quick (vista de búsqueda), además lo envían: un
     clic sobre una sugerencia ejecuta la búsqueda directamente. */
  function initQuickQueries() {
    const searchInput = document.getElementById("search-input");
    const tabTexto = document.getElementById("tab-texto");
    $$(".quick-query").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (tabTexto) tabTexto.click();
        if (searchInput) {
          searchInput.value = btn.dataset.query;
          searchInput.focus();
          const form = searchInput.closest("form");
          if (form && form.hasAttribute("data-submit-on-quick")) {
            form.requestSubmit();
          }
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
      <article data-producto="${producto.id}" class="group cursor-pointer bg-surface-container-lowest border border-outline-variant/60 rounded-xl overflow-hidden flex flex-col hover:border-outline transition-colors">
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

  /* ---------------- paginación compartida (look del diseño) -------------- */

  function paginasVisibles(page, pages) {
    const candidatos = new Set([1, pages, page - 1, page, page + 1]);
    const lista = [...candidatos].filter((n) => n >= 1 && n <= pages).sort((a, b) => a - b);
    const salida = [];
    let previa = 0;
    for (const numero of lista) {
      if (numero - previa > 1) salida.push("…");
      salida.push(numero);
      previa = numero;
    }
    return salida;
  }

  /* Pinta ‹ 1 … 4 5 6 … n › en el contenedor y avisa con onSelect(n). */
  function renderPaginacion(container, page, pages, onSelect) {
    if (!container) return;
    if (!pages || pages <= 1) {
      container.hidden = true;
      return;
    }

    const clases = "inline-flex min-w-[40px] h-10 items-center justify-center rounded-lg border px-3 font-label-sm text-label-sm transition-colors";
    const inactivo = `${clases} border-outline-variant/60 bg-surface-container-lowest text-on-surface-variant hover:border-primary-container hover:text-primary`;
    const activa = `${clases} border-primary-container bg-primary-container text-white font-semibold`;
    const puntitos = "inline-flex min-w-[24px] items-center justify-center font-label-sm text-label-sm text-outline";

    const html = [];
    html.push(
      `<button type="button" data-ir="${page - 1}" aria-label="Página anterior" class="${inactivo} ${page <= 1 ? "opacity-40 cursor-not-allowed pointer-events-none" : ""}">` +
      `<span class="material-symbols-outlined text-[18px]">chevron_left</span></button>`,
    );
    for (const item of paginasVisibles(page, pages)) {
      if (item === "…") {
        html.push(`<span class="${puntitos}" aria-hidden="true">…</span>`);
        continue;
      }
      const actual = item === page;
      html.push(
        `<button type="button" data-ir="${item}" ${actual ? 'aria-current="page"' : ""} ` +
        `class="${actual ? activa : inactivo}">${item}</button>`,
      );
    }
    html.push(
      `<button type="button" data-ir="${page + 1}" aria-label="Página siguiente" class="${inactivo} ${page >= pages ? "opacity-40 cursor-not-allowed pointer-events-none" : ""}">` +
      `<span class="material-symbols-outlined text-[18px]">chevron_right</span></button>`,
    );

    container.innerHTML = html.join("");
    container.hidden = false;

    $$("button[data-ir]", container).forEach((btn) => {
      btn.addEventListener("click", () => {
        const destino = Number(btn.dataset.ir);
        if (destino >= 1 && destino <= pages && destino !== page) {
          onSelect(destino);
        }
      });
    });
  }

  function initCatalogo() {
    const grid = document.querySelector("[data-catalogo-grid]");
    if (!grid) return;

    const endpoint = grid.dataset.endpoint || "/api/catalogo";
    const totalNode = document.querySelector("[data-catalogo-total]");
    const paginacion = document.querySelector("[data-catalogo-paginacion]");
    const errorNode = document.querySelector("[data-catalogo-error]");
    const retryNode = document.querySelector("[data-catalogo-retry]");
    const skeletons = Array.from(grid.children);
    let pageActual = 1;

    async function cargar(page = 1) {
      pageActual = page;
      if (errorNode) errorNode.classList.add("hidden");
      grid.innerHTML = skeletons.map((nodo) => nodo.outerHTML).join("");

      try {
        const resp = await fetch(`${endpoint}?page=${page}`);
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const data = await resp.json();

        /* El total general se suma en el front a partir de los totales
           por categoría que entrega el backend. */
        if (data.totales) {
          const suma = Object.values(data.totales).reduce((a, b) => a + b, 0);
          if (totalNode) totalNode.textContent = esCO.format(suma);
          $$("[data-categoria-count]").forEach((nodo) => {
            const valor = data.totales[nodo.dataset.categoriaCount];
            if (valor !== undefined) nodo.textContent = `(${esCO.format(valor)})`;
          });
        }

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

        renderPaginacion(paginacion, data.page, data.pages, (destino) => {
          cargar(destino);
          const seccion = document.getElementById("seleccion");
          if (seccion && !reduceMotion) {
            seccion.scrollIntoView({ behavior: "smooth", block: "start" });
          }
        });
      } catch (error) {
        grid.innerHTML = "";
        if (paginacion) paginacion.hidden = true;
        if (errorNode) errorNode.classList.remove("hidden");
      }
    }

    if (retryNode) retryNode.addEventListener("click", () => cargar(pageActual));
    cargar(1);
  }

  /* ---------- navegación por categoría (POST JSON, sin URL) ------------ */
  /* El POST con body JSON devuelve el HTML de la vista (categoría o
     detalle) y el front reemplaza el body: la URL nunca cambia. */
  async function cargarVista(endpoint, body, fallo) {
    try {
      const resp = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const html = await resp.text();
      const doc = new DOMParser().parseFromString(html, "text/html");
      document.title = doc.title;
      document.body.replaceWith(document.importNode(doc.body, true));
      /* Los <script> que viajan en el HTML nuevo no se ejecutan: el
         navegador los trae inertes al venir de un DOMParser. Re-iniciamos
         a mano para que el body nuevo tenga sus módulos vivos. */
      inicializar();
      window.scrollTo(0, 0);
    } catch (error) {
      console.error(fallo, error);
    }
  }

  function irACategoria(categoria, page = 1) {
    return cargarVista("/categoria", { categoria, page }, "No pudimos cargar la categoría:");
  }

  function irADetalle(id) {
    return cargarVista("/detalle", { id }, "No pudimos cargar el detalle:");
  }

  /* ---------- búsqueda por texto (POST /buscar, sin URL) -------------- */
  /* Igual que categoría y detalle: el POST con body JSON devuelve el
     HTML de la vista de resultados y el front reemplaza el body. La
     consulta viaja al backend, que la convierte en vector CLIP y
     consulta la búsqueda híbrida de Qdrant. */
  function initBuscar() {
    const form = document.getElementById("panel-texto");
    const input = document.getElementById("search-input");
    if (!form || !input) return;

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const query = input.value.trim();
      if (!query) {
        input.focus();
        return;
      }
      await cargarVista("/buscar", { query }, "No pudimos realizar la búsqueda:");
    });
  }

  function initCategoriaNav() {
    /* En el body (no en document): el body se reemplaza al navegar, así
       el listener viejo muere con él y no se acumulan copias. */
    document.body.addEventListener("click", async (event) => {
      const categoriaBtn = event.target.closest("[data-categoria]");
      if (!categoriaBtn) return;
      event.preventDefault();
      const categoria = categoriaBtn.dataset.categoria;
      if (!categoria) return;
      await irACategoria(categoria, 1);
    });
  }

  /* La vista de categoría usa la MISMA paginación del index: el nav
     llega vacío desde Flask (data-page / data-pages) y este módulo lo
     pinta con el mismo render compartido. */
  function initPaginacionCategoria() {
    const paginacion = document.querySelector("[data-paginacion]");
    if (!paginacion || paginacion.dataset.pages === "") return;

    const page = Number(paginacion.dataset.page) || 1;
    const pages = Number(paginacion.dataset.pages) || 1;
    const categoria = document.body.dataset.categoriaActiva;
    if (!categoria) return;

    renderPaginacion(paginacion, page, pages, (destino) => {
      irACategoria(categoria, destino);
    });
  }

  /* Las tarjetas de producto (grid del index, categoría y "Más como
     este" del detalle) abren la ficha con POST /detalle. En el body,
     para que el listener muera con el body al navegar. El enlace
     "Inicio" del breadcrumb recarga (la URL siempre es /). */
  function initProductoNav() {
    document.body.addEventListener("click", async (event) => {
      if (event.target.closest("[data-inicio]")) {
        event.preventDefault();
        location.reload();
        return;
      }
      const card = event.target.closest("[data-producto]");
      if (!card) return;
      event.preventDefault();
      const id = card.dataset.producto;
      if (!id) return;
      await irADetalle(id);
    });
  }

  /* Módulos interactivos de la ficha: modal de demostración y botón
     Guardar (solo en memoria; la vista de guardados es otra pantalla). */
  const guardados = new Set();

  function initDetalle() {
    const modal = document.getElementById("demoModal");
    const availabilityBtn = document.getElementById("availabilityBtn");
    if (!modal || !availabilityBtn) return;

    const abrirModal = () => {
      modal.classList.remove("hidden");
      modal.classList.add("flex");
    };
    const cerrarModal = () => {
      modal.classList.add("hidden");
      modal.classList.remove("flex");
    };

    availabilityBtn.addEventListener("click", abrirModal);
    $("#closeModalBtn").addEventListener("click", cerrarModal);
    $("#confirmModalBtn").addEventListener("click", cerrarModal);
    modal.addEventListener("click", (event) => {
      if (event.target === modal) cerrarModal();
    });

    const saveBtn = document.getElementById("saveBtn");
    const saveIcon = document.getElementById("saveIcon");
    const saveText = document.getElementById("saveText");
    const id = document.body.dataset.productoActivo;
    if (!saveBtn || !saveIcon || !saveText || !id) return;

    const marcar = (guardado) => {
      saveIcon.style.fontVariationSettings = guardado
        ? "'FILL' 1, 'wght' 400, 'GRAD' 0, 'opsz' 20"
        : "'FILL' 0, 'wght' 350, 'GRAD' 0, 'opsz' 20";
      saveBtn.classList.toggle("border-primary", guardado);
      saveBtn.classList.toggle("text-primary", guardado);
      saveText.textContent = guardado ? "Guardado" : "Guardar";
    };

    marcar(guardados.has(id));
    saveBtn.addEventListener("click", () => {
      if (guardados.has(id)) {
        guardados.delete(id);
        marcar(false);
      } else {
        guardados.add(id);
        marcar(true);
      }
    });
  }

  /* Los números que Flask renderiza crudos (data-miles) se pintan con
     formato español aquí: 10162 -> 10.162. Mismo formato que usa el
     index para sus contadores. */
  function initMiles() {
    $$("[data-miles]").forEach((nodo) => {
      const valor = Number(nodo.textContent);
      if (Number.isFinite(valor)) nodo.textContent = esCO.format(valor);
    });
  }

  /* ------------------------------------------------------------------ init */
  function inicializar() {
    initTabs();
    initQuickQueries();
    initRotatingPlaceholder();
    initCatalogo();
    initBuscar();
    initCategoriaNav();
    initProductoNav();
    initPaginacionCategoria();
    initMiles();
    initDetalle();
  }

  document.addEventListener("DOMContentLoaded", inicializar);
})();
