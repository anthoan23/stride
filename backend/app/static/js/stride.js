/* Stride — animaciones y funciones del sitio */

(function () {
  "use strict";

  // ── 1. Guardados (localStorage) ────────────────────────────────────────
  const CLAVE = "stride_guardados";

  const leerGuardados = () => {
    try { return JSON.parse(localStorage.getItem(CLAVE)) || []; }
    catch { return []; }
  };

  const escribirGuardados = (ids) => localStorage.setItem(CLAVE, JSON.stringify(ids));

  const estaGuardado = (id) => leerGuardados().includes(Number(id));

  function alternarGuardado(id, botones) {
    const guardados = leerGuardados();
    const indice = guardados.indexOf(Number(id));
    if (indice >= 0) { guardados.splice(indice, 1); }
    else { guardados.push(Number(id)); }
    escribirGuardados(guardados);
    botones.forEach((b) => pintarCorazon(b, indice < 0));
    actualizarContador();
    if (document.body.dataset.pagina === "guardados") {
      // En la página de guardados: retira la tarjeta con animación
      const articulo = document.querySelector(`article[data-producto-id="${id}"]`);
      if (articulo) {
        articulo.style.transition = "opacity .35s, transform .35s";
        articulo.style.opacity = "0";
        articulo.style.transform = "scale(.96)";
        setTimeout(() => window.location.reload(), 360);
      }
    }
  }

  function pintarCorazon(boton, activo) {
    const icono = boton.querySelector(".heart-icon") || boton;
    if (activo) {
      icono.classList.add("heart-activo");
      const texto = boton.querySelector(".heart-texto");
      if (texto) texto.textContent = "Guardado";
    } else {
      icono.classList.remove("heart-activo");
      const texto = boton.querySelector(".heart-texto");
      if (texto) texto.textContent = "Guardar";
    }
  }

  function actualizarContador() {
    const contador = document.getElementById("contador-guardados");
    if (contador) {
      const n = leerGuardados().length;
      contador.textContent = n > 0 ? `favorite ${n}` : "favorite";
    }
  }

  document.addEventListener("click", (e) => {
    const boton = e.target.closest(".heart-btn");
    if (!boton) return;
    e.preventDefault();
    e.stopPropagation();
    alternarGuardado(boton.dataset.id, [boton]);
  });

  // ── 2. Tabs del panel de búsqueda (texto / foto) ──────────────────────
  const tabTexto = document.getElementById("tab-texto");
  const tabFoto = document.getElementById("tab-foto");
  const panelTexto = document.getElementById("panel-texto");
  const panelFoto = document.getElementById("panel-foto");

  function activarTab(que) {
    if (!tabTexto || !tabFoto) return;
    const texto = que === "texto";
    tabTexto.classList.toggle("text-on-surface", texto);
    tabTexto.classList.toggle("border-primary-container", texto);
    tabTexto.classList.toggle("font-semibold", texto);
    tabTexto.classList.toggle("text-on-surface-variant", !texto);
    tabTexto.classList.toggle("border-transparent", !texto);
    tabFoto.classList.toggle("text-on-surface", !texto);
    tabFoto.classList.toggle("border-primary-container", !texto);
    tabFoto.classList.toggle("font-semibold", !texto);
    tabFoto.classList.toggle("text-on-surface-variant", texto);
    tabFoto.classList.toggle("border-transparent", texto);
    if (panelTexto) panelTexto.classList.toggle("hidden", !texto);
    if (panelFoto) panelFoto.classList.toggle("hidden", texto);
  }

  if (tabTexto && tabFoto) {
    tabTexto.addEventListener("click", () => activarTab("texto"));
    tabFoto.addEventListener("click", () => activarTab("foto"));
  }

  // ── 3. Sugerencias rápidas ────────────────────────────────────────────
  document.querySelectorAll(".quick-query").forEach((boton) => {
    boton.addEventListener("click", () => {
      const entrada = document.getElementById("search-input");
      if (entrada) {
        entrada.value = boton.dataset.query;
        entrada.closest("form").submit();
      }
    });
  });

  // ── 4. Búsqueda por foto: vista previa + aviso honesto ────────────────
  const inputFoto = document.getElementById("input-foto");
  const notaFoto = document.getElementById("nota-foto");
  if (inputFoto && notaFoto) {
    inputFoto.addEventListener("change", () => {
      if (inputFoto.files.length > 0) notaFoto.classList.remove("hidden");
    });
  }

  // ── 5. Aparición al hacer scroll ──────────────────────────────────────
  const revelar = () => {
    document.querySelectorAll(".reveal:not(.visible)").forEach((el) => {
      const caja = el.getBoundingClientRect();
      if (caja.top < window.innerHeight - 60) el.classList.add("visible");
    });
  };
  window.addEventListener("scroll", revelar, { passive: true });
  window.addEventListener("load", revelar);
  revelar();

  // ── 6. Fundido de fotos al cargar ─────────────────────────────────────
  const prepararFotos = () => {
    document.querySelectorAll(".foto-tarjeta").forEach((img) => {
      if (img.complete) img.classList.add("cargada");
      else {
        img.addEventListener("load", () => img.classList.add("cargada"));
        img.addEventListener("error", () => img.classList.add("cargada"));
      }
    });
  };
  prepararFotos();

  // ── 7. Página de guardados: pinta los pares guardados ─────────────────
  const contenedorGuardados = document.getElementById("grid-guardados");
  if (contenedorGuardados) {
    const ids = leerGuardados();
    const vacio = document.getElementById("guardados-vacio");
    if (ids.length === 0) {
      vacio.classList.remove("hidden");
    } else {
      Promise.all(
        ids.map((id) => fetch(`/api/producto/${id}`).then((r) => (r.ok ? r.json() : null)).catch(() => null))
      ).then((resultados) => {
        resultados.filter(Boolean).forEach((p) => {
          const articulo = document.createElement("article");
          articulo.className = "group bg-surface-container-lowest border border-outline-variant/60 rounded-xl overflow-hidden flex flex-col hover:border-outline transition-colors reveal visible";
          articulo.dataset.productoId = p.id;
          articulo.innerHTML = `
            <a class="relative aspect-square bg-surface-container-lowest p-6 border-b border-outline-variant/40 block"
               href="/producto/${p.id}">
              ${p.imagen ? `<img alt="${p.nombre}" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" src="/imagen/${p.imagen}"/>` : ""}
            </a>
            <div class="p-5 flex-1 flex flex-col justify-between">
              <div>
                <span class="font-label-sm text-[10px] uppercase tracking-[0.14em] text-on-surface-variant block mb-1">${p.marca}</span>
                <h3 class="font-headline-sm text-[18px] leading-[24px] text-on-surface mb-1">${p.nombre}</h3>
                ${p.colorway ? `<p class="font-body-sm text-[12px] text-on-surface-variant">${p.colorway}</p>` : ""}
              </div>
              <div class="mt-4 pt-3 border-t border-outline-variant/30 flex items-baseline justify-between">
                <span class="font-headline-sm text-[16px] text-on-surface">${Number(p.precio).toFixed(2)} €</span>
                <button type="button" title="Quitar de guardados"
                        class="material-symbols-outlined text-[20px] text-primary heart-activo heart-btn" data-id="${p.id}">favorite</button>
              </div>
            </div>`;
          contenedorGuardados.append(articulo);
        });
        prepararFotos();
      });
    }
  }

  actualizarContador();
})();
