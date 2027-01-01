// Run on a loaded Meta Ad Library results page (scroll first to load more cards).
// Returns one row per advertiser:  name ; ads ; start date ; ad link domains ; page path ; phone
(() => {
  const out = {};
  const ids = [...document.querySelectorAll('span,div')].filter(e => e.childElementCount === 0 && /^Library ID: \d+/.test(e.textContent));
  for (const s of ids) {
    let c = s;
    while (c.parentElement && (c.parentElement.innerText.match(/Library ID:/g) || []).length === 1) c = c.parentElement;
    const t = c.innerText.split('\n').map(x => x.trim()).filter(x => x && x !== '\u200b');
    const i = t.indexOf('Sponsored');
    if (i < 1) continue;
    const o = out[t[i - 1]] || (out[t[i - 1]] = { ads: 0, since: '', d: [], page: '', phone: '' });
    o.ads++;
    const d = (c.innerText.match(/Started running on ([A-Za-z]+ \d+, \d{4})/) || [])[1];
    if (d) o.since = d;
    for (const a of c.querySelectorAll('a[href]')) {
      try {
        const u = new URL(a.href);
        if (u.hostname === 'l.facebook.com') {
          const h = new URL(u.searchParams.get('u')).hostname;
          if (!o.d.includes(h)) o.d.push(h);
        } else if (u.hostname === 'www.facebook.com' && !o.page && !u.pathname.startsWith('/ads')) o.page = u.pathname;
      } catch (e) {}
    }
    const p = c.innerText.match(/\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b/);
    if (p) o.phone = p[0];
  }
  return Object.entries(out).map(([n, o]) => [n, o.ads, o.since, o.d.join(','), o.page, o.phone].join(' ; '));
})()
