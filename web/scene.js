/*
 * scene.js: the living scene behind every page in a theme that has one (Valley; Zac's video, 2026-12-30: "complete,
 * fluid, smart"). A mountain valley at dusk drawn by the graphics card from noise alone (WebGL, no library, no
 * picture, nothing downloaded): snow-dusted walls either side, far peaks, layers of mist that drift, a few motes.
 * It follows the hour (dawn, day, dusk, night) and darkens toward the foot, where the panels sit.
 *
 *   MIAScene.show(name)   draws it (once per page); MIAScene.hide() takes it away
 *
 * It costs little on purpose: drawn at part resolution and about 24 frames a second, one still frame under reduced
 * motion, light effects or battery, stopped while the page is hidden, and gone with no effects, high contrast or no
 * WebGL (the theme's own backdrop gradient is under it).
 */
(function () {
  "use strict";
  const VERT = "attribute vec2 p; void main(){ gl_Position = vec4(p, 0.0, 1.0); }";
  const FRAG = `
precision highp float;
uniform vec2 u_size; uniform float u_time; uniform vec3 u_top, u_low, u_mist, u_rock; uniform float u_snow, u_stars;
float hash(vec2 p){ vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y); }
float fbm(vec2 p){ float v = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ v += a*noise(p); p = mat2(1.6,1.2,-1.2,1.6)*p; a *= 0.5; } return v; }
float ridged(vec2 p){ float v = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ v += a*(1.0-abs(2.0*noise(p)-1.0)); p = mat2(1.7,1.1,-1.1,1.7)*p; a *= 0.5; } return v; }
// one range: its skyline height at x
float line(float x, float seed, float rough){ return (ridged(vec2(x*rough + seed, seed*1.7)) - 0.5); }
vec3 range(vec3 col, vec2 q, float sky, float seed, float haze, float snow){
  float depth = sky - q.y; if (depth < 0.0) return col;
  // relief: the same rock a step toward the light, so each rib has a lit side and a dark one
  vec2 r = vec2(q.x*5.2 + seed + 0.10*sin(q.y*21.0), q.y*3.1 - q.x*0.8 + seed);
  float face = ridged(r), lee = ridged(r + vec2(0.055, 0.045));
  float fine = fbm(vec2(q.x*30.0 + seed, q.y*24.0 + face*2.0)), lee2 = fbm(vec2(q.x*30.0 + seed + 0.5, q.y*24.0 + 0.4 + face*2.0));
  float lit = clamp(0.42 + 2.6*(face - lee) + 0.9*(fine - lee2), 0.0, 1.0);
  vec3 rock = u_rock * (0.30 + 1.25*lit);
  // snow lies on the ledges and toward the top, and is bright only where the light reaches it
  float cap = smoothstep(0.44, 0.60, fine*0.62 + face*0.42 - depth*0.55) * snow;
  rock = mix(rock, (u_low*0.75 + u_mist*0.55) * (0.50 + 0.85*lit), cap*0.85);
  rock = mix(rock, u_mist, haze);
  return mix(col, rock, smoothstep(0.0, 0.004, depth));
}
void main(){
  vec2 uv = gl_FragCoord.xy / u_size; float asp = u_size.x / u_size.y;
  vec2 q = vec2((uv.x-0.5)*max(asp, 0.9), uv.y); float t = u_time;
  vec3 col = mix(u_low, u_top, smoothstep(0.42, 1.0, uv.y));
  col += 0.05*(fbm(vec2(q.x*2.0 + t*0.006, q.y*5.0)) - 0.45) * vec3(0.9,1.0,1.15);
  vec2 cell = floor(gl_FragCoord.xy/3.0); float star = step(0.9975, hash(cell)) * smoothstep(0.62, 0.95, uv.y);
  col += star * u_stars * (0.5 + 0.5*sin(t*0.7 + hash(cell+3.0)*40.0));
  // far peaks, then the two walls of the valley
  float far = 0.60 + 0.20*line(q.x, 3.1, 2.1) + 0.05*cos(q.x*3.0);
  col = range(col, q, far, 7.0, 0.40, u_snow);
  float mid = 0.42 + 0.26*smoothstep(0.02, 0.75, abs(q.x-0.05)) + 0.17*line(q.x, 9.4, 2.7);
  col = range(col, q, mid, 21.0, 0.20, u_snow*0.9);
  float m1 = fbm(vec2(q.x*1.7 - t*0.018, q.y*5.0 + t*0.004) + 4.0);
  col = mix(col, u_mist, smoothstep(0.62, 0.36, uv.y)*smoothstep(0.30, 0.72, m1)*0.85);
  float left = 0.30 + 0.62*smoothstep(-0.18, -0.62, q.x) + 0.11*line(q.x, 14.2, 3.4);
  float right = 0.24 + 0.60*smoothstep(0.26, 0.86, q.x) + 0.11*line(q.x, 31.7, 3.1);
  col = range(col, q, max(left, right), 40.0, 0.05, u_snow*0.65);
  // mist pooled on the valley floor, in two sheets moving against each other
  float m2 = fbm(vec2(q.x*1.3 + t*0.024, q.y*7.0 - t*0.005) + 11.0);
  float m3 = fbm(vec2(q.x*2.4 - t*0.034, q.y*9.0) + 27.0);
  float pool = exp(-pow((uv.y - 0.33 - 0.03*sin(q.x*2.0 + t*0.03))/0.13, 2.0));
  col = mix(col, u_mist*1.06, clamp(pool*(0.25 + 1.05*m2), 0.0, 0.92));
  col = mix(col, u_mist*0.82, smoothstep(0.30, 0.05, uv.y)*smoothstep(0.35, 0.8, m3)*0.45);
  // the tree line at the foot
  float tree = 0.10 + 0.035*fbm(vec2(q.x*7.0, 2.0)) + 0.030*abs(fract(q.x*34.0 + noise(vec2(q.x*20.0,1.0))) - 0.5)*noise(vec2(q.x*11.0, 5.0));
  col = mix(col, u_rock*0.22, smoothstep(tree+0.012, tree-0.006, uv.y)*0.9);
  // motes rising
  for (int i = 0; i < 9; i++){ float n = float(i); vec2 m = vec2(hash(vec2(n, 1.0))*asp - asp*0.5 + 0.03*sin(t*0.2 + n), fract(hash(vec2(n, 2.0)) + t*0.006*(0.5 + hash(vec2(n, 3.0)))));
    col += 0.35*smoothstep(0.0022, 0.0, length(vec2(uv.x*asp - asp*0.5, uv.y) - m))*(0.6 + 0.4*sin(t + n)); }
  col *= mix(0.62, 1.0, smoothstep(0.0, 0.5, uv.y));   // the foot is where the panels sit
  col *= 1.0 - 0.20*pow(abs(uv.x-0.5)*2.0, 3.0);
  // words sit on this: its light eases off toward a ceiling, so white reads at noon as it does at dusk (H-0107)
  float lum = dot(col, vec3(0.2126, 0.7152, 0.0722)), knee = 0.24, top = 0.40;
  if (lum > knee) col *= (knee + (top - knee)*(1.0 - exp(-(lum - knee)/(top - knee))))/lum;
  col += (hash(gl_FragCoord.xy + fract(t)) - 0.5)/255.0*1.5;  // no banding in the dark sky
  gl_FragColor = vec4(col, 1.0);
}`;
  // The light by the hour: [sky top, sky low, mist, rock], how white the snow is, and the stars.
  const LIGHT = [
    { h: 0, top: [.035, .055, .12], low: [.10, .15, .27], mist: [.17, .23, .36], rock: [.085, .11, .18], snow: .45, stars: .55 },
    { h: 5.5, top: [.06, .09, .19], low: [.20, .24, .38], mist: [.24, .30, .44], rock: [.11, .14, .22], snow: .55, stars: .25 },
    { h: 7.5, top: [.22, .31, .48], low: [.62, .56, .60], mist: [.50, .54, .65], rock: [.20, .23, .32], snow: .85, stars: 0 },
    { h: 12, top: [.25, .38, .56], low: [.55, .65, .76], mist: [.55, .63, .73], rock: [.21, .26, .34], snow: .95, stars: 0 },
    { h: 17, top: [.21, .30, .48], low: [.57, .56, .66], mist: [.46, .52, .66], rock: [.17, .21, .31], snow: .85, stars: 0 },
    { h: 19, top: [.10, .15, .29], low: [.31, .37, .54], mist: [.33, .41, .57], rock: [.12, .155, .25], snow: .7, stars: .08 },
    { h: 22, top: [.045, .07, .15], low: [.13, .19, .33], mist: [.20, .27, .41], rock: [.09, .12, .20], snow: .5, stars: .5 },
    { h: 24, top: [.035, .055, .12], low: [.10, .15, .27], mist: [.17, .23, .36], rock: [.085, .11, .18], snow: .45, stars: .55 },
  ];
  /** The light at an hour (0 to 24, with its minutes), blended between the two set hours around it. */
  function lightAt(hour) {
    const i = Math.max(1, LIGHT.findIndex((l) => l.h >= hour));
    const a = LIGHT[i - 1], b = LIGHT[i], k = (hour - a.h) / (b.h - a.h || 1);
    const mix = (x, y) => Array.isArray(x) ? x.map((v, n) => v + (y[n] - v) * k) : x + (y - x) * k;
    return { top: mix(a.top, b.top), low: mix(a.low, b.low), mist: mix(a.mist, b.mist), rock: mix(a.rock, b.rock),
      snow: mix(a.snow, b.snow), stars: mix(a.stars, b.stars) };
  }

  let layer = null, gl = null, at = {}, timer = 0, frame = 0, battery = false;
  const FPS = 24, EDGE = 1280;  // the longest side drawn; the page scales it up, and mist hides the difference
  const calm = window.matchMedia ? matchMedia("(prefers-reduced-motion: reduce)") : { matches: false };
  const root = document.documentElement;
  const fixedHour = parseFloat(new URLSearchParams(location.search).get("hour"));  // ?hour=19 to look at another light

  function still() {
    return calm.matches || battery || root.dataset.effects === "light" || root.dataset.generating === "1"
      || (root.dataset.ambientHeld || "").includes("easing");
  }
  function compile(kind, source) {
    const s = gl.createShader(kind);
    gl.shaderSource(s, source); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) || "shader");
    return s;
  }
  function setup() {
    gl = layer.getContext("webgl", { antialias: false, alpha: false, powerPreference: "low-power" });
    if (!gl) return false;
    const prog = gl.createProgram();
    gl.attachShader(prog, compile(gl.VERTEX_SHADER, VERT));
    gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, FRAG));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return false;
    gl.useProgram(prog);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const p = gl.getAttribLocation(prog, "p");
    gl.enableVertexAttribArray(p); gl.vertexAttribPointer(p, 2, gl.FLOAT, false, 0, 0);
    ["size", "time", "top", "low", "mist", "rock", "snow", "stars"].forEach((n) => { at[n] = gl.getUniformLocation(prog, "u_" + n); });
    return true;
  }
  function size() {
    const k = Math.min(1, EDGE / Math.max(innerWidth, innerHeight));
    const w = Math.max(2, Math.round(innerWidth * k)), h = Math.max(2, Math.round(innerHeight * k));
    if (layer.width !== w || layer.height !== h) { layer.width = w; layer.height = h; }
    gl.viewport(0, 0, w, h);
  }
  function draw() {
    if (!layer || !gl || gl.isContextLost()) return;
    size();
    const d = new Date(), l = lightAt(fixedHour >= 0 && fixedHour <= 24 ? fixedHour : d.getHours() + d.getMinutes() / 60);
    gl.uniform2f(at.size, layer.width, layer.height);
    // the clock, not the page's age, so the mist carries on from one page to the next instead of starting over
    gl.uniform1f(at.time, (Date.now() / 1000) % 3600);
    ["top", "low", "mist", "rock"].forEach((n) => gl.uniform3fv(at[n], l[n]));
    gl.uniform1f(at.snow, l.snow); gl.uniform1f(at.stars, l.stars);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  function run() {
    clearTimeout(timer); cancelAnimationFrame(frame);
    if (!layer || document.hidden) return;
    frame = requestAnimationFrame(() => {
      draw();
      layer.dataset.ready = "1";
      timer = setTimeout(run, still() ? 60000 : 1000 / FPS);  // held still, it's redrawn once a minute for the light
    });
  }

  function show() {
    if (layer) return;
    layer = document.createElement("canvas");
    layer.className = "theme-scene";
    layer.setAttribute("aria-hidden", "true");
    let ok = false;
    try { ok = setup(); } catch (e) { console.warn("MIA's scene couldn't be drawn:", e.message); }
    if (!ok) { layer = null; gl = null; return; }
    layer.addEventListener("webglcontextlost", (e) => { e.preventDefault(); hide(); });
    (document.body || root).prepend(layer);
    run();
  }
  function hide() {
    clearTimeout(timer); cancelAnimationFrame(frame);
    if (layer) layer.remove();
    layer = null; gl = null;
  }
  document.addEventListener("visibilitychange", run);
  addEventListener("resize", run);
  if (calm.addEventListener) calm.addEventListener("change", run);
  new MutationObserver(run).observe(root, { attributes: true, attributeFilter: ["data-effects", "data-generating"] });
  if (navigator.getBattery) navigator.getBattery().then((b) => {
    const watch = () => { battery = !b.charging; run(); };
    b.addEventListener("chargingchange", watch); watch();
  }).catch(() => { /* no battery to read */ });
  window.MIAScene = { show, hide, lightAt };
})();
