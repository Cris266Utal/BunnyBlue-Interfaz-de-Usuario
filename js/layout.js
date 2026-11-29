/* Plantilla común HEAD / BODY / FOOT (RIU 1) y modal estándar. */
(function () {
  const MENUS = {
    user:  [["Home", "home-user.html"], ["Pedidos", "pedidos.html"], ["Pedido Ingresado", "pedido-ingresado.html"]],
    admin: [["Home", "home-admin.html"], ["Productos", "productos.html"], ["Procesamiento de Pedido", "procesamiento.html"]]
  };
  const inPages = location.pathname.includes("/pages/");
  const toIndex = inPages ? "../index.html" : "index.html";
  const toPages = inPages ? "" : "pages/";
  const logo = (inPages ? "../" : "") + "assets/logo.png";
  const s = BB.session();
  const active = document.body.dataset.page || "";

  /* Sin sesión el menú solo tiene «Home», que corresponde al inicio de sesión (RIU 1 y 2). */
  function menu(cls) {
    const items = s
      ? MENUS[s.role].map(([label, href]) => [label, toPages + href, href === active])
      : [["Home", toIndex, true]];
    const links = items.map(([label, href, on]) =>
      `<a href="${href}"${on ? ' class="activo" aria-current="page"' : ""}>${label}</a>`).join("");
    return `<nav class="${cls}" aria-label="Menú principal">${links}</nav>`;
  }

  document.getElementById("head").outerHTML =
    `<header class="head"><div class="head-fila">
       <a class="marca" href="${s ? toPages + BB.home(s.role) : toIndex}"><img class="logo" src="${logo}" alt="" width="48" height="48">BunnyBlue</a>
       ${s ? '<button class="btn-salir" id="btn-salir" type="button">Cerrar sesión</button>' : ""}
     </div>${menu("menu")}</header>`;
  document.getElementById("foot").outerHTML =
    `<footer class="foot">${menu("menu-foot")}
       <div class="foot-fila"><span>© 2026 BunnyBlue</span>
       <span class="foot-links"><a href="#servicio" data-info="servicio">Servicio al cliente</a><a href="#empresa" data-info="empresa">Nuestra Empresa</a><a href="#redes" data-info="redes">Redes Sociales</a></span></div></footer>`;
  /* Contenido de ejemplo de los enlaces del pie (datos inventados para el proyecto). */
  const INFO = {
    servicio: { title: "Servicio al cliente", text: "¿Necesitas ayuda con un pedido o con tu cuenta? Nuestro equipo te atiende por estos canales:",
      list: ["Teléfono: 600 123 4567", "Correo: servicio@bunnyblue.cl", "Horario: lunes a viernes, de 9:00 a 18:00 h"] },
    empresa: { title: "Nuestra Empresa", text: "BunnyBlue es una cadena de supermercados con casa matriz en Talca. Este sistema interno permite registrar, revisar y procesar los pedidos de nuestras sucursales.",
      list: ["Fundada en 2026", "Misión: facilitar el trabajo de nuestras sucursales con un sistema interno claro y confiable para registrar, revisar y procesar pedidos", "Valores: cercanía, calidad y transparencia"] },
    redes: { title: "Redes Sociales", text: "Síguenos para conocer ofertas y novedades de BunnyBlue:",
      links: [{ label: "Instagram", href: "https://www.instagram.com/" }, { label: "Facebook", href: "https://www.facebook.com/" }, { label: "YouTube", href: "https://www.youtube.com/" }] }
  };
  document.querySelectorAll(".foot-links a").forEach(a => a.addEventListener("click", e => {
    e.preventDefault();
    if (!document.querySelector(".overlay")) BB.modal(Object.assign({ tone: "blue", buttons: [{ label: "Cerrar" }] }, INFO[a.dataset.info]));
  }));
  const out = document.getElementById("btn-salir");
  if (out) out.addEventListener("click", BB.logout);

  /* Modal estándar: BB.modal({ title, text, list, tone: "red|redx|green|orange|blue", buttons: [{label, kind, onClick}], onClose, auto })
     - tone "redx" muestra la ✕ (cuenta bloqueada); "red" muestra «!».
     - buttons: [] y auto: ms => aviso sin botones que se cierra solo. */
  BB.modal = function ({ title, text, list, links, tone = "blue", buttons, onClose, auto }) {
    const ov = document.createElement("div");
    ov.className = "overlay";
    const sym = { red: "!", redx: "✕", green: "✓", orange: "!", blue: "i" }[tone];
    const cls = tone === "redx" ? "red" : tone;
    ov.innerHTML = `<div class="modal${auto ? " compacto" : ""}" role="alertdialog" aria-modal="true" aria-labelledby="m-t" aria-describedby="m-d">
      <div class="m-icono ${cls}" aria-hidden="true">${sym}</div>
      <h2 id="m-t"></h2><div id="m-d"></div><div class="m-btns"></div></div>`;
    ov.querySelector("h2").textContent = title;
    const d = ov.querySelector("#m-d");
    if (text) { const p = document.createElement("p"); p.textContent = text; d.appendChild(p); }
    if (list && list.length) {
      const ul = document.createElement("ul");
      list.forEach(t => { const li = document.createElement("li"); li.textContent = "• " + t; ul.appendChild(li); });
      d.appendChild(ul);
    }
    if (links && links.length) { // enlaces externos (se abren en una pestaña nueva)
      const box = document.createElement("div"); box.className = "m-links";
      links.forEach(l => { const a = document.createElement("a"); a.href = l.href; a.textContent = l.label; a.target = "_blank"; a.rel = "noopener noreferrer"; box.appendChild(a); });
      d.appendChild(box);
    }
    const close = fn => () => { ov.remove(); if (fn) fn(); };
    const defs = buttons || (auto ? [] : [{ label: "Aceptar", onClick: onClose }]);
    defs.forEach(b => {
      const el = document.createElement("button");
      el.type = "button"; el.className = "btn " + (b.kind || ""); el.textContent = b.label;
      el.addEventListener("click", close(b.onClick));
      ov.querySelector(".m-btns").appendChild(el);
    });
    if (!defs.length) ov.querySelector(".m-btns").remove();
    ov.addEventListener("keydown", e => { if (e.key === "Escape" && defs.length) ov.remove(); });
    document.body.appendChild(ov);
    const first = ov.querySelector("button"); if (first) first.focus();
    if (auto) setTimeout(close(onClose), auto);
  };
})();
