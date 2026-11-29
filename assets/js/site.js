/* Apoyo Beta · comportamiento del sitio (sin dependencias) */
(function () {
  "use strict";
  var WA_NUMBER = "573227931667"; // WhatsApp Business de Apoyo Beta
  var html = document.documentElement;
  var lang = html.lang && html.lang.indexOf("en") === 0 ? "en" : "es";

  /* Encabezado: cambia al bajar y menú móvil */
  var header = document.querySelector(".site-header");
  var hero = document.querySelector(".hero");
  var waFloat = document.querySelector(".wa-float");
  function onScroll() {
    var limit = hero ? hero.offsetHeight - 90 : 60;
    var y = window.scrollY || window.pageYOffset;
    header.classList.toggle("is-scrolled", y > limit);
    if (waFloat) waFloat.classList.toggle("show", y > 500);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  var menuBtn = document.querySelector(".menu-btn");
  if (menuBtn) {
    menuBtn.addEventListener("click", function () {
      var open = header.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    header.querySelectorAll(".nav a").forEach(function (a) {
      a.addEventListener("click", function () {
        header.classList.remove("open");
        menuBtn.setAttribute("aria-expanded", "false");
      });
    });
  }

  /* Recuerda el idioma elegido */
  document.querySelectorAll("[data-set-lang]").forEach(function (a) {
    a.addEventListener("click", function () {
      try { localStorage.setItem("ab_lang", a.getAttribute("data-set-lang")); } catch (e) {}
    });
  });

  /* Animaciones de entrada */
  var items = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add("in"); });
  }

  /* Formulario → WhatsApp: arma el mensaje y abre el chat; no guarda nada */
  var form = document.getElementById("contact-form");
  if (!form) return;
  var T = {
    es: {
      hi: "Hola, Apoyo Beta 👋",
      me: function (n, b, p) { return "Soy " + n + ", de " + b + (p ? " (" + p + ")" : "") + "."; },
      want: "Me interesa: ",
      more: "Te cuento: ",
      langPref: function (l) { return "Prefiero que me escriban en " + l + "."; },
      from: "(Enviado desde apoyobeta.com)",
      err: "Escribe tu nombre y a qué se dedica tu negocio para armar el mensaje."
    },
    en: {
      hi: "Hi, Apoyo Beta 👋",
      me: function (n, b, p) { return "I'm " + n + ", from " + b + (p ? " (" + p + ")" : "") + "."; },
      want: "I'm interested in: ",
      more: "A bit more: ",
      langPref: function (l) { return "I'd prefer to talk in " + l + "."; },
      from: "(Sent from apoyobeta.com)",
      err: "Please add your name and what your business does so we can build the message."
    }
  }[lang];

  var errBox = form.querySelector(".form-error");
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var name = form.elements["nombre"];
    var biz = form.elements["negocio"];
    var ok = true;
    [name, biz].forEach(function (f) {
      var bad = !f.value.trim();
      f.setAttribute("aria-invalid", bad ? "true" : "false");
      if (bad) ok = false;
    });
    if (!ok) {
      errBox.textContent = T.err;
      errBox.classList.add("show");
      (name.value.trim() ? biz : name).focus();
      return;
    }
    errBox.classList.remove("show");

    var place = form.elements["lugar"].value;
    var needs = Array.prototype.slice.call(form.querySelectorAll('input[name="ayuda"]:checked'))
      .map(function (c) { return c.value; });
    var msg = form.elements["mensaje"].value.trim();
    var pref = form.querySelector('input[name="idioma"]:checked');

    var lines = [T.hi, "", T.me(name.value.trim(), biz.value.trim(), place)];
    if (needs.length) lines.push(T.want + needs.join(", ") + ".");
    if (msg) lines.push(T.more + msg);
    if (pref) lines.push(T.langPref(pref.value));
    lines.push("", T.from);

    var url = "https://wa.me/" + WA_NUMBER + "?text=" + encodeURIComponent(lines.join("\n"));
    window.open(url, "_blank", "noopener");
  });
})();
