// World Models Stockholm: live 3D stage.
// One particle cloud that changes shape as you scroll:
//   "galaxy"  (hero)   the raw, unstructured universe of data
//   "world"   (#what)  the model's internal world: a living terrain, with an agent
//                      and its predicted future path drawn ahead of it
//   "globe"   (#join)  the community: a planet with Stockholm lit up
// Same contract as glasslatch.com: html.gl-ready when live, html.no-webgl shows the poster,
// sections carry data-shot, reduced motion and save-data are respected.
import {
  WebGLRenderer, Scene, PerspectiveCamera, BufferGeometry, BufferAttribute,
  ShaderMaterial, Points, CustomBlending, AddEquation, OneFactor, ZeroFactor, Vector3, Color,
} from "three";

const TAU = Math.PI * 2;
// add light into the canvas without touching its alpha, so the CSS sky behind shows through cleanly
const GLOW = { transparent: true, depthWrite: false, blending: CustomBlending, blendEquation: AddEquation,
  blendSrc: OneFactor, blendDst: OneFactor, blendSrcAlpha: OneFactor, blendDstAlpha: OneFactor };

// ---------- deterministic random ----------
let seed = 20261218;
const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
const gauss = () => {
  let u = 0, v = 0;
  while (u === 0) u = rnd();
  while (v === 0) v = rnd();
  return Math.sqrt(-2 * Math.log(u)) * Math.cos(TAU * v);
};

// terrain height, kept identical to the GLSL version below
function height(x, z, t) {
  const r = Math.hypot(x, z);
  const fall = Math.max(0, 1 - Math.pow(r / 3.4, 3));
  return fall * (
    0.42 * Math.sin(x * 1.15 + t * 0.35) * Math.cos(z * 0.95 - t * 0.28) +
    0.16 * Math.sin(x * 2.6 - t * 0.55 + z * 1.9) +
    0.07 * Math.cos(z * 4.1 + t * 0.8 + x * 0.6)
  );
}
const HEIGHT_GLSL = `
float terrain(vec2 p, float t){
  float r = length(p);
  float fall = max(0.0, 1.0 - pow(r / 3.4, 3.0));
  return fall * (
    0.42 * sin(p.x * 1.15 + t * 0.35) * cos(p.y * 0.95 - t * 0.28) +
    0.16 * sin(p.x * 2.6 - t * 0.55 + p.y * 1.9) +
    0.07 * cos(p.y * 4.1 + t * 0.8 + p.x * 0.6)
  );
}`;

// ---------- shapes ----------
function buildCloud(n) {
  const gal = new Float32Array(n * 3);
  const wor = new Float32Array(n * 3);
  const glo = new Float32Array(n * 3);
  const rnds = new Float32Array(n * 2);

  for (let i = 0; i < n; i++) {
    const k = i * 3;
    // galaxy: bulge + three arms
    if (rnd() < 0.14) {
      const r = Math.abs(gauss()) * 0.38;
      const a = rnd() * TAU, b = Math.acos(2 * rnd() - 1);
      gal[k] = r * Math.sin(b) * Math.cos(a);
      gal[k + 1] = r * Math.cos(b) * 0.55;
      gal[k + 2] = r * Math.sin(b) * Math.sin(a);
    } else {
      const r = 0.3 + Math.pow(rnd(), 0.75) * 3.3;
      const arm = Math.floor(rnd() * 3);
      const spread = gauss() * (0.16 + r * 0.07);
      const a = r * 1.45 + arm * (TAU / 3) + spread;
      gal[k] = Math.cos(a) * r + gauss() * 0.05;
      gal[k + 1] = gauss() * 0.06 * (1.3 - r / 4);
      gal[k + 2] = Math.sin(a) * r + gauss() * 0.05;
    }

    // world: a disc of terrain, 62% on grid lines so it reads as a model, not dust
    let x, z;
    do {
      if (rnd() < 0.62) {
        const step = 0.26;
        const line = Math.round((rnd() * 6.8 - 3.4) / step) * step;
        const along = rnd() * 6.8 - 3.4;
        if (rnd() < 0.5) { x = line; z = along; } else { x = along; z = line; }
      } else {
        x = rnd() * 6.8 - 3.4; z = rnd() * 6.8 - 3.4;
      }
    } while (Math.hypot(x, z) > 3.4);
    let wy = 0;
    if (rnd() < 0.3) {
      // the island's underside: a rocky cone tapering to a point, so the world floats
      const f = Math.pow(rnd(), 1.15);              // 0 just under the surface .. 1 the tip
      const shrink = Math.pow(1 - f, 1.25) * (0.92 + rnd() * 0.08);
      x *= shrink; z *= shrink;
      wy = -(0.06 + f * 1.9) + gauss() * 0.04;
    }
    wor[k] = x; wor[k + 1] = wy; wor[k + 2] = z;

    // globe: latitude rings + longitude lines + scatter
    const R = 1.55;
    let lat, lon;
    const p = rnd();
    if (p < 0.34) { lat = (Math.round((rnd() * 150 - 75) / 15) * 15) * Math.PI / 180; lon = rnd() * TAU; }
    else if (p < 0.6) { lon = Math.round(rnd() * 12) * (TAU / 12); lat = Math.asin(2 * rnd() - 1); }
    else { lat = Math.asin(2 * rnd() - 1); lon = rnd() * TAU; }
    glo[k] = R * Math.cos(lat) * Math.cos(lon);
    glo[k + 1] = R * Math.sin(lat);
    glo[k + 2] = R * Math.cos(lat) * Math.sin(lon);

    rnds[i * 2] = rnd();
    rnds[i * 2 + 1] = rnd();
  }
  const g = new BufferGeometry();
  g.setAttribute("position", new BufferAttribute(gal, 3));
  g.setAttribute("aWorld", new BufferAttribute(wor, 3));
  g.setAttribute("aGlobe", new BufferAttribute(glo, 3));
  g.setAttribute("aRnd", new BufferAttribute(rnds, 2));
  return g;
}

const cloudVert = `
${HEIGHT_GLSL}
attribute vec3 aWorld;
attribute vec3 aGlobe;
attribute vec2 aRnd;
uniform float uTime, uM1, uM2, uPx, uSize;
varying vec3 vCol;
varying float vA;

vec3 rotY(vec3 p, float a){ float c = cos(a), s = sin(a); return vec3(c*p.x + s*p.z, p.y, -s*p.x + c*p.z); }

void main(){
  float d = aRnd.x * 0.45;
  float t1 = smoothstep(d, d + 0.55, uM1);
  float t2 = smoothstep(d, d + 0.55, uM2);

  // galaxy: differential rotation, inner stars faster
  float r = length(position.xz);
  vec3 g = rotY(position, uTime * (0.05 + 0.16 / (r + 0.6)));
  g = rotY(vec3(g.x, g.y, g.z), 0.0);
  // tilt the disc toward the viewer
  float ct = cos(0.42), st = sin(0.42);
  g = vec3(g.x, ct*g.y - st*g.z, st*g.y + ct*g.z);

  // world: living terrain
  vec3 w = aWorld;
  float rock = step(aWorld.y, -0.001);
  w.y = mix(terrain(w.xz, uTime), aWorld.y - 0.2, rock) - 0.35;
  // floating: the whole island slowly turns and hovers
  w = rotY(w, uTime * 0.09);
  w.y += sin(uTime * 0.7) * 0.28;
  // a gentle rocking tilt, like something hanging in space
  float tl = sin(uTime * 0.45) * 0.07; float ctl = cos(tl), stl = sin(tl);
  w = vec3(w.x, ctl*w.y - stl*w.z, stl*w.y + ctl*w.z);

  // globe: slow spin
  vec3 o = rotY(aGlobe, uTime * 0.08 + 1.2);

  vec3 p = mix(g, w, t1);
  p = mix(p, o, t2);

  // a little turbulence mid-transition so the change feels alive
  float mid = sin(t1 * 3.14159) + sin(t2 * 3.14159);
  p += mid * 0.35 * vec3(sin(aRnd.y * 40.0 + uTime), cos(aRnd.x * 37.0 + uTime * 1.3), sin(aRnd.x * 53.0 - uTime));

  vec4 mv = modelViewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * mv;

  // colour: cyan → violet → pink, keyed off a different property per shape
  vec3 cyan = vec3(0.37, 0.91, 1.0), violet = vec3(0.63, 0.48, 1.0), pink = vec3(1.0, 0.42, 0.84);
  float kg = clamp(r / 3.4 + aRnd.y * 0.25, 0.0, 1.0);
  float kw = mix(clamp((w.y + 0.75) / 0.95, 0.0, 1.0), 0.15 + 0.2 * aRnd.y, rock);
  float kb = clamp(0.5 + aGlobe.y / 3.1 + aRnd.y * 0.2, 0.0, 1.0);
  float k = mix(mix(kg, kw, t1), kb, t2);
  vec3 col = k < 0.5 ? mix(cyan, violet, k * 2.0) : mix(violet, pink, (k - 0.5) * 2.0);
  // bright galactic core
  col = mix(col, vec3(1.0, 0.95, 1.0), (1.0 - t1) * (1.0 - smoothstep(0.0, 0.6, r)) * 0.7);
  vCol = col;

  float tw = 0.75 + 0.25 * sin(uTime * (1.0 + aRnd.y * 2.0) + aRnd.x * 60.0);
  vA = tw * mix(0.75, 1.0, aRnd.y);
  gl_PointSize = uSize * uPx * (0.6 + aRnd.y * 0.9) / -mv.z;
}`;

const pointFrag = `
varying vec3 vCol;
varying float vA;
void main(){
  vec2 c = gl_PointCoord - 0.5;
  float d = length(c);
  float a = (1.0 - smoothstep(0.0, 0.5, d));
  a *= a;
  vec3 o = vCol * a * vA;
  gl_FragColor = vec4(o, max(o.r, max(o.g, o.b)));
}`;


// a second, distant galaxy that stays behind the island and the globe
function buildBgGalaxy(n) {
  const pos = new Float32Array(n * 3), r2 = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) {
    let x, y, z;
    if (rnd() < 0.12) {
      const r = Math.abs(gauss()) * 0.4, a = rnd() * TAU;
      x = Math.cos(a) * r; z = Math.sin(a) * r; y = gauss() * 0.08;
    } else {
      const r = 0.3 + Math.pow(rnd(), 0.75) * 3.3, arm = Math.floor(rnd() * 3);
      const a = r * 1.45 + arm * (TAU / 3) + gauss() * (0.16 + r * 0.07);
      x = Math.cos(a) * r + gauss() * 0.05; z = Math.sin(a) * r + gauss() * 0.05; y = gauss() * 0.05;
    }
    pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z;
    r2[i * 2] = rnd(); r2[i * 2 + 1] = rnd();
  }
  const g = new BufferGeometry();
  g.setAttribute("position", new BufferAttribute(pos, 3));
  g.setAttribute("aRnd", new BufferAttribute(r2, 2));
  return g;
}
const bgVert = `
attribute vec2 aRnd;
uniform float uTime, uPx, uFade;
varying vec3 vCol; varying float vA;
void main(){
  float r = length(position.xz);
  float a = uTime * (0.03 + 0.08 / (r + 0.6));
  float c = cos(a), s = sin(a);
  vec3 p = vec3(c*position.x + s*position.z, position.y, -s*position.x + c*position.z);
  vec4 mv = modelViewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * mv;
  vec3 cyan = vec3(0.37, 0.91, 1.0), violet = vec3(0.63, 0.48, 1.0), pink = vec3(1.0, 0.42, 0.84);
  float k = clamp(r / 3.4 + aRnd.y * 0.25, 0.0, 1.0);
  vec3 col = k < 0.5 ? mix(cyan, violet, k * 2.0) : mix(violet, pink, (k - 0.5) * 2.0);
  vCol = mix(col, vec3(1.0, 0.95, 1.0), (1.0 - smoothstep(0.0, 0.6, r)) * 0.6);
  vA = uFade * (0.8 + 0.4 * aRnd.y) * (0.75 + 0.25 * sin(uTime * (1.0 + aRnd.y * 2.0) + aRnd.x * 60.0));
  gl_PointSize = 40.0 * uPx * (0.6 + aRnd.y * 0.9) / -mv.z;
}`;

// the agent and its predicted future, plus the Stockholm beacon
const FX_N = 26;
const fxVert = `
attribute float aSize;
attribute vec3 aColor;
attribute float aAlpha;
uniform float uPx;
varying vec3 vCol; varying float vA;
void main(){
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mv;
  vCol = aColor; vA = aAlpha;
  gl_PointSize = aSize * uPx / -mv.z;
}`;

// ---------- camera shots ----------
const SHOTS = {
  galaxy: { pos: [0, 1.9, 7.2], target: [0, -0.15, 0], m1: 0, m2: 0, wideShift: 0 },
  world:  { pos: [0, 2.5, 6.3], target: [0, -0.9, 0], m1: 1, m2: 0, wideShift: -1.85 },
  globe:  { pos: [0, 0.5, 7.0], target: [0, 0.1, 0], m1: 1, m2: 1, wideShift: -1.6 },
};

function stockholm(R, spin) {
  const lat = 59.33 * Math.PI / 180, lon = 18.07 * Math.PI / 180;
  // same parametrisation as the globe points, then the same Y rotation
  const x = R * Math.cos(lat) * Math.cos(-lon), y = R * Math.sin(lat), z = R * Math.cos(lat) * Math.sin(-lon);
  const c = Math.cos(spin), s = Math.sin(spin);
  return new Vector3(c * x + s * z, y, -s * x + c * z);
}

async function start({ canvas, reducedMotion, mobile, onReady }) {
  const renderer = new WebGLRenderer({ canvas, antialias: false, alpha: true, powerPreference: "high-performance" });
  let dpr = Math.min(window.devicePixelRatio || 1, mobile ? 1.5 : 2);
  renderer.setClearColor(0x000000, 0);

  const scene = new Scene();
  const camera = new PerspectiveCamera(45, 1, 0.1, 60);

  const N = mobile ? 42000 : 95000;
  const cloudMat = new ShaderMaterial({
    vertexShader: cloudVert, fragmentShader: pointFrag,
    uniforms: { uTime: { value: 0 }, uM1: { value: 0 }, uM2: { value: 0 }, uPx: { value: dpr }, uSize: { value: mobile ? 26 : 22 } },
    ...GLOW,
  });
  const cloud = new Points(buildCloud(N), cloudMat);
  cloud.frustumCulled = false;
  scene.add(cloud);


  const bgMat = new ShaderMaterial({
    vertexShader: bgVert, fragmentShader: pointFrag,
    uniforms: { uTime: { value: 0 }, uPx: { value: dpr }, uFade: { value: 0 } }, ...GLOW,
  });
  const bg = new Points(buildBgGalaxy(mobile ? 16000 : 38000), bgMat);
  bg.frustumCulled = false;
  bg.position.set(0.3, -1.4, -6.5);
  bg.scale.setScalar(1.75);
  bg.rotation.set(1.05, 0, -0.35); // tilted towards the viewer so its spiral arms show
  scene.add(bg);

  // fx: index 0 = agent, 1..FX_N-1 = predicted future, last = Stockholm beacon
  const FX = FX_N + 1;
  const fxPos = new Float32Array(FX * 3), fxSize = new Float32Array(FX), fxCol = new Float32Array(FX * 3), fxA = new Float32Array(FX);
  const fxGeo = new BufferGeometry();
  fxGeo.setAttribute("position", new BufferAttribute(fxPos, 3));
  fxGeo.setAttribute("aSize", new BufferAttribute(fxSize, 1));
  fxGeo.setAttribute("aColor", new BufferAttribute(fxCol, 3));
  fxGeo.setAttribute("aAlpha", new BufferAttribute(fxA, 1));
  const fxMat = new ShaderMaterial({
    vertexShader: fxVert, fragmentShader: pointFrag, uniforms: { uPx: { value: dpr } },
    ...GLOW,
  });
  const fx = new Points(fxGeo, fxMat);
  fx.frustumCulled = false;
  scene.add(fx);
  const white = new Color(1, 0.97, 1), cyan = new Color(0.37, 0.91, 1), pink = new Color(1, 0.42, 0.84);

  const path = (s) => {
    const x = 2.3 * Math.sin(s * 0.53), z = 1.7 * Math.sin(s * 0.91 + 0.6);
    return [x, z];
  };

  function updateFx(time, worldness, globeness) {
    // agent + its imagined future: the core idea of a world model
    const s = time * 0.55;
    for (let i = 0; i < FX_N; i++) {
      const ahead = i * 0.11;
      const [x, z] = path(s + ahead);
      const rc = Math.cos(time * 0.09), rs = Math.sin(time * 0.09);
      fxPos[i * 3] = rc * x + rs * z;
      fxPos[i * 3 + 1] = height(x, z, time) - 0.35 + 0.08 + (i === 0 ? 0.04 : 0) + Math.sin(time * 0.7) * 0.28;
      fxPos[i * 3 + 2] = -rs * x + rc * z;
      const c = i === 0 ? white : cyan.clone().lerp(pink, i / FX_N);
      fxCol[i * 3] = c.r; fxCol[i * 3 + 1] = c.g; fxCol[i * 3 + 2] = c.b;
      const fade = i === 0 ? 1 : (1 - i / FX_N) * 0.9 * (0.6 + 0.4 * Math.sin(time * 4 - i * 0.7));
      fxA[i] = fade * worldness;
      fxSize[i] = i === 0 ? 300 : 120 + i * 7; // uncertainty grows the further ahead it predicts
    }
    // Stockholm beacon on the globe
    const b = FX_N;
    const p = stockholm(1.58, time * 0.08 + 1.2);
    fxPos[b * 3] = p.x; fxPos[b * 3 + 1] = p.y; fxPos[b * 3 + 2] = p.z;
    fxCol[b * 3] = 1; fxCol[b * 3 + 1] = 0.85; fxCol[b * 3 + 2] = 1;
    const facing = p.z > -0.2 ? 1 : 0.15;
    fxA[b] = globeness * facing * (0.75 + 0.25 * Math.sin(time * 3));
    fxSize[b] = 170 + 50 * Math.sin(time * 3);
    fxGeo.attributes.position.needsUpdate = true;
    fxGeo.attributes.aSize.needsUpdate = true;
    fxGeo.attributes.aColor.needsUpdate = true;
    fxGeo.attributes.aAlpha.needsUpdate = true;
  }

  // ----- layout -----
  let wide = window.innerWidth >= 900;
  function resize() {
    const w = canvas.clientWidth || window.innerWidth, h = canvas.clientHeight || window.innerHeight;
    wide = w >= 900;
    renderer.setPixelRatio(dpr);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    cloudMat.uniforms.uPx.value = dpr * (h / 900);
    fxMat.uniforms.uPx.value = dpr * (h / 900);
    if (typeof bgMat !== 'undefined') bgMat.uniforms.uPx.value = dpr * (h / 900);
  }
  resize();
  window.addEventListener("resize", resize);

  // ----- which shot is on screen -----
  const sections = [...document.querySelectorAll("[data-shot]")];
  let shot = "galaxy";
  function pickShot() {
    const mid = window.innerHeight * 0.5;
    let best = null, bestD = Infinity;
    for (const el of sections) {
      const r = el.getBoundingClientRect();
      if (r.bottom < 0 || r.top > window.innerHeight) continue;
      const d = r.top <= mid && r.bottom >= mid ? 0 : Math.min(Math.abs(r.top - mid), Math.abs(r.bottom - mid));
      if (d < bestD) { bestD = d; best = el; }
    }
    if (best) shot = best.dataset.shot;
  }
  window.addEventListener("scroll", pickShot, { passive: true });
  pickShot();

  // ----- state -----
  const pointer = { x: 0, y: 0, sx: 0, sy: 0 };
  if (!mobile) window.addEventListener("pointermove", (e) => {
    pointer.x = e.clientX / window.innerWidth - 0.5;
    pointer.y = e.clientY / window.innerHeight - 0.5;
  }, { passive: true });

  const cam = new Vector3(), tgt = new Vector3(), wantPos = new Vector3(), wantTgt = new Vector3();
  let m1 = SHOTS[shot].m1, m2 = SHOTS[shot].m2, time = 0, first = true;

  function frame(dt) {
    const S = SHOTS[shot];
    const k = first || reducedMotion ? 1 : 1 - Math.pow(0.035, dt); // ~smooth follow
    const mk = first || reducedMotion ? 1 : 1 - Math.pow(0.25, dt);
    m1 += (S.m1 - m1) * mk;
    m2 += (S.m2 - m2) * mk;

    pointer.sx += (pointer.x - pointer.sx) * 0.05;
    pointer.sy += (pointer.y - pointer.sy) * 0.05;
    const narrow = camera.aspect < 1;
    const pull = narrow ? 1 + (1 - camera.aspect) * 1.25 : 1;
    const shift = wide ? S.wideShift : 0;
    wantTgt.set(S.target[0] + shift, S.target[1] + (narrow && shot !== "galaxy" ? (shot === "world" ? -1.7 : -1.25) : 0), S.target[2]);
    wantPos.set(S.pos[0] + shift + pointer.sx * 1.2, S.pos[1] - pointer.sy * 0.8, S.pos[2]).sub(wantTgt).multiplyScalar(pull).add(wantTgt);
    if (first) { cam.copy(wantPos); tgt.copy(wantTgt); }
    cam.lerp(wantPos, k); tgt.lerp(wantTgt, k);
    camera.position.copy(cam);
    camera.lookAt(tgt);

    cloudMat.uniforms.uTime.value = time;
    cloudMat.uniforms.uM1.value = m1;
    cloudMat.uniforms.uM2.value = m2;
    bgMat.uniforms.uTime.value = time;
    bgMat.uniforms.uFade.value = Math.max(0, Math.min(1, (m2 - 0.3) / 0.6));
    updateFx(time, Math.max(0, Math.min(1, (m1 - 0.75) * 4)) * (1 - Math.min(1, m2 * 3)), Math.max(0, (m2 - 0.8) * 5));
    renderer.render(scene, camera);
    first = false;
  }

  // ----- loop with adaptive quality -----
  let last = 0, slow = 0, count = 0, level = 0;
  function loop(now) {
    requestAnimationFrame(loop);
    if (document.hidden) { last = now; return; }
    const dt = last ? Math.min(0.05, (now - last) / 1000) : 0.016;
    last = now;
    if (!reducedMotion) time += dt;
    frame(dt);
    if (level < 2) {
      count++;
      if (count > 30 && dt > 0.026) slow++;
      if (count >= 150) {
        if (slow > 60) {
          level++;
          if (level === 1) { dpr = Math.max(1, dpr * 0.7); }
          else { cloud.geometry.setDrawRange(0, Math.floor(N * 0.55)); dpr = 1; }
          resize();
        } else level = 2;
        count = 0; slow = 0;
      }
    }
  }
  if (reducedMotion) time = 6;
  frame(0.016);
  onReady && onReady();
  requestAnimationFrame(loop);

  return { renderer, setShot: (s) => { shot = s; }, setTime: (t) => { time = t; frame(0.016); }, snap: (s, t) => { shot = s; time = t; first = true; m1 = SHOTS[s].m1; m2 = SHOTS[s].m2; frame(0.016); } };
}

// ---------- boot ----------
const root = document.documentElement;
const canvas = document.getElementById("gl-canvas");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const mobile = window.matchMedia("(pointer: coarse)").matches || window.innerWidth < 820;

function hasGL() {
  try { return !!document.createElement("canvas").getContext("webgl2"); } catch { return false; }
}

async function boot() {
  const saveData = navigator.connection && navigator.connection.saveData;
  if (!canvas || saveData || !hasGL()) { root.classList.add("no-webgl"); window.__ready = true; return; }
  try {
    const api = await start({ canvas, reducedMotion, mobile, onReady: () => { root.classList.add("gl-ready"); window.__ready = true; } });
    window.__gl = api;
  } catch (e) {
    console.warn("World Models Stockholm: 3D scene unavailable, showing poster.", e);
    root.classList.add("no-webgl");
    window.__ready = true;
  }
}
// safety net: if the 3D hasn't started after 6 s (blocked script, old GPU, error), show the still image
setTimeout(() => { if (!root.classList.contains("gl-ready")) root.classList.add("no-webgl"); }, 6000);
canvas && canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); root.classList.add("no-webgl"); });
const go = () => (window.requestIdleCallback ? window.requestIdleCallback(boot, { timeout: 700 }) : setTimeout(boot, 60));
if (document.readyState === "complete") go(); else window.addEventListener("load", go, { once: true });
