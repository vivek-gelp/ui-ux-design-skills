// design-review measure.js: injected into a rendered page by shoot.py (page.evaluate).
// Returns raw measurements; shoot.py turns them into findings. No network, no mutation
// except temporary style probes that are restored immediately.
// Measures: target sizes (WCAG 2.5.8 incl. spacing exception), font sizes, input font size,
// line length, line height, horizontal overflow, clipped text, fixed-height text boxes,
// heading count, CLS proxy (buffered layout-shift entries), running animations.
(opts) => {
  opts = opts || {};
  const MAX = opts.max || 400;
  const vw = document.documentElement.clientWidth;
  const vh = window.innerHeight;
  const sel = window.__drSel || (e => e.tagName.toLowerCase());
  const out = { viewport: { w: vw, h: vh } };

  const visible = (el) => {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return false;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0) return false;
    return true;
  };
  const directText = (el) => Array.from(el.childNodes)
    .filter(n => n.nodeType === 3).map(n => n.textContent).join('').replace(/\s+/g, ' ').trim();
  const textOf = (el) => (el.innerText || el.value || el.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim().slice(0, 60);

  // ---------- page overflow
  const de = document.documentElement;
  out.page = { scrollWidth: Math.max(de.scrollWidth, document.body ? document.body.scrollWidth : 0), clientWidth: vw };
  const overflowers = [];
  const all = Array.from(document.querySelectorAll('body *'));
  const inScroller = (el) => {
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      const ox = getComputedStyle(p).overflowX;
      if (ox === 'auto' || ox === 'scroll' || ox === 'hidden' || ox === 'clip') return true;
    }
    return false;
  };
  for (const el of all) {
    if (overflowers.length >= 30) break;
    if (!visible(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.right > vw + 1 && !inScroller(el)) {
      if (overflowers.some(o => o.el.contains(el))) continue;
      const cs = getComputedStyle(el);
      if (cs.position === 'fixed' && r.left >= vw) continue; // off-canvas drawer
      overflowers.push({ el, selector: sel(el), right: Math.round(r.right), width: Math.round(r.width) });
    }
  }
  out.overflow = overflowers.map(o => ({ selector: o.selector, right: o.right, width: o.width }));

  // ---------- targets (WCAG 2.5.8)
  const interactiveSel = 'a[href], button, input:not([type=hidden]), select, textarea, summary, [role=button], [role=link], [role=checkbox], [role=radio], [role=switch], [role=tab], [role=menuitem], [onclick], [tabindex]:not([tabindex="-1"])';
  const cand = Array.from(document.querySelectorAll(interactiveSel)).filter(visible);
  // drop elements nested inside another candidate whose box contains them (label/button wrappers)
  const targets = [];
  for (const el of cand) {
    if (targets.length >= MAX) break;
    const r = el.getBoundingClientRect();
    // inline link inside a sentence: exception in 2.5.8
    let inline = false;
    if (el.tagName === 'A' && getComputedStyle(el).display === 'inline') {
      const p = el.parentElement;
      if (p) {
        const pt = Array.from(p.childNodes).filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim();
        inline = pt.length > 0;
      }
    }
    // a visually-hidden native input whose label is the real target
    let effective = { x: r.left, y: r.top, w: r.width, h: r.height };
    if (el.tagName === 'INPUT' && ['checkbox', 'radio'].includes(el.type) && el.labels && el.labels.length) {
      const lr = el.labels[0].getBoundingClientRect();
      if (lr.width * lr.height > r.width * r.height) {
        const contains = el.labels[0].contains(el);
        // label enlarges the hit area (2.5.8 counts the label when it activates the control)
        effective = contains ? { x: lr.left, y: lr.top, w: lr.width, h: lr.height } : effective;
        if (!contains) effective.labelled = true;
      }
    }
    targets.push({ el, selector: sel(el), tag: el.tagName.toLowerCase(), type: el.type || null,
      name: textOf(el), x: effective.x, y: effective.y, w: effective.w, h: effective.h, inline,
      separateLabel: !!effective.labelled });
  }
  const undersized = targets.filter(t => !t.inline && (t.w < 24 || t.h < 24));
  const centre = t => ({ cx: t.x + t.w / 2, cy: t.y + t.h / 2 });
  const distRect = (cx, cy, t) => {
    const dx = Math.max(t.x - cx, 0, cx - (t.x + t.w));
    const dy = Math.max(t.y - cy, 0, cy - (t.y + t.h));
    return Math.hypot(dx, dy);
  };
  out.targets = { total: targets.length, items: [] };
  for (const t of targets) {
    const item = { selector: t.selector, tag: t.tag, name: t.name, w: Math.round(t.w * 10) / 10, h: Math.round(t.h * 10) / 10, inline: t.inline };
    if (!t.inline && (t.w < 24 || t.h < 24)) {
      // spacing exception: 24px-diameter circle centred on target must not intersect another
      // target, nor the circle of another undersized target
      const { cx, cy } = centre(t);
      let spacingOk = true, nearest = null;
      for (const o of targets) {
        if (o === t || o.el.contains(t.el) || t.el.contains(o.el)) continue;
        const d = distRect(cx, cy, o);
        if (d < 12) { spacingOk = false; nearest = o.selector; break; }
        if (undersized.includes(o)) {
          const c2 = centre(o);
          if (Math.hypot(cx - c2.cx, cy - c2.cy) < 24) { spacingOk = false; nearest = o.selector; break; }
        }
      }
      item.undersized = true; item.spacingException = spacingOk; item.conflictsWith = nearest;
    }
    item.below44 = !t.inline && (t.w < 44 || t.h < 44);
    item.below48 = !t.inline && (t.w < 48 || t.h < 48);
    out.targets.items.push(item);
  }

  // ---------- typography
  const textEls = all.filter(el => visible(el) && directText(el).length > 0).slice(0, 2000);
  const fonts = [];
  for (const el of textEls) {
    const cs = getComputedStyle(el);
    const fs = parseFloat(cs.fontSize);
    const t = directText(el);
    const lhRaw = cs.lineHeight;
    const lh = lhRaw === 'normal' ? null : parseFloat(lhRaw) / fs;
    fonts.push({ selector: sel(el), tag: el.tagName.toLowerCase(), size: fs, weight: parseInt(cs.fontWeight, 10) || 400,
      chars: t.length, text: t.slice(0, 50), lineHeight: lh, family: cs.fontFamily });
  }
  out.text = {
    tiny: fonts.filter(f => f.size < 12).slice(0, 50),
    smallBody: fonts.filter(f => f.size >= 12 && f.size < 16 && f.chars >= 60 && ['p', 'li', 'dd', 'blockquote', 'td', 'div', 'span'].includes(f.tag)).slice(0, 50),
    tightBody: fonts.filter(f => f.chars >= 120 && f.lineHeight !== null && f.lineHeight < 1.3).slice(0, 30),
    count: fonts.length,
  };
  const inputs = Array.from(document.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]):not([type=range]), select, textarea')).filter(visible);
  out.inputs = inputs.map(el => ({ selector: sel(el), size: parseFloat(getComputedStyle(el).fontSize) }));

  // ---------- line length (characters per rendered line)
  const ll = [];
  for (const el of Array.from(document.querySelectorAll('p, li, dd, blockquote')).filter(visible).slice(0, 200)) {
    const t = (el.innerText || '').trim();
    if (t.length < 120) continue;
    const range = document.createRange(); range.selectNodeContents(el);
    const tops = new Set(Array.from(range.getClientRects()).map(r => Math.round(r.top)));
    const lines = Math.max(1, tops.size);
    if (lines < 2) continue;
    ll.push({ selector: sel(el), cpl: Math.round(t.length / lines), lines });
  }
  out.lineLength = ll;

  // ---------- clipped text and fixed-height text boxes
  const fixedRules = [];
  for (const sheet of Array.from(document.styleSheets)) {
    let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
    for (const r of Array.from(rules || [])) {
      if (r.style && r.selectorText && /px$/.test(r.style.height || '') ) fixedRules.push({ sel: r.selectorText, h: r.style.height });
    }
  }
  const clipped = [], fixedHeight = [], ellipsis = [];
  for (const el of textEls) {
    const cs = getComputedStyle(el);
    const t = directText(el);
    const hidesX = ['hidden', 'clip'].includes(cs.overflowX);
    const hidesY = ['hidden', 'clip'].includes(cs.overflowY);
    const overX = el.scrollWidth > el.clientWidth + 1;
    const overY = el.scrollHeight > el.clientHeight + 1;
    if ((hidesX && overX) || (hidesY && overY)) {
      if (cs.textOverflow === 'ellipsis' && overX && !overY) ellipsis.push({ selector: sel(el), text: t.slice(0, 50) });
      else clipped.push({ selector: sel(el), text: t.slice(0, 50), scrollH: el.scrollHeight, clientH: el.clientHeight, scrollW: el.scrollWidth, clientW: el.clientWidth });
    }
    // authored fixed px height on a text container?
    const inlineH = el.style && /px$/.test(el.style.height || '');
    const rule = fixedRules.find(r => { try { return el.matches(r.sel); } catch (e) { return false; } });
    if (inlineH || rule) {
      const before = el.getBoundingClientRect().height;
      const prev = el.style.getPropertyValue('height'), prevPrio = el.style.getPropertyPriority('height');
      el.style.setProperty('height', 'auto', 'important');
      const natural = el.getBoundingClientRect().height;
      el.style.setProperty('height', prev, prevPrio);
      if (!prev) el.style.removeProperty('height');
      fixedHeight.push({ selector: sel(el), text: t.slice(0, 50), height: Math.round(before), natural: Math.round(natural),
        clips: natural > before + 1, declared: inlineH ? el.style.height : rule.h });
    }
  }
  out.clipped = clipped.slice(0, 50);
  out.ellipsis = ellipsis.slice(0, 50);
  out.fixedHeight = fixedHeight.slice(0, 50);

  // ---------- structure
  out.headings = { h1: document.querySelectorAll('h1').length };
  out.lang = document.documentElement.getAttribute('lang');

  // ---------- CLS proxy and animations
  out.cls = (window.__drCLS !== undefined) ? window.__drCLS : null;
  try {
    out.animations = document.getAnimations().filter(a => a.playState === 'running').map(a => {
      const t = a.effect && a.effect.target;
      const timing = a.effect ? a.effect.getComputedTiming() : {};
      return { selector: t ? sel(t) : '', duration: timing.duration, iterations: timing.iterations };
    }).slice(0, 30);
  } catch (e) { out.animations = null; }
  for (const t of targets) delete t.el;
  return out;
}
