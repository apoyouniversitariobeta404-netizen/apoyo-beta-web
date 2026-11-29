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

  /* Menú de servicios: clic para abrir/cerrar (y en celular) */
  var drop = document.querySelector(".nav-drop");
  if (drop) {
    var dropBtn = drop.querySelector(".nav-drop-btn");
    dropBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = drop.classList.toggle("open");
      dropBtn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("click", function (e) {
      if (!drop.contains(e.target)) { drop.classList.remove("open"); dropBtn.setAttribute("aria-expanded", "false"); }
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { drop.classList.remove("open"); dropBtn.setAttribute("aria-expanded", "false"); dropBtn.blur(); }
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

  /* Videos: arrancan solos y en silencio cuando están a la vista, se ven UNA vez (sin bucle)
     y tienen botones para pausar, activar/quitar el sonido y volver a ver.
     Si la persona pidió menos movimiento o ahorro de datos, no arrancan solos. */
  var VL = {
    es: { pause: "Pausar", play: "Reproducir", soundOn: "Activar sonido", soundOff: "Quitar sonido", replay: "Volver a ver" },
    en: { pause: "Pause", play: "Play", soundOn: "Turn sound on", soundOff: "Mute", replay: "Watch again" }
  }[lang];
  var ICO = {
    pause: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg>',
    play: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13a1 1 0 0 0 1.5.9l10-6.5a1 1 0 0 0 0-1.7l-10-6.5A1 1 0 0 0 8 5.5z"/></svg>',
    muted: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4z"/><path d="m22 9-6 6M16 9l6 6"/></svg>',
    sound: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13"/></svg>',
    replay: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg>'
  };
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var saveData = navigator.connection && navigator.connection.saveData;
  var players = [];

  function loadVideo(v) {
    if (v.dataset.loaded) return;
    v.querySelectorAll("source[data-src]").forEach(function (s) { s.src = s.getAttribute("data-src"); });
    v.load();
    v.dataset.loaded = "1";
  }
  function btn(cls, label, icon) {
    var b = document.createElement("button");
    b.type = "button"; b.className = "vbtn " + cls;
    b.setAttribute("aria-label", label); b.title = label; b.innerHTML = icon;
    return b;
  }

  document.querySelectorAll("video[data-auto]").forEach(function (v) {
    var box = v.parentNode;
    v.muted = true;
    v.loop = false;
    var bar = document.createElement("div");
    bar.className = "vctrl";
    var bPlay = btn("vplay", VL.pause, ICO.pause);
    bar.appendChild(bPlay);
    var bSound = null;
    if (v.dataset.audio !== "no") {
      bSound = btn("vsound", VL.soundOn, ICO.muted);
      bar.appendChild(bSound);
    }
    var bReplay = document.createElement("button");
    bReplay.type = "button"; bReplay.className = "vreplay";
    bReplay.innerHTML = ICO.replay + "<span>" + VL.replay + "</span>";
    box.appendChild(bar);
    box.appendChild(bReplay);
    var st = { v: v, userPaused: false, ended: false };
    players.push(st);

    function sync() {
      var playing = !v.paused && !v.ended;
      bPlay.innerHTML = playing ? ICO.pause : ICO.play;
      bPlay.setAttribute("aria-label", playing ? VL.pause : VL.play);
      bPlay.title = playing ? VL.pause : VL.play;
      if (bSound) {
        bSound.innerHTML = v.muted ? ICO.muted : ICO.sound;
        bSound.setAttribute("aria-label", v.muted ? VL.soundOn : VL.soundOff);
        bSound.title = v.muted ? VL.soundOn : VL.soundOff;
        bSound.classList.toggle("on", !v.muted);
      }
      box.classList.toggle("is-ended", st.ended);
    }
    function start() {
      loadVideo(v);
      st.ended = false;
      var p = v.play();
      if (p && p.catch) p.catch(function () {});
      sync();
    }
    function muteOthers() {
      players.forEach(function (o) { if (o.v !== v && !o.v.muted) { o.v.muted = true; o.v.dispatchEvent(new Event("volumechange")); } });
    }
    v.addEventListener("playing", function () { v.classList.add("is-playing"); sync(); });
    v.addEventListener("pause", sync);
    v.addEventListener("volumechange", sync);
    v.addEventListener("ended", function () { st.ended = true; v.classList.remove("is-playing"); sync(); });

    bPlay.addEventListener("click", function () {
      if (v.paused || v.ended) { st.userPaused = false; if (v.ended) v.currentTime = 0; start(); }
      else { st.userPaused = true; v.pause(); }
    });
    if (bSound) bSound.addEventListener("click", function () {
      v.muted = !v.muted;
      if (!v.muted) {
        muteOthers();
        if (v.paused || st.ended) { st.userPaused = false; v.currentTime = st.ended ? 0 : v.currentTime; start(); }
      }
      sync();
    });
    bReplay.addEventListener("click", function () { st.userPaused = false; v.currentTime = 0; start(); });
    st.start = start;
    sync();
  });

  if (players.length && "IntersectionObserver" in window) {
    var vio = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        var st = players.filter(function (p) { return p.v === e.target; })[0];
        if (!st) return;
        if (e.isIntersecting) {
          if (!reduce && !saveData && !st.userPaused && !st.ended && !st.v.hasAttribute("data-manual")) st.start();
        } else if (!st.v.paused) {
          st.v.pause();
        }
      });
    }, { threshold: 0.35 });
    players.forEach(function (p) { vio.observe(p.v); });
  }

  /* Copiar el enlace de la página */
  document.querySelectorAll(".sh-copy").forEach(function (b) {
    b.addEventListener("click", function () {
      var url = b.getAttribute("data-url");
      var label = b.querySelector("span");
      var old = label.textContent;
      function done() { b.classList.add("done"); label.textContent = b.getAttribute("data-done"); setTimeout(function () { b.classList.remove("done"); label.textContent = old; }, 2200); }
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { window.prompt("", url); });
      else window.prompt("", url);
    });
  });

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
