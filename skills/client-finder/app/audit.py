"""Audit leads, pick a plan, and write a report + draft messages for each one.

Usage:  python audit.py leads\\2027-01-01.json
Nothing is ever sent. Standard library only.
"""
import csv, json, re, ssl, sys, time, urllib.error, urllib.request
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parent
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
FREE_HOSTS = ("github.io", "netlify.app", "wixsite.com", "weebly.com", "godaddysites.com",
              "business.site", "vercel.app", "square.site", "wordpress.com", "carrd.co")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SiteCheck/1.0",
      "Accept": "text/html,*/*"}


def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    start = time.time()
    with urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context()) as r:
        body = r.read(3_000_000).decode("utf-8", "replace")
        return r.geturl(), body, time.time() - start


def exists(url):
    try:
        fetch(url, 12)
        return True
    except urllib.error.HTTPError as e:
        return False if e.code == 404 else None  # None = could not tell
    except Exception:
        return None


def audit(url):
    """Return (issues, emails, note). Each issue is (weight, problem, why it costs money, fix)."""
    if not url.startswith("http"):
        url = "https://" + url
    try:
        final, html, secs = fetch(url)
    except Exception as e:
        return [], [], f"COULD NOT LOAD ({type(e).__name__}: {e}). Open it in a browser before saying anything about it."
    low = html.lower()
    text = re.sub(r"<(script|style)\b.*?</\1>|<[^>]+>", " ", low, flags=re.S)
    words = len(text.split())
    issues = []

    def bad(cond, weight, problem, why, fix):
        if cond:
            issues.append((weight, problem, why, fix))

    host = re.sub(r"^https?://([^/]+).*", r"\1", final)
    bad(host.endswith(FREE_HOSTS), 5, f"The site lives on a free web address ({host})",
        "Homeowners trust it less, and you do not fully control your online name", "Own domain and professional site")
    bad(not final.startswith("https://"), 4, "No secure HTTPS connection", "Browsers warn visitors away", "SSL and hosting setup")
    bad('name="viewport"' not in low and "name=viewport" not in low, 5, "Not set up for phones",
        "Most ad clicks come from phones", "Mobile-first redesign")
    title = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    t = title.group(1).strip() if title else ""
    bad(len(t) < 20, 3, f"Page title is missing or too short ({t!r})", "Google cannot tell what you do or where", "Local SEO setup")
    bad(not re.search(r'name=["\']?description', low), 2, "No meta description", "Weak Google listing, fewer clicks", "Local SEO setup")
    bad(not re.search(r"<h1[\s>]", low), 2, "No main headline (H1)", "Visitors and Google miss the main offer", "Copywriting and SEO")
    bad("tel:" not in low, 4, "No tap-to-call phone link", "Phone visitors have to copy your number by hand", "Call buttons")
    bad("<form" not in low and not re.search(r"jotform|typeform|forms\.gle|hubspot|leadconnector|jobber|housecall", low), 5,
        "No quote request form found on the home page", "Ad visitors who will not call have no way to reach you", "Quote request form")
    bad(not re.search(r"googletagmanager|gtag\(|google-analytics|plausible\.io|clarity\.ms", low), 3,
        "No visitor analytics found", "You cannot see which visitors turn into jobs", "Google Analytics 4 and call tracking")
    bad("fbevents.js" not in low and "fbq(" not in low and "googletagmanager.com/gtm" not in low, 5,
        "No Meta Pixel found on the home page", "You pay for ads but cannot measure them or retarget visitors", "Pixel and conversion tracking")
    bad("application/ld+json" not in low, 2, "No business structured data", "Harder for Google and AI search to list you", "Local SEO setup")
    bad(not re.search(r"review|testimonial|★", low), 3, "No reviews shown", "No proof for a first-time visitor", "Review display")
    bad(not re.search(r"gallery|before (and|&amp;|&) after|our work|portfolio|projects", low), 2, "No photos-of-work section found",
        "Homeowners want to see your work first", "Before and after gallery")
    bad(words < 250, 3, f"Very little text ({words} words)", "Nothing for Google to rank", "Service pages and copywriting")
    bad(secs > 4, 3, f"Slow to respond ({secs:.1f}s on our test)", "Visitors leave before it loads", "Speed work")
    years = [int(y) for y in re.findall(r"(?:©|&copy;|copyright)\D{0,12}(20\d\d)", low)]
    bad(bool(years) and max(years) < time.localtime().tm_year - 1, 2, f"Copyright still says {max(years, default=0)}",
        "Looks abandoned", "Refresh and care plan")
    bad(exists(urljoin(final, "/sitemap.xml")) is False and exists(urljoin(final, "/sitemap_index.xml")) is False and exists(urljoin(final, "/wp-sitemap.xml")) is False,
        1, "No sitemap found", "Google finds pages more slowly", "Technical SEO")

    emails = sorted({e for e in re.findall(r"mailto:([^\"'?>\s]+@[^\"'?>\s]+\.[a-z]{2,})", low)})
    note = f"Checked {final} ({words} words, {secs:.1f}s). Automated check of the home page only: confirm by eye before sending."
    return sorted(issues, reverse=True), emails, note


def score(lead):
    s = 0
    s += 3 if lead.get("ad_since") else 0
    s += 2 if lead.get("email") else 0
    s += 1 if lead.get("phone") else 0
    s += 1 if lead.get("activity") else 0
    return s


def choose_plan(lead, issues):
    if lead.get("size") == "large":
        return "Authority"
    if lead.get("size") == "medium" or len(lead.get("cities", [])) > 3:
        return "Growth"
    return "Starter"


def channel(lead):
    if lead.get("email"):
        return "Email first, then the same short note on Facebook Messenger"
    if lead.get("page"):
        return "Facebook Messenger (they are running ads there, so the inbox is watched)"
    return "Phone call during business hours"


def fill(text, values):
    return re.sub(r"\{(\w+)\}", lambda m: str(values.get(m.group(1), m.group(0))), text).strip()


def messages(name, first, trade, area, issues, has_site):
    """Email subject, email body and Facebook message. issues = [(problem, why it costs money), ...]."""
    if has_site and issues:
        points = [f"- {problem}. {why}." for problem, why in issues[:3]]
        n = len(points)
        subject = f"{name}: {n} {'thing' if n == 1 else 'things'} on your website that may be losing ad leads"
        hook = (f"I saw your Facebook ad for {trade}, then looked at your website. "
                f"{['One thing', 'Two things', 'Three things'][n - 1]} stood out:")
        short = (f"Hi! I saw your ad and checked your website. One thing that may be losing you jobs: "
                 f"{issues[0][0][0].lower() + issues[0][0][1:]}. I can help fix it, so you get more visits and more customers. "
                 "Want me to send a short review?")
    elif has_site:
        points = []
        subject = f"{name}: a quick question about your website"
        hook = f"I saw your Facebook ad for {trade} and looked at your website."
        short = f"Hi! I saw your ad for {trade}. I can help your website bring in more visits and more customers. Can I send you a short review?"
    else:
        points = [
            "- People who see your ad search your name before they call. With no website, they find only a social page.",
            f"- You can't show up in Google for searches like \"{trade} near me\" with your own pages.",
            "- A website gives every ad a place to collect quote requests, even when you're on a job and can't answer.",
        ]
        subject = f"{name}: your ads could bring more quote requests"
        hook = f"I saw your Facebook ad for {trade} in {area}, but I couldn't find a website for you."
        short = (f"Hi! I saw your ad for {trade} and couldn't find a website. I build them for contractors. "
                 "A website would bring you more visits and more customers. Want a one-page plan of what yours could look like?")
    need = ("Your business needs these fixed, and I can help." if points and has_site
            else "Your business needs a website, and I can help." if not has_site else "I can help you get more from your ads.")
    call_line = (f"Would a 30-minute call help? You can pick a time here: {CFG['booking']}" if CFG.get("booking")
                 else "Would a short call help? Just reply with a time that suits you.")
    text = "\n".join([f"Hi {first},", "", hook, "", *(points + [""] if points else []), f"{need} {CFG['intro']}", "", call_line])
    # The user's own wording, written in "My business". An empty box keeps the wording above.
    mine, kind = CFG.get("templates", {}), "" if has_site and issues else None if has_site else "_nosite"
    values = {"first": first, "name": name, "trade": trade, "area": area, "intro": CFG["intro"], "problems": "\n".join(points),
              "count": ["One thing", "Two things", "Three things"][min(len(issues), 3) - 1] if issues else "",
              "first_problem": issues[0][0][0].lower() + issues[0][0][1:] if issues else ""}
    if kind is not None:
        subject = fill(mine.get("subject" + kind) or subject, values)
        text = fill(mine.get("email" + kind) or text, values)
    body = "\n".join([text, "",
                      CFG["sender_name"], CFG["site"], *([CFG["postal_address"]] if CFG.get("postal_address") else []),
                      "", "If you'd rather not hear from me, just reply \"no\" and I won't write again."])
    # Facebook uses the same wording as the email, in one paragraph (a line break would send it early).
    if has_site and issues:
        opening = (f"I saw your ad and checked your website. One thing stood out: "
                   f"{issues[0][0][0].lower() + issues[0][0][1:]}.")
    elif has_site:
        opening = f"I saw your ad for {trade} and looked at your website."
    else:
        opening = f"I saw your ad for {trade}, but I couldn't find a website for you."
    short = f"Hi! {opening} {need.replace('these fixed', 'this fixed')} {CFG['intro']} Would a short call help?"
    if kind is not None and mine.get("facebook" + kind):
        short = " ".join(fill(mine["facebook" + kind], values).split())
    return subject, body, short


def quote(plan, p):
    """Private price note for you. Never part of a message. Left out when config.json has no plans."""
    if not p:
        return ""
    extra = CFG.get("addons_quoted_separately", [])
    return (f"## Quote (draft)\n**{plan} plan: ${p['price']:,} one-time**\n" + "\n".join("- " + x for x in p["includes"])
            + f"\n\n{CFG.get('payment_terms', '')}\n" + (f"Optional, quoted separately: {', '.join(extra)}.\n" if extra else "") + "\n")


def build(lead):
    name = lead["name"]
    site = lead.get("website", "").strip()
    issues, emails, note = audit(site) if site else ([], [], "No website found.")
    # 'skip' holds findings that a manual browser check proved wrong or unclear.
    issues = [i for i in issues if not any(s.lower() in i[1].lower() for s in lead.get("skip", []))]
    if emails and not lead.get("email"):
        lead["email"] = emails[0]
    plan = choose_plan(lead, issues) if CFG.get("plans") else ""
    p = CFG["plans"][plan] if plan else None
    since = lead.get("ad_since", "")
    trade = lead.get("trade", "your services")
    area = lead.get("area", "your area")
    first = lead.get("contact") or f"{name} team"

    subject, body, short = messages(name, first, trade, area, [(i[1], i[2]) for i in issues], bool(site))
    email = f"To: {lead.get('email') or '(no email found)'}\nSubject: {subject}\n\n{body}"
    call = (f"Hi, is this {name}? I'm {CFG['sender_name']}, {CFG.get('role', 'a web developer')}. I saw your ad for {trade}. "
            + (f"I looked at your website and noticed: {issues[0][1].lower()}. " if issues else
               ("I couldn't find a website for you. " if not site else ""))
            + "Who handles that for you, and what's the best email to send a short plan to?")

    rows = "\n".join(f"| {i[1]} | {i[2]} | {i[3]} |" for i in issues) or "| (none detected automatically) | | |"
    if not site:
        rows = "\n".join([
            "| No website | Ad viewers have nowhere to check you out | Custom contractor website |",
            "| No quote form | Leads are lost when you can't pick up | Quote request form, call buttons |",
            "| Not findable by service and town | Only paid traffic reaches you | Local SEO and service pages |",
            "| No measurement | You can't tell which ad brings jobs | Analytics, pixel, call tracking |"])

    md = f"""# {name}
{area} · {trade} · priority score {score(lead)}/7

## Proof they are active
- Ad running since: {since or 'not recorded'}
- {lead.get('activity') or 'No other activity noted'}

## Contact
- Best channel: **{channel(lead)}**
- Email: {lead.get('email') or 'not found'}
- Phone: {lead.get('phone') or 'not found'}
- Facebook: {('https://www.facebook.com' + lead['page']) if lead.get('page') else 'not found'}
- Website: {site or 'none found'}

## What is wrong and how you help
{note}

| Problem | Why it costs them | Your fix |
|---|---|---|
{rows}

{quote(plan, p)}## Email
```
{email}
```

## Facebook message
```
{short}
```

## Call script
```
{call}
```
"""
    return md, {"score": score(lead), "name": name, "area": area, "website": site or "NONE", "issues": len(issues) if site else "",
                "plan": plan, "price": p["price"] if p else "", "email": lead.get("email", ""), "phone": lead.get("phone", ""),
                "channel": channel(lead), "status": "draft - not sent", "follow_up": "", "notes": ""}


def main():
    src = Path(sys.argv[1])
    leads = json.loads(src.read_text(encoding="utf-8"))
    out = ROOT / "reports" / src.stem
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for lead in leads:
        md, row = build(lead)
        slug = re.sub(r"[^a-z0-9]+", "-", lead["name"].lower()).strip("-")
        (out / f"{slug}.md").write_text(md, encoding="utf-8")
        row["report"] = f"reports/{src.stem}/{slug}.md"
        rows.append(row)
        print(f"{row['score']}  {row['name']:38} site={row['website'][:35]:35} issues={row['issues']}")
    rows.sort(key=lambda r: -r["score"])
    # tracker.csv keeps your status/follow-up/notes between runs.
    tracker = ROOT / "tracker.csv"
    old = {}
    if tracker.exists():
        with tracker.open(encoding="utf-8-sig", newline="") as f:
            old = {r["name"]: r for r in csv.DictReader(f)}
    for r in rows:
        if r["name"] in old:
            r.update({k: old[r["name"]][k] for k in ("status", "follow_up", "notes")})
        old[r["name"]] = r
    with tracker.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), extrasaction="ignore")
        w.writeheader()
        w.writerows(old.values())


if __name__ == "__main__":
    main()
