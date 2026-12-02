/* =====================================================================
   PROFESSIONAL TRAINER PROFILE — enjin interaktif
   Navigasi, autoplay, progress, partikel AI, audio sintetik, parallax,
   mod kurang gerakan, cetak PDF dan mod render video (deterministik).
   ===================================================================== */
(() => {
  "use strict";
  const CFG = window.PROFILE_CONFIG || {};
  const root = document.documentElement;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const params = new URLSearchParams(location.search);
  const RENDER = params.has("render");
  const stage = $("#stage");
  const slides = $$(".slide", stage);
  const N = slides.length;
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const easeInOut = t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

  /* ---------------- state ---------------- */
  const state = {
    i: 0, autoplay: false, paused: false, sound: false,
    reduced: matchMedia("(prefers-reduced-motion: reduce)").matches,
    slideTime: 0, autoStart: 0, lastTs: 0,
    car: { idx: 0, cat: "all", manual: false }
  };

  /* ---------------- konfigurasi & kandungan ---------------- */
  function applyConfig() {
    const c = CFG.contact || {};
    const set = (key, val, href) => {
      const el = $(`[data-contact="${key}"]`);
      if (!el) return;
      if (val) { el.innerHTML = href ? `<a href="${href}" target="_blank" rel="noopener">${val}</a>` : val; }
      else { el.textContent = { phone: "[No. Telefon]", email: "[Alamat E-mel]", website: "[Laman Web]" }[key]; el.classList.add("ph"); }
    };
    set("phone", c.phoneDisplay, c.whatsappNumber ? `https://wa.me/${c.whatsappNumber}` : (c.phoneDisplay ? `tel:${c.phoneDisplay.replace(/[^+\d]/g, "")}` : ""));
    set("email", c.email, c.email ? `mailto:${c.email}` : "");
    set("website", c.website ? c.website.replace(/^https?:\/\//, "") : "", c.website);
    if (CFG.logo) $$("[data-logo]").forEach(el => { el.innerHTML = `<img src="${CFG.logo}" alt="UD Creative Empire">`; });

    const certs = CFG.certificates || [];
    if (certs.length) {
      const g = $(".cert-gallery");
      g.innerHTML = certs.map(x => `<figure><img src="${x.image}" alt="${x.title}"><figcaption>${x.title}</figcaption></figure>`).join("");
      g.hidden = false;
    }
    const tm = CFG.testimonials || [];
    if (tm.length) {
      const t = $(".testi");
      t.innerHTML = `“${tm[0].quote}”<cite>— ${tm[0].name}${tm[0].role ? ", " + tm[0].role : ""}</cite>`;
      t.hidden = false;
    }
  }

  function splitText() {
    $$("[data-split]").forEach(el => {
      let c = 0;
      el.innerHTML = el.textContent.trim().split(" ").map(w =>
        `<span class="w">${[...w].map(ch => `<span class="ch" style="--c:${c++}">${ch}</span>`).join("")}</span>`
      ).join(" ");
    });
  }

  function buildEcoSpokes() {
    const g = $(".eco-lines .spokes");
    if (!g) return;
    const ns = "http://www.w3.org/2000/svg";
    $$(".eco-node").forEach((n, k) => {
      const a = parseFloat(getComputedStyle(n).getPropertyValue("--a")) * Math.PI / 180;
      const l = document.createElementNS(ns, "line");
      l.setAttribute("x1", 450 + 155 * Math.cos(a)); l.setAttribute("y1", 450 + 155 * Math.sin(a));
      l.setAttribute("x2", 450 + 255 * Math.cos(a)); l.setAttribute("y2", 450 + 255 * Math.sin(a));
      l.style.setProperty("--i", k);
      g.appendChild(l);
    });
  }

  /* ---------------- susun atur & skala ---------------- */
  let forced = params.get("orientation"); // "landscape" | "portrait"
  function layout() {
    const w = innerWidth, h = innerHeight;
    const portrait = forced ? forced === "portrait" : (w / h < 0.82);
    root.classList.toggle("portrait", portrait);
    const W = portrait ? 1080 : 1920, H = portrait ? 1920 : 1080;
    root.style.setProperty("--scale", Math.min(w / W, h / H));
  }

  /* ---------------- HUD ---------------- */
  const progress = $(".progress");
  const menuList = $("#menuList");
  slides.forEach((s, k) => {
    const seg = document.createElement("span");
    seg.innerHTML = "<i></i>";
    seg.title = s.dataset.title;
    seg.addEventListener("click", () => goTo(k));
    progress.appendChild(seg);
    const li = document.createElement("li");
    li.innerHTML = `<button><b>${String(k + 1).padStart(2, "0")}</b>${s.dataset.title}</button>`;
    li.firstChild.addEventListener("click", () => { goTo(k); toggleMenu(false); });
    menuList.appendChild(li);
  });
  const segs = $$("span", progress);
  $("#sceneTotal").textContent = String(N).padStart(2, "0");

  function updateHud() {
    $("#sceneNo").textContent = String(state.i + 1).padStart(2, "0");
    $("#sceneTitle").textContent = slides[state.i].dataset.title;
    segs.forEach((s, k) => { s.classList.toggle("done", k < state.i); s.firstChild.style.width = k < state.i ? "100%" : "0"; });
    $$("button", menuList).forEach((b, k) => b.classList.toggle("on", k === state.i));
  }
  function updateProgress() {
    const cur = segs[state.i].firstChild;
    const dur = +slides[state.i].dataset.dur;
    cur.style.width = state.autoplay ? `${clamp((state.slideTime - state.autoStart) / dur, 0, 1) * 100}%` : "100%";
  }

  /* ---------------- navigasi ---------------- */
  const sweep = $(".transition-sweep");
  function goTo(k, opts = {}) {
    k = (k + N) % N;
    if (k === state.i && !opts.force) return;
    const prev = slides[state.i];
    prev.classList.remove("active");
    prev.classList.add("leaving");
    setTimeout(() => prev.classList.remove("leaving"), 1000);
    state.i = k;
    const s = slides[k];
    // mula semula animasi CSS babak
    s.classList.remove("active"); void s.offsetWidth; s.classList.add("active");
    state.slideTime = 0; state.autoStart = 0;
    state.car.manual = false;
    if (!RENDER && !state.reduced) { sweep.classList.remove("go"); void sweep.offsetWidth; sweep.classList.add("go"); }
    if (k === 0) bg.form();
    if (s.classList.contains("s7")) carousel.reset();
    audio.transition(k);
    updateHud();
    if (!RENDER) history.replaceState(null, "", `#${k + 1}`);
  }
  const next = () => goTo(state.i + 1);
  const prev = () => goTo(state.i - 1);

  /* ---------------- carousel program ---------------- */
  const carousel = (() => {
    const track = $(".car-track"), view = $(".car-view"), dots = $(".car-dots");
    const cards = $$(".prog", track);
    const visibleCards = () => cards.filter(c => c.style.display !== "none");
    const perView = () => {
      const v = visibleCards(); if (!v.length) return 1;
      const step = v.length > 1 ? v[1].offsetLeft - v[0].offsetLeft : v[0].offsetWidth;
      return Math.max(1, Math.floor((view.clientWidth + 30) / step));
    };
    const maxIdx = () => Math.max(0, visibleCards().length - perView());
    const offsetFor = i => { const v = visibleCards(); return v[i] ? v[i].offsetLeft - v[0].offsetLeft : 0; };
    function renderDots() {
      const m = maxIdx();
      dots.innerHTML = Array.from({ length: m + 1 }, (_, k) => `<i class="${k === state.car.idx ? "on" : ""}"></i>`).join("");
    }
    function setIdx(i, fractional) {
      const m = maxIdx();
      if (fractional !== undefined) {
        track.style.transform = `translateX(${-fractional}px)`;
      } else {
        state.car.idx = ((i % (m + 1)) + m + 1) % (m + 1);
        track.style.transform = `translateX(${-offsetFor(state.car.idx)}px)`;
      }
      renderDots();
    }
    function filter(cat) {
      state.car.cat = cat;
      $$(".tab").forEach(t => t.classList.toggle("on", t.dataset.cat === cat));
      cards.forEach(c => { c.style.display = cat === "all" || c.dataset.cat === cat ? "" : "none"; });
      setIdx(0);
    }
    $$(".tab").forEach(t => t.addEventListener("click", () => { state.car.manual = true; filter(t.dataset.cat); audio.click(); }));
    $(".car-btn.prev").addEventListener("click", () => { state.car.manual = true; setIdx(state.car.idx - 1); audio.click(); });
    $(".car-btn.next").addEventListener("click", () => { state.car.manual = true; setIdx(state.car.idx + 1); audio.click(); });
    // gerakan automatik berasaskan masa babak (deterministik untuk render)
    const START = 3000, STEP = 3200, MOVE = 900;
    function tick(t) {
      if (state.car.manual || state.car.cat !== "all") return;
      const m = maxIdx(); if (!m) return;
      const cycle = m + 1;
      const e = t - START; if (e < 0) { if (state.car.idx !== 0) setIdx(0); return; }
      const k = Math.floor(e / STEP);
      if (RENDER) {
        const from = k % cycle, to = (k + 1) % cycle;
        const f = clamp((e - k * STEP - (STEP - MOVE)) / MOVE, 0, 1);
        const pos = to === 0 ? offsetFor(from) * (1 - easeInOut(f)) : offsetFor(from) + (offsetFor(to) - offsetFor(from)) * easeInOut(f);
        state.car.idx = f > .5 ? to : from;
        setIdx(0, pos);
      } else {
        const want = (k + 1) % cycle;
        if (e - k * STEP >= STEP - MOVE && state.car.idx !== want) setIdx(want);
      }
    }
    function reset() { filter("all"); }
    // swipe
    let sx = null;
    view.addEventListener("touchstart", e => { sx = e.touches[0].clientX; }, { passive: true });
    view.addEventListener("touchend", e => {
      if (sx === null) return; const dx = e.changedTouches[0].clientX - sx; sx = null;
      if (Math.abs(dx) > 40) { state.car.manual = true; setIdx(state.car.idx + (dx < 0 ? 1 : -1)); }
    });
    return { tick, reset, refresh: () => setIdx(state.car.idx) };
  })();

  /* ---------------- latar partikel (rangkaian neural AI) ---------------- */
  const bg = (() => {
    const cv = $("#bg"), ctx = cv.getContext("2d");
    let W = 0, H = 0, dpr = 1, pts = [], formT = -1;
    // PRNG berbiji untuk hasil deterministik
    let seed = 20261130;
    const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
    const count = () => (RENDER ? 120 : (innerWidth < 700 ? 55 : 105));
    function resize() {
      dpr = Math.min(RENDER ? 1 : 1.5, devicePixelRatio || 1);
      W = cv.width = Math.round(innerWidth * dpr); H = cv.height = Math.round(innerHeight * dpr);
      if (pts.length !== count()) init();
      if (state.reduced) draw();
    }
    function init() {
      pts = Array.from({ length: count() }, () => ({
        x: rnd() * W, y: rnd() * H, vx: (rnd() - .5) * .25, vy: (rnd() - .5) * .25,
        z: .35 + rnd() * .65, gold: rnd() < .12, tx: 0, ty: 0, ph: rnd() * Math.PI * 2
      }));
    }
    function form() {
      const em = $(".s1 .emblem");
      if (!em) return;
      const r = em.getBoundingClientRect();
      const cx = (r.left + r.width / 2) * dpr, cy = (r.top + r.height / 2) * dpr, R = r.width / 2 * dpr;
      pts.forEach((p, k) => {
        const ring = k % 3, a = (k / pts.length) * Math.PI * 2 * 3 + ring * .4;
        const rad = R * (ring === 0 ? 1.15 : ring === 1 ? 1.55 : 2.1 + rnd() * .5);
        p.tx = cx + Math.cos(a) * rad; p.ty = cy + Math.sin(a) * rad * (ring === 2 ? .62 : 1);
        if (!RENDER || formT < 0) { p.x = rnd() * W; p.y = rnd() * H; }
      });
      formT = 0;
    }
    function step(dt) {
      const k = dt / 16.67;
      if (formT >= 0) formT += dt;
      const forming = formT >= 0 && formT < 4200;
      const releasing = formT >= 4200 && formT < 4300;
      pts.forEach(p => {
        if (forming) {
          const pull = formT < 2600 ? .045 : .09;
          p.x += (p.tx - p.x) * pull * k; p.y += (p.ty - p.y) * pull * k;
        } else {
          if (releasing) { p.vx = (p.x - W / 2) / W * 1.6 + (rnd() - .5) * .4; p.vy = (p.y - H / 2) / H * 1.6 + (rnd() - .5) * .4; }
          p.vx *= .995; p.vy *= .995;
          const sp = Math.hypot(p.vx, p.vy); if (sp < .12) { p.vx += (rnd() - .5) * .04; p.vy += (rnd() - .5) * .04; }
          p.x += p.vx * k * dpr; p.y += p.vy * k * dpr;
          if (p.x < -20) p.x = W + 20; if (p.x > W + 20) p.x = -20;
          if (p.y < -20) p.y = H + 20; if (p.y > H + 20) p.y = -20;
        }
        p.ph += .03 * k;
      });
      if (formT >= 4300) formT = -1;
    }
    function draw() {
      ctx.clearRect(0, 0, W, H);
      const maxD = 150 * dpr, maxD2 = maxD * maxD;
      ctx.lineWidth = dpr;
      for (let a = 0; a < pts.length; a++) {
        const p = pts[a];
        for (let b = a + 1; b < pts.length; b++) {
          const q = pts[b], dx = p.x - q.x, dy = p.y - q.y, d2 = dx * dx + dy * dy;
          if (d2 < maxD2) {
            const o = (1 - d2 / maxD2) * .35 * Math.min(p.z, q.z);
            ctx.strokeStyle = `rgba(70,200,120,${o})`;
            ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke();
          }
        }
      }
      pts.forEach(p => {
        const tw = .6 + .4 * Math.sin(p.ph);
        const r = (1 + p.z * 1.8) * dpr;
        ctx.fillStyle = p.gold ? `rgba(212,175,55,${.7 * tw})` : `rgba(255,236,160,${.85 * tw * p.z})`;
        ctx.beginPath(); ctx.arc(p.x, p.y, r, 0, Math.PI * 2); ctx.fill();
        if (p.z > .85) { ctx.fillStyle = `rgba(255,210,31,${.08 * tw})`; ctx.beginPath(); ctx.arc(p.x, p.y, r * 5, 0, Math.PI * 2); ctx.fill(); }
      });
    }
    return { resize, init, form, step, draw };
  })();

  /* ---------------- audio sintetik (bebas royalti, dijana dalam pelayar) ---------------- */
  const audio = (() => {
    let ctx = null, master = null, padGain = null, noiseBuf = null;
    function ensure() {
      if (ctx) return;
      ctx = new (window.AudioContext || window.webkitAudioContext)();
      master = ctx.createGain(); master.gain.value = 0; master.connect(ctx.destination);
      // pad ambien sinematik
      const lp = ctx.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 520; lp.Q.value = 4;
      const lfo = ctx.createOscillator(), lfoG = ctx.createGain(); lfo.frequency.value = .07; lfoG.gain.value = 260;
      lfo.connect(lfoG).connect(lp.frequency); lfo.start();
      padGain = ctx.createGain(); padGain.gain.value = .07; lp.connect(padGain).connect(master);
      [[55, 0], [82.41, -6], [110, 5], [164.81, -3], [220, 7]].forEach(([f, det], k) => {
        const o = ctx.createOscillator(); o.type = k < 2 ? "sawtooth" : "triangle"; o.frequency.value = f; o.detune.value = det;
        const g = ctx.createGain(); g.gain.value = k < 2 ? .5 : .3; o.connect(g).connect(lp); o.start();
      });
      // denyut teknologi halus
      const pulse = ctx.createOscillator(), pg = ctx.createGain(), pl = ctx.createOscillator(), plg = ctx.createGain();
      pulse.frequency.value = 41.2; pg.gain.value = 0; pl.frequency.value = .5; plg.gain.value = .05;
      pl.connect(plg).connect(pg.gain); pulse.connect(pg).connect(master); pulse.start(); pl.start();
      noiseBuf = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
      const d = noiseBuf.getChannelData(0); for (let k = 0; k < d.length; k++) d[k] = Math.random() * 2 - 1;
    }
    function whoosh(t0 = 0, dur = 1.1, vol = .22) {
      if (!ctx) return;
      const t = ctx.currentTime + t0, src = ctx.createBufferSource(); src.buffer = noiseBuf;
      const bp = ctx.createBiquadFilter(); bp.type = "bandpass"; bp.Q.value = 1.2;
      bp.frequency.setValueAtTime(250, t); bp.frequency.exponentialRampToValueAtTime(4200, t + dur * .7);
      const g = ctx.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + dur * .45); g.gain.linearRampToValueAtTime(0, t + dur);
      src.connect(bp).connect(g).connect(master); src.start(t); src.stop(t + dur);
    }
    function impact(t0 = 0) {
      if (!ctx) return;
      const t = ctx.currentTime + t0, o = ctx.createOscillator(), g = ctx.createGain();
      o.frequency.setValueAtTime(90, t); o.frequency.exponentialRampToValueAtTime(32, t + 1.4);
      g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.5, t + .03); g.gain.exponentialRampToValueAtTime(.0001, t + 2.2);
      o.connect(g).connect(master); o.start(t); o.stop(t + 2.3);
    }
    function blip(f = 1320, vol = .05) {
      if (!ctx) return;
      const t = ctx.currentTime, o = ctx.createOscillator(), g = ctx.createGain();
      o.type = "sine"; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f * 1.5, t + .08);
      g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + .18);
      o.connect(g).connect(master); o.start(t); o.stop(t + .2);
    }
    return {
      toggle(on) {
        ensure();
        if (on) ctx.resume();
        master.gain.cancelScheduledValues(ctx.currentTime);
        master.gain.setTargetAtTime(on ? .55 : 0, ctx.currentTime, .4);
        if (on) { whoosh(0, 1.4, .18); }
      },
      transition(k) {
        if (!state.sound || !ctx) return;
        whoosh();
        if (k === 0 || k === 10) impact(.35);
        if (k === 1) impact(.6);
      },
      click() { if (state.sound) blip(); }
    };
  })();

  /* ---------------- kawalan ---------------- */
  const btn = id => $("#" + id);
  function setIcon(b, id) { b.querySelector("use").setAttribute("href", "#" + id); }
  function toast(msg, ms = 3200) {
    const t = $("#toast"); t.textContent = msg; t.classList.add("show");
    clearTimeout(toast._t); toast._t = setTimeout(() => t.classList.remove("show"), ms);
  }
  function setAutoplay(on) {
    state.autoplay = on; state.autoStart = state.slideTime;
    setIcon(btn("bAuto"), on ? "i-pause" : "i-run");
    btn("bAuto").title = on ? "Hentikan auto play (Space)" : "Auto play (Space)";
    if (on && state.paused) setPaused(false);
    if (!on) updateProgress();
  }
  function setPaused(on) {
    state.paused = on; root.classList.toggle("paused", on);
    setIcon(btn("bAnim"), on ? "i-run" : "i-pause");
    btn("bAnim").classList.toggle("on", on);
    btn("bAnim").title = on ? "Main semula animasi (P)" : "Jeda animasi (P)";
  }
  function setReduced(on) {
    state.reduced = on; root.classList.toggle("rm", on);
    btn("bMotion").classList.toggle("on", on);
    if (on) bg.draw();
  }
  function setSound(on) {
    state.sound = on; audio.toggle(on);
    setIcon(btn("bSound"), on ? "i-sound" : "i-mute");
    btn("bSound").classList.toggle("on", on);
  }
  function fullscreen() {
    const d = document;
    if (!d.fullscreenElement && !d.webkitFullscreenElement) {
      (root.requestFullscreen || root.webkitRequestFullscreen || (() => toast("Skrin penuh tidak disokong pada peranti ini."))).call(root);
    } else (d.exitFullscreen || d.webkitExitFullscreen).call(d);
  }
  function toggleMenu(on) {
    const m = $("#menu"); on = on ?? !m.classList.contains("open");
    m.classList.toggle("open", on); m.setAttribute("aria-hidden", !on);
  }
  function printPdf() {
    toast("Pilih “Save as PDF / Simpan sebagai PDF” dalam tetingkap cetak.", 4000);
    setTimeout(() => window.print(), 350);
  }

  btn("bPrev").addEventListener("click", prev);
  btn("bNext").addEventListener("click", next);
  btn("bAuto").addEventListener("click", () => setAutoplay(!state.autoplay));
  btn("bAnim").addEventListener("click", () => setPaused(!state.paused));
  btn("bMotion").addEventListener("click", () => { setReduced(!state.reduced); toast(state.reduced ? "Mod kurang gerakan: AKTIF" : "Mod kurang gerakan: TIDAK AKTIF"); });
  btn("bSound").addEventListener("click", () => setSound(!state.sound));
  btn("bFull").addEventListener("click", fullscreen);
  btn("bPrint").addEventListener("click", printPdf);
  btn("bMenu").addEventListener("click", () => toggleMenu());
  btn("bMenuClose").addEventListener("click", () => toggleMenu(false));

  /* butang CTA */
  const C = CFG.contact || {};
  const waUrl = () => C.whatsappNumber ? `https://wa.me/${C.whatsappNumber}?text=${encodeURIComponent(C.whatsappMessage || "")}` : "";
  const notSet = what => toast(`Pautan ${what} belum dikemas kini. Sila isi maklumat dalam js/config.js.`, 4200);
  const open = url => window.open(url, "_blank", "noopener");
  $$("[data-action]").forEach(b => b.addEventListener("click", () => {
    audio.click();
    switch (b.dataset.action) {
      case "book": CFG.bookingUrl ? open(CFG.bookingUrl) : waUrl() ? open(waUrl()) : notSet("tempahan"); break;
      case "programmes": goTo(slides.findIndex(s => s.classList.contains("s7"))); break;
      case "download": printPdf(); break;
      case "contact": C.email ? (location.href = `mailto:${C.email}?subject=${encodeURIComponent("Pertanyaan Latihan — UD Creative Empire")}`) : C.website ? open(C.website) : notSet("hubungan"); break;
      case "whatsapp": waUrl() ? open(waUrl()) : notSet("WhatsApp"); break;
    }
  }));

  /* papan kekunci */
  addEventListener("keydown", e => {
    if (e.target.closest && e.target.closest("input,textarea")) return;
    const k = e.key;
    if (["ArrowRight", "PageDown", "ArrowDown"].includes(k)) { e.preventDefault(); next(); }
    else if (["ArrowLeft", "PageUp", "ArrowUp"].includes(k)) { e.preventDefault(); prev(); }
    else if (k === "Home") goTo(0);
    else if (k === "End") goTo(N - 1);
    else if (k === " ") { e.preventDefault(); setAutoplay(!state.autoplay); }
    else if (/^[pP]$/.test(k)) setPaused(!state.paused);
    else if (/^[fF]$/.test(k)) fullscreen();
    else if (/^[sS]$/.test(k)) setSound(!state.sound);
    else if (/^[rR]$/.test(k)) btn("bMotion").click();
    else if (/^[mM]$/.test(k)) toggleMenu();
    else if (k === "Escape") toggleMenu(false);
    else if (/^[1-9]$/.test(k)) goTo(+k - 1);
    else if (k === "0") goTo(9);
    wake();
  });

  /* sentuhan: leret untuk navigasi */
  let tx0 = null, ty0 = null;
  $("#viewport").addEventListener("touchstart", e => { if (e.target.closest(".car-view")) return; tx0 = e.touches[0].clientX; ty0 = e.touches[0].clientY; }, { passive: true });
  $("#viewport").addEventListener("touchend", e => {
    if (tx0 === null) return;
    const dx = e.changedTouches[0].clientX - tx0, dy = e.changedTouches[0].clientY - ty0; tx0 = null;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.3) (dx < 0 ? next : prev)();
  });

  /* sembunyi kawalan bila tidak aktif */
  let idleT;
  function wake() {
    document.body.classList.remove("idle");
    clearTimeout(idleT);
    idleT = setTimeout(() => { if (!$("#menu").classList.contains("open")) document.body.classList.add("idle"); }, 3500);
  }
  ["pointermove", "pointerdown", "touchstart"].forEach(ev => addEventListener(ev, wake, { passive: true }));

  /* parallax tetikus & kad 3D */
  let px = 0, py = 0;
  addEventListener("pointermove", e => {
    if (e.pointerType !== "mouse" || state.reduced) return;
    px = e.clientX / innerWidth - .5; py = e.clientY / innerHeight - .5;
    $$(".slide.active .depth").forEach(el => { const d = +el.dataset.depth || 10; el.style.transform = `translate3d(${-px * d * 2}px,${-py * d * 2}px,0)`; });
  });
  stage.addEventListener("pointermove", e => {
    if (e.pointerType !== "mouse" || state.reduced) return;
    const t = e.target.closest(".tilt"); if (!t) return;
    const r = t.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
    t.style.transform = `perspective(900px) rotateY(${x * 10}deg) rotateX(${-y * 10}deg) translateZ(10px)`;
  });
  stage.addEventListener("pointerout", e => { const t = e.target.closest(".tilt"); if (t && !t.contains(e.relatedTarget)) t.style.transform = ""; });

  /* cetak */
  let wasPortrait = false;
  addEventListener("beforeprint", () => { wasPortrait = root.classList.contains("portrait"); root.classList.remove("portrait"); });
  addEventListener("afterprint", () => { if (wasPortrait) root.classList.add("portrait"); layout(); });

  addEventListener("resize", () => { layout(); bg.resize(); carousel.refresh(); });
  matchMedia("(prefers-reduced-motion: reduce)").addEventListener?.("change", e => setReduced(e.matches));

  /* ---------------- gelung utama ---------------- */
  function loop(ts) {
    const dt = state.lastTs ? Math.min(ts - state.lastTs, 100) : 16;
    state.lastTs = ts;
    if (!state.paused && !document.hidden) {
      state.slideTime += dt;
      if (!state.reduced) { bg.step(dt); bg.draw(); }
      carousel.tick(state.slideTime);
      if (state.autoplay) {
        updateProgress();
        if (state.slideTime - state.autoStart >= +slides[state.i].dataset.dur) next();
      }
    }
    requestAnimationFrame(loop);
  }

  /* ---------------- MOD RENDER VIDEO (deterministik) ---------------- */
  const timeline = (() => {
    let t = 0;
    return slides.map(s => { const d = +s.dataset.rdur; const o = { start: t, dur: d }; t += d; return o; });
  })();
  const TOTAL = timeline.reduce((a, b) => a + b.dur, 0);
  let rLast = 0;
  function renderFrame(tMs) {
    let k = timeline.findIndex(x => tMs < x.start + x.dur); if (k < 0) k = N - 1;
    const local = tMs - timeline[k].start;
    if (k !== state.i || !slides[k].classList.contains("active")) {
      slides.forEach(s => s.classList.remove("active", "leaving"));
      state.i = k; slides[k].classList.add("active");
      if (slides[k].classList.contains("s7")) carousel.reset();
      if (k === 0) bg.form();
    }
    const anims = document.getAnimations();
    anims.forEach(a => {
      a.pause();
      const owner = a.effect && a.effect.target;
      const inSlide = owner && owner.closest && owner.closest(".slide");
      a.currentTime = inSlide ? local : tMs;
    });
    carousel.tick(local);
    const steps = Math.max(1, Math.round((tMs - rLast) / 16.67));
    for (let s = 0; s < steps; s++) bg.step(Math.min(16.67, (tMs - rLast) / steps || 16.67));
    rLast = tMs; bg.draw();
    // fade antara babak
    const F = 380, dur = timeline[k].dur;
    let o = 0;
    if (k === 0 && local < 900) o = 1 - local / 900;
    else if (k > 0 && local < F) o = 1 - local / F;
    if (k < N - 1 && local > dur - F) o = Math.max(o, (local - (dur - F)) / F);
    if (k === N - 1 && local > dur - 1400) o = Math.max(o, (local - (dur - 1400)) / 1400);
    $(".render-fade").style.opacity = clamp(o, 0, 1);
    return { slide: k + 1, total: TOTAL };
  }

  /* ---------------- mula ---------------- */
  applyConfig();
  splitText();
  buildEcoSpokes();
  layout();
  bg.resize();
  setReduced(state.reduced);

  if (RENDER) {
    root.classList.add("render");
    state.reduced = false; root.classList.remove("rm");
    window.__render = { total: TOTAL, frame: renderFrame, ready: document.fonts.ready };
    renderFrame(0);
  } else {
    const fromHash = parseInt(location.hash.slice(1), 10);
    const startAt = clamp(+(params.get("slide") || fromHash || 1) - 1, 0, N - 1);
    state.i = startAt;
    slides[startAt].classList.add("active");
    updateHud();
    document.fonts.ready.then(() => { if (startAt === 0) bg.form(); });
    if (params.get("autoplay") === "1") setAutoplay(true);
    wake();
    requestAnimationFrame(loop);
  }
})();
