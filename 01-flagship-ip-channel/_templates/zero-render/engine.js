/* Cutaway Lab — deterministic seek engine.
   Every beat registers render functions of absolute time t (seconds).
   window.seekTo(t) re-renders the whole frame state — no rAF, no CSS transitions. */
(function () {
  const R = [];
  window.registerRenderer = function (fn) { R.push(fn); };

  window.seekTo = function (t) {
    for (let i = 0; i < R.length; i++) R[i](t);
    // scrub any CSS/WAAPI animations deterministically (beats should have none,
    // but this guarantees paused state matches t if used)
    const anims = document.getAnimations ? document.getAnimations() : [];
    for (const a of anims) {
      try { a.pause(); a.currentTime = t * 1000; } catch (e) {}
    }
  };

  // ---------- easing ----------
  window.clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  window.lerp = (a, b, p) => a + (b - a) * p;
  window.norm = (t, t0, t1) => clamp((t - t0) / (t1 - t0), 0, 1);
  window.easeOutCubic = p => 1 - Math.pow(1 - p, 3);
  window.easeInCubic = p => p * p * p;
  window.easeInOutCubic = p => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
  window.easeInOutSine = p => -(Math.cos(Math.PI * p) - 1) / 2;
  window.easeOutExpo = p => (p >= 1 ? 1 : 1 - Math.pow(2, -10 * p));
  window.easeOutBack = p => { const c = 1.70158; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };

  // windowed segment: progress of t between t0..t1 with easing
  window.seg = function (t, t0, t1, ease) {
    const p = norm(t, t0, t1);
    return (ease || easeOutCubic)(p);
  };

  // ---------- deterministic pulse / flicker ----------
  window.pulse = (t, hz, phase) => 0.5 + 0.5 * Math.sin(2 * Math.PI * hz * t + (phase || 0));
  window.flicker2hz = t => (pulse(t, 2) > 0.5 ? 1 : 0.25);

  // ---------- odometer ----------
  window.odometer = function (t, t0, t1, from, to, decimals, pad) {
    const p = easeOutCubic(norm(t, t0, t1));
    const v = lerp(from, to, p);
    let s = decimals > 0 ? v.toFixed(decimals) : Math.round(v).toString();
    if (pad) s = s.padStart(pad, "0");
    return s;
  };

  // thousands separators
  window.fmt = n => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");

  // stepped ratchet (for crack growth etc.)
  window.steps = function (t, t0, stepSec, values) {
    const idx = clamp(Math.floor((t - t0) / stepSec), 0, values.length - 1);
    return values[idx];
  };

  // micro-shake: returns [dx, dy] in px for n-frame bursts
  window.shake = function (t, t0, frames) {
    const dt = (t - t0) * 24;
    if (dt < 0 || dt > frames) return [0, 0];
    const d = (1 - dt / frames) * 7;
    const s = Math.sin(dt * 12.9898) * 43758.5453;
    const s2 = Math.sin(dt * 78.233) * 12345.6789;
    return [d * (s - Math.floor(s) - 0.5) * 2, d * (s2 - Math.floor(s2) - 0.5) * 2];
  };

  // ---------- text reveal helpers ----------
  window.setWidthPct = function (el, p) { el.style.width = (p * 100).toFixed(2) + "%"; };
  window.setOpacity = function (el, o) { el.style.opacity = clamp(o, 0, 1).toFixed(3); };
  window.setTransform = function (el, s) { el.style.transform = s; };

  // typewriter reveal (chars shown)
  window.typewriter = function (t, t0, cps, str) {
    const n = Math.floor((t - t0) * cps);
    return str.slice(0, clamp(n, 0, str.length));
  };

  // ---------- Video-as-Code Upgrades (Spring Physics, Camera Rig, Blink) ----------
  window.spring = function (t, t0, stiffness, damping) {
    const dt = t - (t0 || 0);
    if (dt <= 0) return 0;
    const w0 = Math.sqrt(stiffness || 180);
    const zeta = (damping || 16) / (2 * w0);
    if (zeta < 1) {
      const wd = w0 * Math.sqrt(1 - zeta * zeta);
      return 1 - Math.exp(-zeta * w0 * dt) * (Math.cos(wd * dt) + (zeta * w0 / wd) * Math.sin(wd * dt));
    }
    return 1 - Math.exp(-w0 * dt) * (1 + w0 * dt);
  };

  window.cam = function (t, dur, zoomFrom, zoomTo, panX, panY) {
    const p = easeInOutSine(clamp(t / Math.max(0.01, dur), 0, 1));
    const s = lerp(zoomFrom || 1.0, zoomTo || 1.08, p);
    const x = lerp(0, panX || 0, p);
    const y = lerp(0, panY || 0, p);
    return `scale(${s.toFixed(4)}) translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
  };

  window.blinkScaleY = function (t, period) {
    const mod = t % (period || 3.8);
    return (mod > 3.65 && mod < 3.78) ? 0.12 : 1.0;
  };
})();
