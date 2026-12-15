/* Shorties (url.nikiforos.vip): what the pages do beyond plain forms.
   - copy a short link or the one-time password
   - make: adds https:// when the address has no scheme; the "protect" switch opens the tries setting
   - delete: Flask's /delete_url only answers DELETE, which a form cannot send, so it is sent from here.
     Flask replies with flash + redirect; this page is then re-read for that flash message and the row
     slides away (or comes back, if Flask said no)
   - search the list; the password page's eye and padlock                                            */
(function () {
  "use strict";
  var doc = document;
  var T = window.T || function (s) { return s; };
  var toast = window.nikToast || function () {};
  var calm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (q, el) { return (el || doc).querySelector(q); };
  var $$ = function (q, el) { return [].slice.call((el || doc).querySelectorAll(q)); };

  /* ---------- copy ---------- */
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (ok, fail) {      // older browsers / plain http
      var ta = doc.createElement("textarea");
      ta.value = text; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
      doc.body.appendChild(ta); ta.select();
      try { doc.execCommand("copy") ? ok() : fail(); } catch (e) { fail(e); }
      ta.remove();
    });
  }
  doc.addEventListener("click", function (e) {
    var btn = e.target.closest && e.target.closest("[data-copy]");
    if (!btn) return;
    copyText(btn.getAttribute("data-copy")).then(function () {
      btn.classList.add("is-copied");
      clearTimeout(btn._t); btn._t = setTimeout(function () { btn.classList.remove("is-copied"); }, 1600);
      toast(btn.getAttribute("data-copied-msg") || T("Ο σύνδεσμος αντιγράφηκε."), "success");
    }, function () {
      toast(T("Δεν μπόρεσα να τον αντιγράψω. Κράτα πατημένο τον σύνδεσμο για αντιγραφή."), "error");
    });
  });
  // a click on the one-time password selects all of it
  var code = $("[data-secret-code]");
  if (code) code.addEventListener("click", function () { var r = doc.createRange(); r.selectNodeContents(code); var s = getSelection(); s.removeAllRanges(); s.addRange(r); });

  /* ---------- make a link ---------- */
  var make = $("[data-make]");
  if (make) {
    var urlIn = $("[name=input_url]", make);
    // Flask wants http:// or https:// in front; most people paste "example.com/…"
    make.addEventListener("submit", function () {
      var v = urlIn.value.trim();
      if (v && !/^[a-z][a-z0-9+.-]*:\/\//i.test(v)) v = "https://" + v;
      urlIn.value = v;
    });
    var toggle = $("[data-guard-toggle]", make), guard = $("[data-guard]", make), num = $(".stepper__num", make), note = $("[data-stepper-note]", make), stepper = $("[data-stepper]", make);
    var showTries = function () {
      var n = parseInt(num.value, 10);
      note.textContent = n > 0 ? "" : stepper.dataset.unlimited;
      stepper.classList.toggle("is-unlimited", !(n > 0));
    };
    var setGuard = function () {
      guard.classList.toggle("is-on", toggle.checked);
      num.disabled = !toggle.checked;                  // tries only travel with a protected link
      make.classList.toggle("is-guarded", toggle.checked);
    };
    toggle.addEventListener("change", setGuard);
    $$("[data-step]", make).forEach(function (b) {
      b.addEventListener("click", function () {
        var n = (parseInt(num.value, 10) || 0) + parseInt(b.dataset.step, 10);
        num.value = n > 0 ? Math.min(n, 9999) : "";      // below 1 is "unlimited": the field goes empty
        showTries();
        num.classList.remove("is-bump"); void num.offsetWidth; num.classList.add("is-bump");
      });
    });
    num.addEventListener("input", function () { num.value = num.value.replace(/\D/g, "").replace(/^0+/, ""); showTries(); });
    setGuard(); showTries();
  }

  /* ---------- the list: search, delete ---------- */
  var list = $("[data-list]");
  if (list) {
    var rowsBox = $("[data-rows]", list), countEl = $("[data-count]", list), search = $("[data-search]", list), none = $("[data-none]", list), empty = $("[data-empty]", list);
    var plain = function (s) { return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); };
    var filter = function () {
      if (!rowsBox) return;
      var q = search ? plain(search.value.trim()) : "", shown = 0;
      $$(".url-row", rowsBox).forEach(function (li) { var hit = !q || plain(li.textContent).indexOf(q) >= 0; li.hidden = !hit; if (hit) shown++; });
      if (none) none.hidden = shown > 0 || !$$(".url-row", rowsBox).length;
    };
    if (search) {
      search.addEventListener("input", filter);
      search.addEventListener("keydown", function (e) { if (e.key === "Escape" && search.value) { search.value = ""; filter(); } });
    }
    var recount = function () {
      var n = rowsBox ? $$(".url-row", rowsBox).length : 0;
      if (countEl) { countEl.textContent = n; countEl.hidden = !n; countEl.classList.remove("is-bump"); void countEl.offsetWidth; countEl.classList.add("is-bump"); }
      if (empty) empty.hidden = n > 0;
      if (search && n < 2) search.closest(".url-search").hidden = true;
      filter();
    };

    // first click asks "Sure?", the second deletes
    list.addEventListener("click", function (e) {
      var btn = e.target.closest && e.target.closest("[data-delete]");
      if (!btn) return;
      if (!btn.classList.contains("is-armed")) {
        btn.classList.add("is-armed");
        clearTimeout(btn._t); btn._t = setTimeout(function () { btn.classList.remove("is-armed"); }, 3500);
        return;
      }
      clearTimeout(btn._t);
      var row = btn.closest(".url-row");
      if (row.classList.contains("is-busy")) return;
      row.classList.add("is-busy");
      var body = new URLSearchParams(); body.append("url_id", btn.getAttribute("data-delete"));
      // Flask answers with a redirect; following it would repeat the DELETE on the page's address, so it is
      // not followed. Its flash message is picked up by reading the page once more.
      fetch(list.dataset.deleteUrl, { method: "DELETE", body: body, credentials: "same-origin", redirect: "manual" })
        .then(function (r) {
          if (!(r.type === "opaqueredirect" || r.ok || (r.status >= 300 && r.status < 400))) throw new Error(r.status);
          return fetch(location.pathname, { credentials: "same-origin", cache: "no-store" });
        })
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
        .then(function (html) {
          var page = new DOMParser().parseFromString(html, "text/html");
          var text = function (t) { return (($(".toast__msg", t) || t).textContent || "").trim(); };
          var errors = $$(".toast--error", page).map(text).filter(Boolean);
          var stillThere = !!$('.url-row[data-id="' + btn.getAttribute("data-delete") + '"]', page);
          $$(".toast", page).forEach(function (t) { toast(text(t), t.classList.contains("toast--error") ? "error" : t.classList.contains("toast--success") ? "success" : "info"); });
          if (errors.length || stillThere) {                    // Flask said no: the row stays
            if (!errors.length) toast(list.dataset.msgFail, "error");
            row.classList.remove("is-busy"); btn.classList.remove("is-armed"); return;
          }
          var gone = function () { row.remove(); recount(); };
          if (calm) gone(); else { row.style.height = row.offsetHeight + "px"; void row.offsetHeight; row.classList.add("is-leaving"); setTimeout(gone, 420); }
        })
        .catch(function () { toast(list.dataset.msgFail, "error"); row.classList.remove("is-busy"); btn.classList.remove("is-armed"); });
    });
    doc.addEventListener("click", function (e) { if (!(e.target.closest && e.target.closest("[data-delete]"))) $$("[data-delete].is-armed", list).forEach(function (b) { b.classList.remove("is-armed"); }); });
  }

  /* ---------- a soft light follows the pointer over the glass ---------- */
  if (!calm && window.matchMedia && matchMedia("(hover: hover)").matches) {
    doc.addEventListener("pointermove", function (e) {
      var g = e.target.closest && e.target.closest(".url-card, .url-row, .secret, .url-fail__card");
      if (!g) return;
      var r = g.getBoundingClientRect();
      g.style.setProperty("--sx", (e.clientX - r.left) + "px"); g.style.setProperty("--sy", (e.clientY - r.top) + "px");
    }, { passive: true });
  }

  /* ---------- the password page ---------- */
  var gate = $("[data-gate]");
  if (gate) {
    var pw = $("[name=input_password]", gate), eye = $("[data-gate-eye]", gate), lock = $("[data-padlock]");
    eye.addEventListener("click", function () {
      var show = pw.type === "password"; pw.type = show ? "text" : "password";
      eye.classList.toggle("is-on", show); eye.setAttribute("aria-pressed", show ? "true" : "false"); pw.focus();
    });
    pw.addEventListener("input", function () { if (lock) lock.classList.toggle("is-typing", !!pw.value); });
    /* The password is checked in the background first, so the page knows the answer before it leaves:
         wrong  -> Flask's own message appears here, the card shakes, you try again (nobody is sent away)
         right  -> the padlock springs open with a burst of light, then the form is sent for real and the
                   browser goes to the address (the same POST once more: the address itself is never
                   visible to this page, only Flask can send the browser there)
       Flask answers both with a redirect; which one it was shows in the flash message, read from this
       same page. Anything else (the link is gone, a server error) is handed to the plain form post. */
    var card = gate.closest(".gate__card"), msg = $("[data-gate-msg]"), btn = $("button[type=submit]", gate), label = btn && $("span", btn), sending = false, real = false;
    var say = function (text) { if (!msg) return; msg.textContent = text || ""; msg.hidden = !text; };
    var free = function () { sending = false; gate.classList.remove("is-checking"); setTimeout(function () { if (btn) btn.disabled = false; }, 20); };
    pw.addEventListener("input", function () { say(""); });
    gate.addEventListener("submit", function (e) {
      if (real || !window.fetch || !window.DOMParser) return;      // the real send, or a very old browser
      e.preventDefault();
      if (sending) return;
      sending = true; say(""); gate.classList.add("is-checking");
      var body = new URLSearchParams(); body.append("input_password", pw.value);
      fetch(gate.action, { method: "POST", body: body, credentials: "same-origin", redirect: "manual" })
        .then(function (r) {
          if (r.type !== "opaqueredirect" && !(r.status >= 300 && r.status < 400)) throw new Error("not a redirect");
          return fetch(location.pathname, { credentials: "same-origin", cache: "no-store" });
        })
        .then(function (r) { return r.text(); })
        .then(function (html) {
          var page = new DOMParser().parseFromString(html, "text/html");
          var errors = $$(".toast--error", page).map(function (t) { return (($(".toast__msg", t) || t).textContent || "").trim(); }).filter(Boolean);
          if (errors.length) {                                         // wrong password
            say(errors.join(" ")); free();
            if (card) { card.classList.remove("is-wrong"); void card.offsetWidth; card.classList.add("is-wrong"); }
            pw.value = ""; pw.focus(); if (lock) lock.classList.remove("is-typing");
            return;
          }
          // right password
          if (lock) lock.classList.add("is-open");
          if (card) card.classList.add("is-unlocked");
          if (label && gate.dataset.done) label.textContent = gate.dataset.done;
          if (lock && !calm) for (var i = 0; i < 14; i++) {              // sparks fly out of the padlock
            var sp = doc.createElement("i"); sp.className = "spark";
            sp.style.setProperty("--a", (i / 14 * 360 + Math.random() * 14) + "deg"); sp.style.setProperty("--r", (64 + Math.random() * 46) + "px");
            sp.style.animationDelay = (Math.random() * .12) + "s"; lock.appendChild(sp);
          }
          setTimeout(function () { real = true; if (btn) btn.disabled = false; gate.submit(); }, calm ? 250 : 1250);
        })
        .catch(function () { real = true; if (btn) btn.disabled = false; gate.submit(); });
    });
    // coming back with the Back button: the page is ready for another go
    addEventListener("pageshow", function (e) {
      if (!e.persisted) return;
      real = false; free(); if (lock) { lock.classList.remove("is-open"); $$(".spark", lock).forEach(function (x) { x.remove(); }); }
      if (card) card.classList.remove("is-unlocked"); if (label && gate.dataset.label) label.textContent = gate.dataset.label;
    });
  }
})();
