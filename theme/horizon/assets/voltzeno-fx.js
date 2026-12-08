// Voltzeno effects: pointer light, hero shader, deferred 3D. Nothing here runs before the page has loaded
// its content, and every effect has a plain fallback.
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const lowPower = navigator.connection?.saveData || (navigator.deviceMemory && navigator.deviceMemory < 4) || matchMedia('(prefers-reduced-data: reduce)').matches;
const whenIdle = (fn) => {
  const run = () => ('requestIdleCallback' in window ? requestIdleCallback(fn, { timeout: 2500 }) : setTimeout(fn, 1200));
  document.readyState === 'complete' ? run() : addEventListener('load', run, { once: true });
};

// ---- Light that follows the pointer ----
if (matchMedia('(hover: hover)').matches) {
  const SPOT = '.vz-tile, .vz-story li, .vz-benefits li, .vz-review, .vz-band, .product-card, .collection-card';
  document.addEventListener('pointermove', (event) => {
    const card = event.target.closest?.(SPOT);
    if (!card) return;
    if (!card.classList.contains('vz-spot')) card.classList.add('vz-spot');
    const box = card.getBoundingClientRect();
    card.style.setProperty('--mx', `${event.clientX - box.left}px`);
    card.style.setProperty('--my', `${event.clientY - box.top}px`);
  }, { passive: true });
}

// ---- Liquid shader behind the hero ----
const FRAGMENT = `
precision mediump float;
uniform vec2 res; uniform float time; uniform vec2 mouse; uniform float dark;
float blob(vec2 p, vec2 c, float r) { return r * r / max(dot(p - c, p - c), 0.004); }
float field(vec2 p) {
  float t = time * 0.18;
  return blob(p, vec2(0.62 + 0.18 * sin(t * 1.3), 0.12 * cos(t)), 0.26)
       + blob(p, vec2(0.30 + 0.22 * cos(t * 0.9), -0.20 + 0.16 * sin(t * 1.4)), 0.19)
       + blob(p, vec2(-0.55 + 0.2 * sin(t * 0.7), 0.24 * cos(t * 1.1)), 0.17)
       + blob(p, mouse, 0.11);
}
void main() {
  vec2 p = (gl_FragCoord.xy * 2.0 - res) / res.y * 0.55;
  float f = field(p);
  // The slope of the field acts as a surface normal: it bends the colours and catches a highlight, like thick glass.
  // Near a blob's centre the field is huge; the slope is limited so the colours do not tear there.
  vec2 n = clamp(vec2(field(p + vec2(0.006, 0.0)) - f, field(p + vec2(0.0, 0.006)) - f), -0.07, 0.07) * (1.0 - smoothstep(1.6, 3.0, f));
  float body = smoothstep(0.85, 1.15, f);
  float rim = smoothstep(0.75, 1.0, f) - smoothstep(1.05, 1.7, f);
  vec2 q = p - n * 0.9;
  vec3 colour = mix(vec3(0.22, 0.34, 0.95), vec3(0.72, 0.98, 0.18), smoothstep(-0.7, 0.8, q.x + 0.4 * sin(q.y * 3.0 + time * 0.2)));
  colour = mix(colour, vec3(0.2, 0.85, 0.95), smoothstep(0.0, 0.6, q.y) * 0.6);
  float shine = pow(max(dot(normalize(vec3(-n * 14.0, 1.0)), normalize(vec3(-0.5, 0.7, 0.55))), 0.0), 18.0);
  float alpha = body * mix(0.26, 0.40, dark) + rim * 0.5 + shine * body * 0.6;
  vec3 final = colour * (0.65 + 0.45 * body + 0.5 * rim) + vec3(shine);
  gl_FragColor = vec4(final * alpha, alpha);
}`;

function shader(canvas) {
  const gl = canvas.getContext('webgl', { premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
  if (!gl) return;
  const compile = (type, source) => {
    const s = gl.createShader(type);
    gl.shaderSource(s, source);
    gl.compileShader(s);
    return s;
  };
  const program = gl.createProgram();
  gl.attachShader(program, compile(gl.VERTEX_SHADER, 'attribute vec2 a; void main(){ gl_Position = vec4(a, 0.0, 1.0); }'));
  gl.attachShader(program, compile(gl.FRAGMENT_SHADER, FRAGMENT));
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return;
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const [res, time, mouse, dark] = ['res', 'time', 'mouse', 'dark'].map((n) => gl.getUniformLocation(program, n));
  const isDark = matchMedia('(prefers-color-scheme: dark)').matches ? 1 : 0;
  let target = [0.1, 0.1];
  let current = [0.1, 0.1];
  let visible = true;
  let frame = 0;
  const resize = () => {
    // Half resolution is enough for soft shapes and keeps the GPU quiet.
    const box = canvas.getBoundingClientRect();
    canvas.width = Math.round(box.width * 0.5);
    canvas.height = Math.round(box.height * 0.5);
    gl.viewport(0, 0, canvas.width, canvas.height);
  };
  const draw = (now) => {
    frame = 0;
    current = current.map((v, i) => v + (target[i] - v) * 0.05);
    gl.uniform2f(res, canvas.width, canvas.height);
    gl.uniform1f(time, now / 1000);
    gl.uniform2f(mouse, current[0], current[1]);
    gl.uniform1f(dark, isDark);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (visible && !reduced && !document.hidden) frame = requestAnimationFrame(draw);
  };
  const wake = () => { if (!frame) frame = requestAnimationFrame(draw); };
  resize();
  new ResizeObserver(() => { resize(); wake(); }).observe(canvas);
  new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; if (visible) wake(); }).observe(canvas);
  document.addEventListener('visibilitychange', wake);
  canvas.parentElement.addEventListener('pointermove', (e) => {
    const box = canvas.getBoundingClientRect();
    target = [((e.clientX - box.left) * 2 - box.width) / box.height * 0.55, -((e.clientY - box.top) * 2 - box.height) / box.height * 0.55];
  }, { passive: true });
  canvas.classList.add('is-live');
  wake();
}

// ---- 3D in the hero, only after the photo is on screen ----
function stage(box) {
  const template = box.querySelector('template');
  if (!template || !window.Shopify?.loadFeatures) return;
  const load = () => {
    if (box.querySelector('model-viewer')) return;
    box.append(template.content.cloneNode(true));
    const viewer = box.querySelector('model-viewer');
    viewer.setAttribute('camera-controls', '');
    viewer.setAttribute('disable-zoom', '');
    viewer.setAttribute('touch-action', 'pan-y');
    viewer.setAttribute('shadow-intensity', '0'); // the ground shadow left a hard edge over the shader
    viewer.setAttribute('camera-orbit', '35deg 72deg 135%');
    viewer.setAttribute('min-camera-orbit', 'auto auto 135%');
    viewer.setAttribute('interaction-prompt', 'none');
    if (!reduced) viewer.setAttribute('auto-rotate', '');
    viewer.addEventListener('load', () => box.classList.add('is-3d'), { once: true });
    Shopify.loadFeatures([{ name: 'model-viewer-ui', version: '1.0' }]);
  };
  const button = box.querySelector('[data-vz-3d]');
  button.addEventListener('click', () => { load(); button.hidden = true; });
  // Phones and weak devices keep the photo until the shopper asks for 3D.
  if (!lowPower && matchMedia('(min-width: 990px)').matches) whenIdle(() => { load(); button.hidden = true; });
}

document.querySelectorAll('.vz-stage').forEach(stage);
if (!lowPower) whenIdle(() => document.querySelectorAll('.vz-hero__canvas').forEach(shader));

// Hidden gallery slides must not keep focusable buttons (the 3D play button).
document.querySelectorAll('.product-information__media slideshow-slides').forEach((slides) => {
  const sync = () => slides.querySelectorAll('slideshow-slide').forEach((s) => { s.inert = s.getAttribute('aria-hidden') === 'true'; });
  new MutationObserver(sync).observe(slides, { subtree: true, attributes: true, attributeFilter: ['aria-hidden'] });
  sync();
});
