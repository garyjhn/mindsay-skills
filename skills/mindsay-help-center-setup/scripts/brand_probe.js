// Brand probe: paste in Claude in Chrome's javascript_tool on the client's HOME page (or a landing page).
// Returns ONE small JSON string (colours, fonts, logo, hero image, navigation labels, tone sample).
// The tool refuses outputs that look like query strings: every URL is cut at '?' and nothing contains key=value.
(() => {
  const cut = (u) => { try { const x = new URL(u, location.href); return x.origin + x.pathname; } catch (e) { return null; } };
  const hex = (c) => { const m = (c || '').match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?/); if (!m) return null; if (m[4] !== undefined && +m[4] < 0.5) return null; return '#' + [m[1], m[2], m[3]].map(n => (+n).toString(16).padStart(2, '0')).join('').toUpperCase(); };
  const sat = (h) => { const r = parseInt(h.slice(1, 3), 16), g = parseInt(h.slice(3, 5), 16), b = parseInt(h.slice(5, 7), 16); return Math.max(r, g, b) - Math.min(r, g, b); };
  const vis = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const count = {};
  const bump = (h, w) => { if (h) count[h] = (count[h] || 0) + w; };
  document.querySelectorAll('a, button, [role=button], header, nav, h1, h2, section, footer').forEach((e) => {
    if (!vis(e)) return;
    const s = getComputedStyle(e);
    const area = Math.min(e.getBoundingClientRect().width * e.getBoundingClientRect().height / 2000, 60);
    bump(hex(s.backgroundColor), area);
    if (/^(A|BUTTON)$/.test(e.tagName)) bump(hex(s.color), 2);
  });
  const palette = Object.entries(count).sort((a, b) => b[1] - a[1]).slice(0, 12).map(([h, w]) => ({ hex: h, weight: Math.round(w), saturation: sat(h) }));
  const primaries = palette.filter(p => p.saturation > 60).slice(0, 3).map(p => p.hex);
  const body = getComputedStyle(document.body);
  const h1 = document.querySelector('h1');
  const fam = (s) => (s.fontFamily || '').split(',')[0].replace(/["']/g, '').trim();
  const fonts = [];
  try {
    for (const sheet of document.styleSheets) {
      let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
      for (const r of rules) if (r.type === CSSRule.FONT_FACE_RULE) {
        const src = (r.style.getPropertyValue('src').match(/url\(["']?([^"')]+)["']?\)/g) || []).map(x => cut(x.replace(/url\(["']?|["']?\)/g, ''))).filter(Boolean);
        fonts.push({ family: r.style.getPropertyValue('font-family').replace(/["']/g, '').trim(), weight: r.style.getPropertyValue('font-weight') || '400', style: r.style.getPropertyValue('font-style') || 'normal', src: src.slice(0, 3) });
      }
    }
  } catch (e) {}
  const logo = (() => {
    const c = [...document.querySelectorAll('header a img, header img, header svg, [class*=logo] img, img[alt*=logo i], img[src*=logo i], a[href="/"] img')].filter(vis)[0];
    if (!c) return null;
    return c.tagName === 'IMG' ? { src: cut(c.currentSrc || c.src), alt: c.alt, width: Math.round(c.getBoundingClientRect().width), height: Math.round(c.getBoundingClientRect().height) } : { inlineSvg: true, outer: c.outerHTML.length < 4000 ? c.outerHTML : null };
  })();
  const heroEl = [...document.querySelectorAll('section, div, header')].filter(vis).filter(e => { const r = e.getBoundingClientRect(); return r.top < 700 && r.width > innerWidth * 0.8 && r.height > 240 && /url\(/.test(getComputedStyle(e).backgroundImage); })[0];
  const heroImg = heroEl ? cut((getComputedStyle(heroEl).backgroundImage.match(/url\(["']?([^"')]+)/) || [])[1]) : (() => { const i = [...document.images].filter(vis).sort((a, b) => b.getBoundingClientRect().width * b.getBoundingClientRect().height - a.getBoundingClientRect().width * a.getBoundingClientRect().height)[0]; return i && i.getBoundingClientRect().top < 700 ? cut(i.currentSrc || i.src) : null; })();
  const radius = (() => { const b = [...document.querySelectorAll('button, a[class*=btn i], a[class*=button i], input')].filter(vis)[0]; return b ? parseInt(getComputedStyle(b).borderRadius) || 0 : null; })();
  const nav = [...document.querySelectorAll('header nav a, nav a')].filter(vis).slice(0, 12).map(a => a.textContent.trim().replace(/\s+/g, ' ')).filter(t => t && t.length < 40);
  const footer = [...document.querySelectorAll('footer a')].filter(vis).slice(0, 16).map(a => a.textContent.trim().replace(/\s+/g, ' ')).filter(t => t && t.length < 40);
  const meta = (n) => (document.querySelector('meta[name="' + n + '"], meta[property="' + n + '"]') || {}).content || null;
  return JSON.stringify({
    url: location.origin, title: document.title, lang: document.documentElement.lang, themeColor: meta('theme-color'), ogImage: cut(meta('og:image')),
    icon: cut((document.querySelector('link[rel~="apple-touch-icon"]') || document.querySelector('link[rel~="icon"]') || {}).href),
    bg: hex(body.backgroundColor) || '#FFFFFF', text: hex(body.color), headerBg: (() => { const h = document.querySelector('header'); return h ? hex(getComputedStyle(h).backgroundColor) : null; })(),
    primaryCandidates: primaries, palette, fontBody: fam(body), fontHeading: h1 ? fam(getComputedStyle(h1)) : null, h1Transform: h1 ? getComputedStyle(h1).textTransform : null,
    h1Weight: h1 ? getComputedStyle(h1).fontWeight : null, fonts: fonts.slice(0, 12), logo, heroImage: heroImg, buttonRadius: radius, nav, footer,
    tone: { h1: h1 ? h1.textContent.trim().replace(/\s+/g, ' ').slice(0, 120) : null, h2: [...document.querySelectorAll('h2')].slice(0, 4).map(e => e.textContent.trim().replace(/\s+/g, ' ').slice(0, 80)) }
  });
})()
