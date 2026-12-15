/* KJ Design V4: shared helpers for the three signature prototypes (plain JS, no libraries). */
(function () {
  var clamp = function (x, a, b) { a = a == null ? 0 : a; b = b == null ? 1 : b; return Math.min(b, Math.max(a, x)); };
  var lerp = function (a, b, t) { return a + (b - a) * t; };
  var ease = function (t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
  var easeOut = function (t) { return 1 - Math.pow(1 - t, 3); };
  var seg = function (p, a, b) { return clamp((p - a) / (b - a)); };
  var RM = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Scroll "track": a tall element that contains a sticky stage. cb receives smoothed progress 0..1.
  function track(el, cb) {
    var target = 0, cur = 0, api = {};
    function measure() { var r = el.getBoundingClientRect(); target = clamp(-r.top / Math.max(1, r.height - innerHeight)); }
    function loop() {
      measure();
      cur += (target - cur) * (RM ? 1 : .12); if (Math.abs(target - cur) < .0004) cur = target;
      cb(cur); requestAnimationFrame(loop);
    }
    api.jump = function (p) { var r = el.getBoundingClientRect(); window.scrollTo({top: scrollY + r.top + p * (r.height - innerHeight), behavior: RM ? 'auto' : 'smooth'}); };
    api.get = function () { return cur; };
    loop(); return api;
  }

  // Register a drawing so it sits exactly on the model's elevation view.
  // cfg: image pixel of the model's left edge (x0), first-floor line (y0) and pixels per foot (s), all measured on the Revit sheet.
  function register(stage, img, cfg) {
    var b = stage.box, c = stage.center;
    var a = stage.project(b.min.x, 0, c.z), d = stage.project(b.min.x + 1, 0, c.z);
    var k = (d[0] - a[0]) / cfg.s;
    img.style.left = (a[0] - cfg.x0 * k) + 'px'; img.style.top = (a[1] - cfg.y0 * k) + 'px'; img.style.width = (cfg.w * k) + 'px';
    return k;
  }
  // Put an element at a model coordinate (feet). Elevation view looks down -z, x runs left to right.
  function place(stage, el, X, Y, Z) {
    var c = stage.center, pt = stage.project(X, Y, Z == null ? c.z : Z);
    el.style.left = pt[0] + 'px'; el.style.top = pt[1] + 'px';
  }
  function show(sel, on) { document.querySelectorAll(sel).forEach(function (e) { e.classList.toggle('on', !!on); }); }

  // Header: becomes solid after the first screen; mobile menu.
  function chrome() {
    var h = document.querySelector('.hd'); if (!h) return;
    var f = function () { h.classList.toggle('solid', scrollY > 24); }; f(); addEventListener('scroll', f, {passive: true});
  }
  window.KJC = { clamp: clamp, lerp: lerp, ease: ease, easeOut: easeOut, seg: seg, RM: RM, track: track, register: register, place: place, show: show, chrome: chrome,
    SHEET: {x0: 30, y0: 706, s: 28.7, w: 1920},
    LEVELS: [ // read from the Revit sheet A6 (south elevation); feet above first floor
      {y: 19 + 2.875 / 12, t: "19′‑2⅞″", n: 'Roof bearing'},
      {y: 10 + 1.75 / 12, t: "10′‑1¾″", n: 'Second floor'},
      {y: 0, t: "0′‑0″", n: 'First floor'},
      {y: -(1 + 2.125 / 12), t: "−1′‑2⅛″", n: 'Top of foundation'},
      {y: -(5 + 1.125 / 12), t: "−5′‑1⅛″", n: 'Bottom of footing'}
    ] };
})();
