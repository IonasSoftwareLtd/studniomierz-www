/* Studniomierz – skrypty strony (bez zależności) */
(function () {
  "use strict";
  var doc = document;

  /* --- Nawigacja: tło po przewinięciu, menu mobilne, rozwijane podmenu --- */
  var header = doc.querySelector("[data-header]");
  var onScroll = function () { header && header.classList.toggle("is-scrolled", window.scrollY > 8); };
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  var toggle = doc.querySelector("[data-nav-toggle]");
  if (toggle) {
    toggle.addEventListener("click", function () {
      var open = header.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open);
      doc.body.style.overflow = open ? "hidden" : "";
    });
  }
  doc.querySelectorAll("[data-dropdown]").forEach(function (item) {
    var btn = item.querySelector("button");
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = item.classList.toggle("is-open");
      btn.setAttribute("aria-expanded", open);
    });
  });
  doc.addEventListener("click", function (e) {
    doc.querySelectorAll("[data-dropdown].is-open").forEach(function (item) {
      if (!item.contains(e.target)) { item.classList.remove("is-open"); item.querySelector("button").setAttribute("aria-expanded", "false"); }
    });
  });
  doc.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    doc.querySelectorAll("[data-dropdown].is-open").forEach(function (i) { i.classList.remove("is-open"); });
    if (header && header.classList.contains("is-open")) toggle.click();
  });

  /* --- Animacje wejścia --- */
  var reveals = doc.querySelectorAll(".reveal");
  // elementy widoczne od razu po załadowaniu – bez czekania na observer
  reveals.forEach(function (el) { if (el.getBoundingClientRect().top < window.innerHeight) el.classList.add("is-in"); });
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("is-in"); });
  }
  window.addEventListener("beforeprint", function () { reveals.forEach(function (el) { el.classList.add("is-in"); }); });

  /* --- Drukowanie broszury --- */
  doc.querySelectorAll("[data-print]").forEach(function (b) {
    b.addEventListener("click", function () { window.print(); });
  });

  /* --- Zgoda na cookies (zapisywana w localStorage) --- */
  var KEY = "studniomierz-consent";
  var banner = doc.querySelector("[data-cookie]");
  var getConsent = function () { try { return localStorage.getItem(KEY); } catch (e) { return null; } };
  var show = function () { banner && banner.classList.add("is-visible"); };
  var hide = function () { banner && banner.classList.remove("is-visible"); };
  window.studniomierzConsent = getConsent; // np. warunkowe ładowanie statystyk: if (studniomierzConsent() === "all") {...}
  if (banner) {
    if (!getConsent()) setTimeout(show, 700);
    banner.querySelectorAll("[data-cookie-accept]").forEach(function (b) {
      b.addEventListener("click", function () {
        try { localStorage.setItem(KEY, b.getAttribute("data-cookie-accept")); } catch (e) { /* tryb prywatny */ }
        hide();
        doc.dispatchEvent(new CustomEvent("consent:change", { detail: b.getAttribute("data-cookie-accept") }));
      });
    });
  }
  doc.querySelectorAll("[data-cookie-open]").forEach(function (b) { b.addEventListener("click", show); });

  /* --- Formularz kontaktowy --- */
  var form = doc.querySelector("[data-contact-form]");
  if (form) {
    var status = form.querySelector("[data-form-status]");
    var params = new URLSearchParams(location.search);
    var pkg = params.get("pakiet");
    if (pkg && form.elements.pakiet) form.elements.pakiet.value = pkg;

    form.addEventListener("submit", function (e) {
      if (!form.checkValidity()) return;
      var endpoint = form.getAttribute("data-endpoint");
      var data = new FormData(form);
      if (data.get("website")) { e.preventDefault(); return; } // honeypot
      if (endpoint) {
        e.preventDefault();
        status.textContent = "Wysyłanie…";
        fetch(endpoint, { method: "POST", body: data, headers: { Accept: "application/json" } })
          .then(function (r) { if (!r.ok) throw new Error(r.status); form.reset(); status.textContent = "Dziękujemy! Odpowiemy najszybciej, jak to możliwe."; })
          .catch(function () { status.textContent = "Nie udało się wysłać formularza. Napisz do nas bezpośrednio: " + form.getAttribute("data-email"); });
        return;
      }
      /* Brak endpointu – składamy wiadomość e-mail w programie pocztowym użytkownika */
      e.preventDefault();
      var lines = [
        "Imię i nazwisko: " + data.get("imie"),
        "E-mail: " + data.get("email"),
        "Telefon: " + (data.get("telefon") || "-"),
        "Pakiet: " + data.get("pakiet"),
        "Lokalizacja: " + (data.get("lokalizacja") || "-"),
        "",
        data.get("wiadomosc")
      ];
      var subject = "Zapytanie ze strony – " + data.get("pakiet");
      location.href = "mailto:" + form.getAttribute("data-email") + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(lines.join("\n"));
      status.textContent = "Otwieramy Twój program pocztowy z gotową wiadomością…";
    });
  }
})();
