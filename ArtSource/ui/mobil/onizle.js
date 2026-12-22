// Yerel önizleme: tuvalin .dc.html biçimini (delik, sc-if, sc-for) sade biçimde çalıştırır. Yalnız kontrol içindir.
window.DCLogic = class { constructor() { this.props = {}; } setState(s) { this.state = { ...this.state, ...s }; draw(); } };
let T, C;
const get = (p, s) => p.split('.').reduce((o, k) => o?.[k], s);
function fill(n, s) {
  if (n.nodeType === 3) { n.nodeValue = n.nodeValue.replace(/{{\s*([\w.$]+)\s*}}/g, (m, p) => get(p, s) ?? '??' + p); return; }
  if (n.nodeType !== 1) return;
  const tag = n.localName, v = a => get(n.getAttribute(a).replace(/[{}\s]/g, ''), s);
  if (tag === 'sc-if') { if (!v('value')) return n.remove(); [...n.childNodes].forEach(c => fill(c, s)); return n.replaceWith(...n.childNodes); }
  if (tag === 'sc-for') { const as = n.getAttribute('as'), out = []; for (const it of v('list')) for (const c of n.childNodes) { const k = c.cloneNode(true); const f = document.createElement('div'); f.append(k); fill(k, { ...s, [as]: it }); out.push(...f.childNodes); } return n.replaceWith(...out); }
  for (const a of [...n.attributes]) { const one = a.value.match(/^{{\s*([\w.$]+)\s*}}$/); if (/^on/.test(a.name) && one) { n.removeAttribute(a.name); n.addEventListener(a.name.slice(2), get(one[1], s)); } else a.value = a.value.replace(/{{\s*([\w.$]+)\s*}}/g, (m, p) => get(p, s) ?? '??' + p); }
  [...n.childNodes].forEach(c => fill(c, s));
}
function draw() { const d = T.cloneNode(true), s = C.renderVals(); [...d.childNodes].forEach(c => fill(c, s)); document.querySelector('x-dc').replaceChildren(...d.childNodes); }
addEventListener('DOMContentLoaded', () => { const x = document.querySelector('x-dc'); T = x.cloneNode(true); const st = T.querySelector('helmet'); document.head.append(...st.childNodes); st.remove(); C = new (new Function('DCLogic', document.querySelector('[data-dc-script]').textContent + ';return Component')(DCLogic))(); draw(); });
