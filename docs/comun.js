/* Común a todas las páginas: idioma, textos alternativos, visores y lupa. */
(() => {
  const html = document.documentElement;

  function ponerIdioma(lang) {
    html.lang = lang;
    html.dataset.lang = lang;
    document.querySelectorAll("[data-set-lang]").forEach(b =>
      b.setAttribute("aria-pressed", String(b.dataset.setLang === lang)));
    document.querySelectorAll("[data-alt-es]").forEach(el => {
      const texto = el.dataset[lang === "es" ? "altEs" : "altEn"];
      if (el.tagName === "IMG") el.alt = texto; else el.setAttribute("aria-label", texto);
    });
    try { localStorage.setItem("qrplus-lang", lang); } catch (e) {}
    document.dispatchEvent(new CustomEvent("idioma", { detail: lang }));
  }
  window.qrplusIdioma = () => html.dataset.lang;

  document.querySelectorAll("[data-set-lang]").forEach(b =>
    b.addEventListener("click", () => ponerIdioma(b.dataset.setLang)));

  /* Visor: cada botón cambia la imagen, su texto alternativo y la nota. */
  document.querySelectorAll(".visor").forEach(visor => {
    const img = visor.querySelector("img");
    const nota = visor.querySelector(".nota");
    const botones = visor.querySelectorAll(".vistas button");
    const lupa = visor.querySelector(".lupa");
    function elegir(b) {
      botones.forEach(x => x.setAttribute("aria-pressed", String(x === b)));
      img.src = b.dataset.src;
      img.dataset.altEs = b.dataset.altEs;
      img.dataset.altEn = b.dataset.altEn;
      const lang = html.dataset.lang || "es";
      img.alt = b.dataset[lang === "es" ? "altEs" : "altEn"];
      if (nota) nota.innerHTML = b.querySelector("template." + lang).innerHTML;
      if (lupa) lupa.style.backgroundImage = `url(${b.dataset.src})`;
    }
    botones.forEach(b => b.addEventListener("click", () => elegir(b)));
    document.addEventListener("idioma", () => {
      const activo = visor.querySelector('.vistas button[aria-pressed="true"]');
      if (activo) elegir(activo);
    });

    if (lupa) {
      const zoom = 4;
      const marco = visor.querySelector(".marco-visor");
      marco.addEventListener("pointermove", e => {
        const r = img.getBoundingClientRect();
        const x = e.clientX - r.left, y = e.clientY - r.top;
        lupa.style.left = x + "px";
        lupa.style.top = y + "px";
        lupa.style.backgroundSize = `${r.width * zoom}px ${r.height * zoom}px`;
        const l = lupa.offsetWidth / 2;
        lupa.style.backgroundPosition = `${-(x * zoom - l)}px ${-(y * zoom - l)}px`;
      });
    }
  });

  let inicial = "";
  try { inicial = localStorage.getItem("qrplus-lang") || ""; } catch (e) {}
  if (!inicial) inicial = (navigator.language || "es").toLowerCase().startsWith("es") ? "es" : "en";
  /* Tras cargar el script propio de cada página, que escucha el evento "idioma". */
  addEventListener("DOMContentLoaded", () => ponerIdioma(inicial));
})();
