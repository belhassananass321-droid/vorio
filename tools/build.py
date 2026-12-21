#!/usr/bin/env python3
"""Builds the static vorioadvisory.com site from the VORIO Figma designs.

Run from the repo root:  python3 tools/build.py
Edit the SETTINGS block below for prices, links and proof, then rebuild and commit the HTML.
"""
import html, re, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from services_data import S as SERVICES, REG, GSA, MKT
from journeys import STAGES, STAGE_OF, PATHS_OF, EXTRAS, JOURNEYS
import legal
SV = {x['slug']: x for x in SERVICES}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import hashlib
# Version tag on site.css / site.js links so browsers fetch new styles right after a deploy
ASSET_V = hashlib.sha1(b"".join(open(os.path.join(ROOT, "assets", f), "rb").read() for f in ("site.css", "site.js"))).hexdigest()[:8]
SITE = "https://vorioadvisory.com"

# ---------------------------------------------------------------- SETTINGS
EMAIL = "elijah@vorioadvisory.com"
# Security (Boss 2026-12-16). After FormSubmit is activated, set FORM_ID to the random alias FormSubmit emails you,
# so the inbox address is no longer in the page source.
FORM_ID = ""
FORM_ACTION = f"https://formsubmit.co/{FORM_ID or EMAIL}"
# Content Security Policy: only this site's own files run; forms may only post to FormSubmit.
CSP = ("default-src 'self'; script-src 'self' https://app.cal.com; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
       "font-src 'self'; media-src 'self'; connect-src 'self' https://formsubmit.co https://app.cal.com https://cal.com; "
       "form-action 'self' https://formsubmit.co; base-uri 'self'; object-src 'none'; frame-src https://cal.com https://app.cal.com; "
       "upgrade-insecure-requests")
BOOK_URL = "/book"   # branded booking page with the Cal.com calendar (Boss 2026-12-21)
CAL_BASE = "elijah-stolarski-0biyzd"   # Cal.com user; events 15min (intro) and 30min (Boss 2026-12-21)
LINKEDIN_URL = "https://www.linkedin.com/in/elijahstolarski"   # Elijah's LinkedIn (no company page yet)
LINKEDIN_LABEL = "Elijah Stolarski on LinkedIn"
# Legal pages (Boss confirmed 2026-12-19: Vorio Advisory LLC, Virginia law)
LEGAL_ENTITY = "Vorio Advisory LLC"
LEGAL_STATE = "Virginia"
LEGAL_UPDATED = "December 19, 2026"
ADDRESS = "9211 Forest Hill Avenue, Suite 200, Richmond, VA 23235"
PHONE = "(540) 242-2647"                         # Boss OK 2026-12-11
PHONE_TEL = "+15402422647"
BOOK = "Book a free call"                         # one wording for the main action everywhere
STARTER_PRICE = "$2,500"                       # e.g. "$3,500". None shows "Price on request"
PREMIUM_COUNT = "60 submissions a month"                       # e.g. "60 submissions a month". None shows a neutral line
# Proof: only real, client-approved facts. Each item: (value, label, link or "")
PROOF = [("500+", "primes and partners in the Vorio network", "")]
# Team: (name, role, detail). Section is hidden while empty.
TEAM = [  # positions, not names (Boss, 2026-12-08). (position, what they do, photo or "")
    ("Founder & CEO", "Elijah Stolarski. Former U.S. Navy Aviation Boatswain’s Mate.", "/assets/ceo-now.jpg"),
    ("Proposal Managers", "Own each bid from compliance matrix to on-time submission.", ""),
    ("Capture & Bid Analysts", "Screen notices daily and make the bid or no-bid call with you.", ""),
    ("Pricing Analyst", "Builds every price from real supplier and subcontractor quotes.", ""),
    ("Certification & Compliance Specialist", "SAM, SBA certifications, CMMC and the paperwork that keeps you eligible.", ""),
    ("GSA Contracts Specialist", "Schedule offers, modifications and sales reporting.", ""),
    ("Client Success", "Your day-to-day contact, and your onboarding onto CIDK.", ""),
]
# Client spotlight. $5.6M+ / 35+ contracts from Boss (2026-12-08); agencies and $197K from public records.
# ROLE: what Vorio does for them, in one sentence; QUOTE: (text, who) once McCray approves. None hides the line.
SPOTLIGHT = dict(name="McCray Group Ventures", url="https://mccraygroupventures.com/", where="Charlotte, NC",
                 tag="SBA-certified service-disabled veteran-owned small business",
                 stats=[("$5.6M+", "in contract value"), ("35+", "contracts won"), ("7", "agencies awarding work"), ("30%", "win rate")],
                 agencies=["Veterans Affairs", "Air Force", "Army", "Homeland Security", "Interior", "USDA", "GSA"],
                 role="Vorio ran everything for them, from building their first federal pipeline to their first win.", quote=None)
# CEO: name shown in the CEO section signature. None shows the title only.
CEO_NAME = "Elijah Stolarski"
CEO_NAVY = "Aviation Boatswain’s Mate (Fuels), U.S. Navy, 2017–2020"
# Service prices approved by Boss on 2026-12-08: slug -> (price, unit, note)
# Boss (2026-12-11): only packs priced; Boss (2026-12-14): no prices at all. PRICES is kept for internal reference only.
SHOW_SERVICE_PRICES = False
SHOW_PRICES = False   # Boss 2026-12-14: no prices anywhere on the site, packs included. Every engagement is quoted after a call.
SHOW_BUNDLES = False
PACK_SVCS = {"bid-proposal-development", "proposal-management"}   # these ARE the monthly packs
def svc_price(slug):
    """(big, small, note) shown for a service, honouring SHOW_SERVICE_PRICES."""
    if SHOW_SERVICE_PRICES:
        return PRICES[slug]
    if slug in PACK_SVCS:
        return ("Custom quote", "", "Part of our monthly proposal packs of 10, 30 or 60 submissions, quoted after a free call.")
    return ("Custom quote", "", "Priced to your business after a free call.")
PRICES = {
    "sam-registration": ("$495", "one-time", "Includes your SBA DSBS profile. Renewals $295, free on any monthly pack."),
    "naics-dsbs": ("$295", "one-time", "Free with SAM registration."),
    "certifications": ("Free", "path review", "Part of the free company analysis. Each application is quoted after a free call."),
    "vosb-sdvosb": ("$695", "one-time", "SBA charges no fee for VetCert."),
    "wosb-edwosb": ("$695", "one-time", "SBA charges no fee for WOSB or EDWOSB."),
    "hubzone": ("$895", "one-time", "SBA charges no fee for HUBZone."),
    "8a-business-development": ("$3,500", "one-time", "Includes the disadvantage narrative and a tax and financial review. SBA charges no fee."),
    "minority-business-enterprise": ("$750", "+ certifier fee", "The certifying body’s own fee is passed through at cost."),
    "veteran-business-enterprise": ("$750", "+ certifier fee", "The certifying body’s own fee is passed through at cost."),
    "womens-business-enterprise": ("$750", "+ certifier fee", "The certifying body’s own fee is passed through at cost."),
    "cmmc-readiness": ("$4,950", "gap assessment", "Level 2 gap assessment and action plan. Technical fixes are quoted separately."),
    "capability-statements": ("$495", "one-time", "Includes a NAICS check and two rounds of revisions."),
    "past-performance": ("$750", "one-time", "Up to five write-ups and a reference plan."),
    "website-development": ("$3,500", "one-time", "Five pages built for federal buyers."),
    "supplier-diversity": ("$1,250", "one-time", "Setup on the supplier portals of the corporate buyers you target."),
    "email-marketing": ("$995", "/ month", "Steady outreach to buyers and primes."),
    "opportunity-intelligence": ("$495", "/ month", "A weekly list of vetted bids with a bid or no-bid call. Included in every proposal pack."),
    "bid-proposal-development": ("$2,500", "/ month and up", "Monthly packs of 10, 30 or 60 submissions. No per-proposal pricing."),
    "proposal-management": ("$2,500", "/ month and up", "Monthly packs of 10, 30 or 60 submissions. No per-proposal pricing."),
    "sbir-sttr": ("$9,500", "Phase I", "Phase II: $14,500. No success fee."),
    "gsa-schedule": ("$11,500", "in 3 payments", "Paid at start, at submission and at award. Upkeep after award: $750 a month."),
    "teaming-agreements": ("$795", "per agreement", "Partner search and work split included."),
    "contract-management": ("$1,500", "/ month per contract", "Deliverables, modifications, invoicing and option years."),
    "business-development": ("$3,500", "/ month", "An embedded business development lead for your pursuits."),
}
BUNDLES = [
    ("LAUNCH", "$1,495", "$190", "For firms just starting out.", ["SAM registration and DSBS profile", "WOSB or SDVOSB certification", "Capability statement", "Free CIDK onboarding"], "launch"),
    ("8(a) LAUNCH", "$3,995", "$495", "For firms going after 8(a) status.", ["SAM registration and DSBS profile", "8(a) application with narrative", "Capability statement", "Free CIDK onboarding"], "8a-launch"),
    ("GROWTH", "$19,500", "$1,750", "For firms ready to scale.", ["GSA Multiple Award Schedule", "Then 3 months of the Starter pack", "30 proposals over the 3 months", "3 months of GSA contract upkeep", "Opportunity intelligence included"], "growth"),
]
# --------------------------------------------------------------------------

e = html.escape

def br(s):
    return e(s).replace("\n", "<br />")

NAV = [("/services/", "Services"), ("/pricing", "Proposal packs"), ("/partners", "Partners"), ("/about", "About"), ("/contact", "Contact")]

def head(title, desc, path, ld=None):
    canon = SITE + (path if path != "/index" else "/").replace("/index", "/")
    ldj = ""
    if ld:
        ldj = '\n    <script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>"
    return f"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta http-equiv="Content-Security-Policy" content="{CSP}" />
    <meta name="referrer" content="strict-origin-when-cross-origin" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{e(title)}</title>
    <meta name="description" content="{e(desc)}" />
    <link rel="canonical" href="{canon}" />
    <meta property="og:type" content="website" />
    <meta property="og:url" content="{canon}" />
    <meta property="og:title" content="{e(title)}" />
    <meta property="og:description" content="{e(desc)}" />
    <meta property="og:image" content="{SITE}/assets/og-image.png" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta property="og:site_name" content="Vorio Advisory" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="theme-color" content="#0B1D36" />{ldj}
    <link rel="icon" href="/assets/v-mark.svg" type="image/svg+xml" />
    <link rel="preload" href="/assets/fonts/Inter-latin.woff2" as="font" type="font/woff2" crossorigin />
    <link rel="preload" href="/assets/fonts/InterTight-latin.woff2" as="font" type="font/woff2" crossorigin />
    <link rel="stylesheet" href="/assets/site.css?v={ASSET_V}" />
  </head>
  <body>
    <a class="skip" href="#main">Skip to content</a>
"""

def mega():
    cols = ""
    for k in ("start", "grow"):
        j = JOURNEYS[k]
        li = "".join(f'<li><a href="{j["path"]}#step-{i+1}"><b>0{i+1}</b>{e(st[0])}</a></li>' for i, st in enumerate(j["steps"]))
        cols += f'<div class="mega-col"><p class="eyebrow">{e(j["label"])}</p><ol>{li}</ol><a class="mega-go" href="{j["path"]}">See the full roadmap →</a></div>'
    cols += ('<div class="mega-col mega-shop"><p class="eyebrow">The one shop</p><ul>'
             f'<li><a href="/services/">All {len(SERVICES)} services</a></li><li><a href="/free-analysis">Free company analysis</a></li>'
             '<li><a href="/pricing">Monthly proposal packs</a></li><li><a href="/partners">Partner network</a></li><li><a href="/cidk">CIDK software</a></li><li><a href="/readiness">Readiness Score quiz</a></li><li><a href="/free-tools">Free tools</a></li></ul></div>')
    return f'<div class="mega"><div class="mega-in">{cols}</div></div>'

def nav(active):
    def one(h, t):
        cur = ' aria-current="page"' if h == active else ""
        if h == "/services/":
            return (f'<div class="has-mega"><a href="{h}"{cur} aria-haspopup="true">{t}<i class="caret"></i></a>{mega()}</div>'
                    '<a class="m-only" href="/start">Just starting out</a><a class="m-only" href="/grow">Ready to grow</a>')
        return f'<a href="{h}"{cur}>{t}</a>'
    links = "".join(one(h, t) for h, t in NAV)
    return f"""    <header class="nav">
      <div class="wrap nav-inner">
        <a class="brand" href="/" aria-label="Vorio Advisory home">
          <img src="/assets/v-mark.svg" alt="" width="36" height="35" />
          <span class="brand-text"><b>vorio</b><small>ADVISORY</small></span>
        </a>
        <button class="mobile-toggle" type="button" aria-label="Open menu" aria-controls="site-nav"><span></span><span></span><span></span></button>
        <nav class="navlinks" id="site-nav" aria-label="Primary">
          {links}
          <a class="btn btn-primary" href="{BOOK_URL}">{BOOK}&nbsp;→</a>
        </nav>
      </div>
    </header>
    <main id="main">
"""

def footer():
    li = f'<a href="{LINKEDIN_URL}" target="_blank" rel="noopener noreferrer">LinkedIn</a>' if LINKEDIN_URL else ""
    return f"""    </main>
    <footer class="px-ft">
      <div class="wrap">
        <div class="ft-grid">
          <div>
            <a class="brand" href="/" aria-label="Vorio Advisory home"><img src="/assets/v-mark-light.svg" alt="" width="36" height="35" /><span class="brand-text"><b>vorio</b><small>ADVISORY</small></span></a>
            <p class="ft-line">GovCon advisory and proposal teams for small federal contractors. Veteran-led.</p>
          </div>
          <div><p class="eyebrow">Services</p><a href="/services/sam-registration">SAM registration</a><a href="/services/certifications">Certifications</a><a href="/services/gsa-schedule">GSA Schedule</a><a href="/pricing">Proposal packs</a><a href="/services/">All services</a></div>
          <div><p class="eyebrow">Firm</p><a href="/about">About</a><a href="/partners">Partners</a><a href="/pricing">Proposal packs</a><a href="/cidk">CIDK software</a></div>
          <div><p class="eyebrow">Start free</p><a href="/free-analysis">Free company analysis</a><a href="/readiness">Readiness Score</a><a href="/free-tools">Free tools</a><a href="/bid-checklist">Bid checklist</a></div>
          <div><p class="eyebrow">Contact</p><a href="mailto:{EMAIL}">{EMAIL}</a><a href="{BOOK_URL}">{BOOK}</a><a href="tel:{PHONE_TEL}">{PHONE}</a>{li}<span>{e(ADDRESS)}</span></div>
        </div>
        <div class="ft-bottom">
          <span>© <span data-year>2026</span> Vorio Advisory LLC</span>
          <span>Vorio is an independent consulting business. It is not a government agency and is not affiliated with or endorsed by the SBA, GSA, SAM.gov or any other government body. Registering on SAM.gov is free. Government contracts are not guaranteed, and nothing on this site is legal, tax or financial advice.</span>
          <nav class="ft-legal" aria-label="Legal"><a href="/privacy">Privacy Policy</a><a href="/terms">Terms of Use</a><a href="/accessibility">Accessibility</a></nav>
        </div>
      </div>
    </footer>
    <a class="m-bar" href="{BOOK_URL}">{BOOK} <i>→</i></a>
    <script src="/assets/site.js?v={ASSET_V}" defer></script>
  </body>
</html>
"""

def write(path, title, desc, body, active=None, ld=None):
    for k in ('class="grid ', 'class="packs"', 'class="head"', 'class="faq"', 'class="strip"', 'class="ceo"'):
        body = body.replace(k, k[:-1] + ' reveal"' if k.endswith('"') else k.replace('grid ', 'grid reveal '))
    body = re.sub(r'<p class="eyebrow"( style="[^"]*")?>([^<]*)</p>', lambda m: f'<p class="kicker"{m.group(1) or ""}>{label_case(m.group(2))}</p>', body)
    out = head(title, desc, path, ld) + nav(active) + body + footer()
    if path == BOOK_URL:   # no "Book a call" bar on the booking page itself
        out = out.replace(f'    <a class="m-bar" href="{BOOK_URL}">{BOOK} <i>→</i></a>\n', '')
    if BOOK_URL.startswith("http"):
        out = out.replace(f'href="{BOOK_URL}"', f'href="{BOOK_URL}" target="_blank" rel="noopener noreferrer"')
    fp = os.path.join(ROOT, (path.strip("/") or "index") + ".html")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "w") as f:
        f.write(out)
    return path

KEEP_CAPS = {"CIDK", "GSA", "SAM", "SBA", "CMMC", "SBIR", "STTR", "UEI", "NAICS", "CEO"}
def label_case(t):
    """Section labels in sentence case, keeping acronyms."""
    if not t.isupper():
        return t
    words = []
    for i, w in enumerate(t.split(" ")):
        core = w.strip("?.,:·()")
        if core in ("GOVCON",):
            w = w.replace(core, "GovCon")
        elif core == "VORIO":
            w = w.replace(core, "Vorio")
        elif core in ("SAM.GOV",):
            w = w.replace(core, "SAM.gov")
        elif core in KEEP_CAPS:
            pass
        else:
            w = w.lower()
            if i == 0 or (words and words[-1] == "·"):
                w = w[:1].upper() + w[1:]
        words.append(w)
    out = " ".join(words)
    for a, b in (("Path a ", "Path A "), ("Linkedin", "LinkedIn"), (" elijah", " Elijah"), ("Vorio / north", "Vorio / North"), ("Path b ", "Path B "), ("Centralized integrated data knowledge", "Centralized Integrated Data Knowledge")):
        out = out.replace(a, b)
    return out

def secthead(eyebrow, title, lede=None, h="h2"):
    eyebrow = label_case(re.sub(r"^\d\d / ", "", eyebrow))  # numbering comes from CSS counters now
    l = f'<p class="lede">{e(lede)}</p>' if lede else ""
    if h == "h1":
        return f'<div class="phead"><p class="kicker">{e(eyebrow)}</p><h1>{br(title)}</h1><div class="sub">{l}</div></div>'
    return f'<div class="head{"" if lede else " solo"}"><p class="kicker"><span>{e(eyebrow)}</span></p><h2>{br(title)}</h2>{l}</div>'

def faq_html(items):
    return '<div class="faq">' + "".join(
        f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items) + "</div>"

def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

HELP = [("call", "A free call with Elijah"), ("analysis", "Free company analysis"), ("starter", "Starter pack"),
        ("team", "Team pack (pilot month)"), ("premium", "Premium pack"), ("partner", "Partnership"),
        ("registration", "SAM registration"), ("certification", "Certifications"), ("gsa", "GSA Schedule"),
        ("cmmc", "CMMC readiness"), ("sbir", "SBIR / STTR"), ("contract", "Contract management"),
        ("other", "Something else")]

def form(title, subject, fields, button, ok, select=True, message=False, form_id="form", dark=False):
    rows = []
    for pair in fields:
        cells = "".join(
            f'<label class="field"><span>{e(lbl)}</span><input name="{n}" type="{t}" maxlength="{254 if t == "email" else 120}"' + (" required" if req else "") +
            (f' autocomplete="{ac}"' if ac else "") + " /></label>" for (lbl, n, t, req, ac) in pair)
        rows.append(f'<div class="form-row">{cells}</div>' if len(pair) > 1 else cells)
    sel = ""
    if select:
        opts = "".join(f'<option value="{e(t)}" data-topic="{k}">{e(t)}</option>' for k, t in HELP)
        sel = f'<label class="field"><span>What can we help with?</span><select name="help_with">{opts}</select></label>'
    msg = '<label class="field"><span>Message (optional)</span><textarea name="message" maxlength="3000"></textarea></label>' if message else ""
    return f"""<form class="form js-send" id="{form_id}" method="post" action="{FORM_ACTION}" data-ok="{e(ok)}">
            <h2>{e(title)}</h2>
            <input type="hidden" name="_subject" value="{e(subject)}" />
            <input type="hidden" name="_template" value="table" />
            <input type="hidden" name="_captcha" value="false" />
            <input type="hidden" name="_blacklist" value="viagra, casino, crypto giveaway, seo services, backlinks, bitcoin" />
            <input class="hp" type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true" />
            {''.join(rows)}{sel}{msg}
            <button class="btn btn-primary btn-block" type="submit">{e(button)}&nbsp;→</button>
            <p class="form-status" role="status" hidden></p>
            <p class="note">Goes straight to {EMAIL}. We reply within one business day.</p>
            <p class="note consent">By sending this form you agree to our <a href="/privacy">Privacy Policy</a> and <a href="/terms">Terms of Use</a>. We use your details to answer this request. We will not add you to a newsletter without asking. Please do not include classified, CUI or export-controlled information.</p>
          </form>"""

NAME = [("First name", "first_name", "text", True, "given-name"), ("Last name", "last_name", "text", True, "family-name")]
WORK = [("Work email", "email", "email", True, "email"), ("Company name", "company", "text", True, "organization")]

def cta(title, body):
    return f"""      <section class="section dark px-closing">
        <div class="wrap px-close reveal">
          <div><p class="eyebrow">Next step</p><h2>{br(title)}</h2></div>
          <div class="side"><p>{e(body)}</p>
            <a class="btn btn-light" href="{BOOK_URL}">{BOOK} <i>→</i></a>
            <a class="tl light" href="/free-analysis">Get a free company analysis <i>→</i></a>
            <div class="cta-who"><img src="/assets/ceo-now.jpg" alt="Elijah Stolarski" width="44" height="44" /><p><b>You talk to {e(CEO_NAME or "our founder")}.</b><span>Founder &amp; CEO. Every first call is with him.</span></p></div>
          </div>
        </div>
      </section>
"""

PACK_ROWS = [
    # tier, price, count, best for, description, features, hot, topic, button
    ("STARTER", None, "10 submissions a month", "Firms starting to bid every month",
     "A steady rhythm of bids for firms that are new to federal work or bid a few times a month.",
     ["Bid sourcing matched to your NAICS codes", "Bid/no-bid call with you on every opportunity", "Compliance matrix for every bid", "Writing, pricing and submission prep", "Monthly pipeline review and report", "Free SAM renewal and CIDK onboarding"],
     False, "starter", "Talk about Starter"),
    ("TEAM", "$8,000", "30 submissions a month", "Firms that want real volume",
     "The core retainer. A named proposal lead and three times the volume. You can start with a pilot month.",
     ["Everything in Starter", "A named proposal lead", "Pricing built from real supplier quotes", "RFQs, RFPs and sources sought responses", "Weekly pipeline review", "Debrief requests after every award decision"],
     True, "team", "Ask about the pilot month"),
    ("PREMIUM", "$14,000", None, "Firms chasing larger, complex contracts",
     "High volume plus the bigger pursuits: multi-volume proposals, IDIQs and teaming with primes.",
     ["Everything in Team", "A dedicated proposal manager", "Multi-volume, IDIQ and task order proposals", "Teaming and subcontractor coordination", "Capture planning for your top pursuits", "Priority turnaround"],
     False, "premium", "Talk about Premium"),
]

def packs_html(full=True):
    out = []
    for i, (tier, price, count, best, desc, feats, hot, topic, btn) in enumerate(PACK_ROWS):
        if tier == "STARTER":
            price = STARTER_PRICE or None
        if count is None:
            count = PREMIUM_COUNT or "Volume agreed with you"
        tag = '<span class="tag">Most chosen</span>' if hot else ""
        if not SHOW_PRICES:
            price = None
        pr = (f'<p class="price">{price}</p><p class="per">per month</p>' if price
              else f'<p class="price">{e(count.split(" ")[0])}</p><p class="per">submissions a month · custom quote</p>')
        ul = ("<ul>" + "".join(f"<li>{e(f)}</li>" for f in feats) + "</ul>") if full else ""
        out.append(f'''<div class="pk{' feature' if hot else ''}"><p class="eyebrow"><span>{tier.title()}</span>{tag}</p>{pr}
              {f'<p class="count">{e(count)}</p>' if SHOW_PRICES else ''}<p class="desc">{e(desc)}</p><p class="best">Best for: {e(best)}</p>{ul}
              <a class="tl{' blue' if hot else ''}" href="/contact?topic={topic}#form">{e(btn)} <i>→</i></a></div>''')
    return '<div class="px-packs reveal">' + "".join(out) + "</div>"

# Full side-by-side comparison on /pricing. True = included, False = not included, text = detail.
PACK_COMPARE = [
    ("The basics", None),
    ("Submissions a month", ("10", "30", "60")),
    ("Price", ("Custom quote", "Custom quote", "Custom quote")),
    ("Pilot month", (False, True, False)),
    ("Contract term", ("Month to month", "Month to month", "Month to month")),
    ("Finding the right bids", None),
    ("Bid sourcing matched to your NAICS codes", (True, True, True)),
    ("Bid/no-bid call with you", (True, True, True)),
    ("Opportunity intelligence (Bid Radar)", (True, True, True)),
    ("Capture planning for top pursuits", (False, False, True)),
    ("Writing and pricing", None),
    ("Compliance matrix for every bid", (True, True, True)),
    ("Writing and submission prep", (True, True, True)),
    ("Pricing with real supplier quotes", ("Standard pricing", True, True)),
    ("Proposal types", ("RFQs and simple RFPs", "RFQs, RFPs, sources sought", "All, incl. multi-volume, IDIQ, task orders")),
    ("Teaming and sub coordination", (False, False, True)),
    ("Your team and reporting", None),
    ("Who runs your bids", ("Vorio proposal team", "A named proposal lead", "A dedicated proposal manager")),
    ("Pipeline review", ("Monthly", "Weekly", "Weekly")),
    ("Debrief requests after decisions", (False, True, True)),
    ("Turnaround", ("Standard", "Standard", "Priority")),
    ("Free SAM renewal and CIDK onboarding", (True, True, True)),
]

def compare_html():
    head = '<thead><tr><td></td><th>Starter</th><th class="hot">Team<small>MOST CHOSEN</small></th><th>Premium</th></tr></thead>'
    body = ""
    for label, vals in PACK_COMPARE:
        if vals is None:
            body += f'<tr class="grp"><th colspan="4">{e(label)}</th></tr>'
            continue
        cells = ""
        for i, v in enumerate(vals):
            cls = ' class="hot"' if i == 1 else ""
            if v is True:
                cells += f'<td{cls}><span class="yes" aria-label="Included">✓</span></td>'
            elif v is False:
                cells += f'<td{cls}><span class="no" aria-label="Not included">–</span></td>'
            else:
                cells += f"<td{cls}>{e(v)}</td>"
        body += f"<tr><th scope=\"row\">{e(label)}</th>{cells}</tr>"
    return f'<div class="cmp-wrap reveal"><table class="cmp">{head}<tbody>{body}</tbody></table></div>'

PACK_MONTH = [
    ("Day 1", "Kickoff", "We learn your capabilities, past work, NAICS codes and target agencies, and set up your CIDK workspace."),
    ("Every week", "Sourcing", "We find the bids that fit and bring each one to you with a bid or no-bid recommendation."),
    ("Each bid", "Build", "Compliance matrix, writing with your experts, pricing, and a final compliance check."),
    ("Each bid", "Your sign-off", "You review, approve the price, sign and submit. Nothing goes out without you."),
    ("Month end", "Report", "Pipeline, submissions, decisions and next month’s targets, in one short report."),
]

def month_html():
    return '<ol class="pmonth reveal">' + "".join(
        f'<li><p class="when">{e(w)}</p><h3>{e(t)}</h3><p>{e(d)}</p></li>' for w, t, d in PACK_MONTH) + "</ol>"

PARTNER_OPTS = [
    ("Network member", "Get found by primes in your state.",
     ["Your profile and capability statement shared with network primes in your state", "Alerts when a prime there needs a sub in your NAICS codes"],
     "Firms new to federal work that want to be found"),
    ("Teaming partner", "Get matched to live bids.",
     ["We match you to specific bids where a prime needs a sub", "We make the introduction", "We prepare your part of the proposal and the teaming agreement"],
     "Firms ready to sub now on live bids"),
    ("Strategic partner", "A steady flow of sub work.",
     ["A named Vorio lead runs your sub pursuits across the state", "Relationships with 3 to 5 target primes", "Every pursuit tracked in CIDK"],
     "Established firms that want a steady flow of sub work"),
]

def spotlight_html():
    sp = SPOTLIGHT
    if not sp: return ""
    stats = "".join(f'<div><b>{e(v)}</b><span>{e(l)}</span></div>' for v, l in sp["stats"])
    ag = "".join(f"<span>{e(a)}</span>" for a in sp["agencies"])
    role = f'<p class="sp-role">{e(sp["role"])}</p>' if sp.get("role") else ""
    q = f'<blockquote>“{e(sp["quote"][0])}”<cite>{e(sp["quote"][1])}</cite></blockquote>' if sp.get("quote") else ""
    return f"""      <section class="section spotlight">
        <div class="wrap">
          <div class="sp-card reveal">
            <div class="sp-left">
              <p class="eyebrow">CLIENT SPOTLIGHT</p>
              <div class="sp-logo"><img src="/assets/mccray-logo.png" alt="{e(sp["name"])} logo" width="200" height="80" loading="lazy" /></div>
              <h2>{e(sp["name"])}</h2>
              <p class="sp-tag">{e(sp["tag"])} · {e(sp["where"])}</p>
              {role}{q}
              <p class="sp-line">More than $5.6 million in contract value across 35+ contracts, with work for seven agencies.</p>
              <div class="sp-ag">{ag}</div>
              <a class="link" href="{sp["url"]}" target="_blank" rel="noopener noreferrer">Visit {e(sp["name"])} →</a>
            </div>
            <div class="sp-stats">{stats}</div>
          </div>
        </div>
      </section>
"""

def proof_html():
    cards = []
    for v, l, link in PROOF:
        inner = f'<p class="stat">{e(v)}</p><p class="stat-label">{e(l)}</p>'
        cards.append(f'<a class="card white" href="{e(link)}">{inner}</a>' if link else f'<div class="card white">{inner}</div>')
    return "".join(cards)

def team_html():
    if not TEAM:
        return ""
    cards = "".join((f'<div class="card white pos lead"><img src="{ph}" alt="Elijah Stolarski" width="96" height="96" /><p class="cat">POSITION</p><h3>{e(n)}</h3><p>{e(d)}</p></div>' if ph else
                     f'<div class="card white pos"><p class="cat">POSITION</p><h3>{e(n)}</h3><p>{e(d)}</p></div>') for n, d, ph in TEAM)
    return f'<section class="section bg-ivory"><div class="wrap">{secthead("WHO DOES THE WORK", "Who does the work", "The roles behind every Vorio client, from the first registration to the contract after the award.")}<div class="grid g4">{cards}</div></div></section>'

ORG_LD = {"@context": "https://schema.org", "@type": "ProfessionalService", "name": "Vorio Advisory", "url": SITE + "/",
          "logo": SITE + "/assets/v-mark.svg", "email": EMAIL, "telephone": PHONE_TEL, "image": SITE + "/assets/og-image.png",
          "description": "Outsourced proposal team and business development partner for small federal contractors.",
          "address": {"@type": "PostalAddress", "streetAddress": "9211 Forest Hill Avenue, Suite 200", "addressLocality": "Richmond",
                      "addressRegion": "VA", "postalCode": "23235", "addressCountry": "US"}}

HOME_FAQ = [
    ("What counts as a submission?", "One complete response to one solicitation, prepared to the bid’s instructions and handed to you for approval and signature."),
    ("Who approves pricing and submits?", "You do. We prepare the pricing with real supplier quotes; your authorized team approves, signs and submits."),
    ("Is SAM.gov registration free?", "Yes. Registering on SAM.gov costs nothing. Our fees are for optional consulting and proposal work, not a government registration fee."),
    ("Does working with Vorio guarantee a contract?", "No. Nobody can promise an award. We make sure every bid you send is one worth sending, and that it is compliant."),
    ("What is CIDK?", "Vorio’s partner software. Your pipeline, bids and deadlines live there, and you get a login from day one."),
]

def network_svg(seed=7, n=34, w=560, h=460):
    import random, math
    rnd = random.Random(seed)
    pts = [(w/2, h/2)]
    while len(pts) < n:
        x, y = rnd.uniform(24, w-24), rnd.uniform(24, h-24)
        if all(math.dist((x, y), q) > 52 for q in pts):
            pts.append((x, y))
    lines, pulses = [], []
    for i, a in enumerate(pts):
        near = sorted(range(len(pts)), key=lambda j: math.dist(a, pts[j]))[1:3]
        for j in near:
            if i < j or i == 0:
                b = pts[j]
                lines.append(f'<line x1="{a[0]:.0f}" y1="{a[1]:.0f}" x2="{b[0]:.0f}" y2="{b[1]:.0f}"/>')
    for j in sorted(range(1, len(pts)), key=lambda j: math.dist(pts[0], pts[j]))[:7]:
        b = pts[j]; d = rnd.uniform(0, 3)
        pulses.append(f'<line class="pulse" style="animation-delay:-{d:.1f}s" x1="{w/2:.0f}" y1="{h/2:.0f}" x2="{b[0]:.0f}" y2="{b[1]:.0f}"/>')
    dots = "".join(f'<circle class="node" style="animation-delay:-{rnd.uniform(0,4):.1f}s" cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice([3,3,4,5])}"/>' for x, y in pts[1:])
    return (f'<svg class="netmap" viewBox="0 0 {w} {h}" role="img" aria-label="Vorio network of primes and partners">'
            f'<g class="links">{"".join(lines)}</g><g class="pulses">{"".join(pulses)}</g><g>{dots}</g>'
            f'<circle class="hub-ring" cx="{w/2:.0f}" cy="{h/2:.0f}" r="26"/><circle class="hub" cx="{w/2:.0f}" cy="{h/2:.0f}" r="14"/>'
            f'<path transform="translate({w/2-6.5:.1f},{h/2-10:.1f}) scale(.5)" d="M13 0L15.9 13.1L26 16L15.9 18.9L13 40L10.1 18.9L0 16L10.1 13.1Z" fill="#fff"/></svg>')

FEED = [("SDVOSB", "VA Medical Center · HVAC preventive maintenance", "NAICS 238220", "BID"),
        ("8(a)", "Army · Help desk and IT support", "NAICS 541519", "BID"),
        ("WOSB", "DHS · Instructor-led training", "NAICS 611430", "REVIEW"),
        ("HUBZone", "USDA · Grounds maintenance", "NAICS 561730", "BID"),
        ("Small business", "Air Force · Custodial services", "NAICS 561720", "BID"),
        ("SDVOSB", "Navy · Fire alarm inspection", "NAICS 238210", "NO BID"),
        ("Total small business", "GSA · Office furniture install", "NAICS 238390", "BID"),
        ("WOSB", "Interior · Facilities support", "NAICS 561210", "REVIEW")]
def feed_html():
    rows = "".join(f'<li><span class="sa">{e(a)}</span><b>{e(t)}</b><span class="nc">{e(c)}</span><span class="dec d-{d.replace(" ", "").lower()}">{d}</span></li>' for a, t, c, d in FEED)
    return f'<div class="feed" aria-hidden="true"><ul class="feed-track">{rows}{rows}</ul></div>'


pages = []

def paths_html():
    cards = ""
    for n, k in enumerate(("start", "grow")):
        j = JOURNEYS[k]
        li = "".join(f"<li><span>0{i+1}</span>{e(st[0])}</li>" for i, st in enumerate(j["steps"]))
        cards += f"""<a class="path p-{k}" href="{j['path']}">
              <span class="path-tag">PATH {'AB'[n]}</span>
              <h3>{e(j['label'])}</h3>
              <p class="path-who">“{e(j['short'])}.”</p>
              <ol class="path-steps">{li}</ol>
              <span class="path-go">See your roadmap <i>→</i></span>
            </a>"""
    return f"""      <section class="section paths-sec">
        <div class="wrap">
          {secthead("WHERE ARE YOU TODAY?", "Pick your path.\nWe handle the rest.", "Registering for the first time or bidding every week, every service you need is under one roof, in the order you need it.")}
          <div class="paths">{cards}</div>
        </div>
      </section>
"""
PATHS_HTML = paths_html() + """      <section class="quiz-band">
        <div class="wrap">
          <div class="qb-dial" aria-hidden="true"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="50"/><circle cx="60" cy="60" r="50" class="qb-fill"/></svg><b>?</b></div>
          <div><p class="eyebrow">FREE · 2 MINUTES</p><h2>Not sure which path? Get your GovCon Readiness Score.</h2></div>
          <a class="btn btn-primary" href="/readiness">Take the quiz&nbsp;→</a>
        </div>
      </section>
"""

# Boss 2026-12-14: real CIDK screen recordings (sample data). Loops load only when on screen; poster = still.
CIDK_DIMS = {'dashboard': (1600, 722), 'capture': (1600, 1070), 'sourcing': (1600, 960), 'proposals': (1600, 1196), 'operations': (1600, 1330), 'intelligence': (1600, 1254), 'security': (1600, 868), 'map': (1600, 704)}
def cvid(name, alt, cls="cm-img", extra="", tag=True, lazy=True):
    w, h = CIDK_DIMS[name]
    t = '<span class="demo-tag">Sample data</span>' if tag else ''
    return (f'<figure class="{cls} cvid{extra}"><video muted loop playsinline preload="none" width="{w}" height="{h}" '
            f'poster="/assets/cidk/{name}.jpg" data-src="/assets/cidk/{name}.mp4" aria-label="{e(alt)}"></video>'
            f'<button class="vbtn" type="button" aria-label="Pause the CIDK recording" hidden></button>{t}</figure>')

CIDK_TEASER = f"""      <section class="section cidk-teaser">
        <div class="wrap">
          <div class="ct-grid">
            <div>
              <p class="eyebrow">INCLUDED FREE · CIDK</p>
              <h2>Your whole pipeline,<br />in one workspace.</h2>
              <p class="lede">Every Vorio client gets free onboarding onto CIDK, our partner software. Notices screened, bids priced and contracts run, from notice to closeout. You see everything we do, live.</p>
              <div class="actions"><a class="btn btn-primary" href="/cidk">Take the CIDK tour&nbsp;→</a><a class="btn btn-outline" href="/free-analysis">Get onboarded free</a></div>
            </div>
            {cvid("dashboard", "CIDK dashboard recording, sample data", "ct-shot")}
          </div>
        </div>
      </section>
"""
# ---------------------------------------------------------------- HOME
svc_cards = [
    ("01", "Build your foundation", "SAM registration", "Registration, updates and renewals with a clear view of what is required.", "/services/sam-registration", "Explore registration"),
    ("02", "Stand apart", "Small business certifications", "Eligibility and applications for WOSB, SDVOSB, HUBZone and 8(a).", "/services/certifications", "Explore certifications"),
    ("03", "Open new doors", "GSA Schedule support", "Readiness, offer preparation and the steps toward a Multiple Award Schedule.", "/services/gsa-schedule", "Explore GSA support"),
    ("04", "Find your fit", "Opportunity intelligence", "Bids matched to your NAICS codes, set-asides and capacity, with a bid/no-bid call on each.", "/services/opportunity-intelligence", "See how we qualify bids"),
    ("05", "Tell your story", "Capability statements", "A one-page introduction buyers and primes can read in a minute.", "/services/capability-statements", "Shape your statement"),
    ("06", "Put your best bid forward", "Proposal development", "Compliance matrix, writing, pricing with real supplier quotes and submission prep.", "/pricing", "See the monthly packs"),
]
svc_html = "".join(f"""<a class="card" href="{h}"><div class="card-top"><span class="num-badge">{n}</span><span class="cat">{e(c)}</span></div>
              <h3>{e(t)}</h3><p>{e(d)}</p><span class="link">{e(l)} →</span></a>""" for n, c, t, d, h, l in svc_cards)
partner_cards = "".join(f'<div class="card white"><h3>{e(t)}</h3><p>{e(" ".join(f))}</p><p class="cat">BEST FOR</p><p style="color:var(--navy);font-weight:600;font-size:14px">{e(b)}</p></div>'
                        for t, d, f, b in PARTNER_OPTS)
method = [("01", "Qualify", "We check fit, eligibility and capacity before anyone writes a word."),
          ("02", "Position", "Registrations, certifications and teaming that make you eligible and credible."),
          ("03", "Pursue", "Compliance matrix, writing and pricing with real supplier quotes."),
          ("04", "Win", "Final checks, your approval and signature, then submission on time.")]
method_html = "".join(f'<div class="card"><p class="n">{n}</p><h3>{t}</h3><p>{e(d)}</p></div>' for n, t, d in method)

TICK = ["Veterans Affairs", "Air Force", "Army", "Navy", "Homeland Security", "Interior", "USDA", "GSA", "Health and Human Services", "Transportation"]
tick = "".join(f"<span>✦ {t.upper()}</span>" for t in TICK)
ceo_sig = f'<i class="signature">{e(CEO_NAME or "[ Signature ]")}</i>{e(CEO_NAME or "[ Name ]")}<span>Founder &amp; CEO, Vorio Advisory</span>'
CEO_HTML = f"""      <section class="section bg-ivory" id="ceo">
        <div class="wrap ceo">
          <div class="ceo-photos">
            <figure class="then"><img src="/assets/ceo-navy-duo.jpg" alt="{e(CEO_NAME or 'Vorio’s CEO')} in U.S. Navy uniform" width="480" height="640" /><figcaption>THEN · {e(CEO_NAVY.upper())}</figcaption></figure>
            <figure class="now"><img src="/assets/ceo-now-duo.jpg" alt="{e(CEO_NAME or 'Vorio’s CEO')} today" width="400" height="400" /><figcaption>NOW · FOUNDER &amp; CEO</figcaption></figure>
          </div>
          <div>
            <p class="eyebrow">A WORD FROM THE CEO</p>
            <blockquote>Our philosophy is simple: as you grow, we grow.</blockquote>
            <div class="letter">
              <p>{e("During my time in the United States Navy as an Aviation Boatswain’s Mate (Fuels) aboard an aircraft carrier, I gained a firsthand appreciation for the role government contractors play in supporting our nation's military. Working in a fast-paced environment where the safe and continuous fueling of naval aircraft was essential to mission readiness, I saw the importance of the contractors who helped maintain our critical systems, equipment, and operational capabilities.")}</p>
              <p>{e('As I transitioned into the government contracting industry, I began to recognize a challenge that many businesses face. Some of the most capable companies have the expertise and resources to perform government contracts but lack the time or dedicated personnel to pursue them effectively.')}</p>
              <p>{e('That is why I founded Vorio Advisory.')}</p>
              <p>{e('I wanted to build a company that gives business owners the ability to pursue government contracting opportunities without taking their attention away from running their businesses. From opportunity identification and supplier sourcing to pricing, proposal development, and submission, we work alongside our clients throughout the procurement process.')}</p>
              <p>{e('I believe in doing business with transparency, accountability, and a genuine commitment to the success of those we work with. That is why we make our pricing straightforward and align our growth with yours.')}</p>
              <p>{e('Our philosophy is simple: as you grow, we grow.')}</p>
              <p>{e('I look forward to earning your trust and contributing to the continued success of your business.')}</p>
              <p>{e('Sincerely,')}</p>
            </div>
            <p class="sig">{ceo_sig}</p>
            {f'<p style="margin-top:14px"><a class="link" href="{LINKEDIN_URL}" target="_blank" rel="noopener noreferrer">Connect with Elijah on LinkedIn →</a></p>' if LINKEDIN_URL else ""}
          </div>
        </div>
      </section>
"""
PROMISE_HTML = """      <section class="promise-band">
        <div class="wrap reveal">
          <img src="/assets/star.svg" alt="" width="26" height="40" />
          <h2>The more you grow,<br /><em>we grow.</em></h2>
          <p>VORIO, FROM βόρειος: THE NORTH</p>
        </div>
      </section>
"""
proof_sec = "" if len(PROOF) < 2 else f"""      <section class="section tight bg-ivory"><div class="wrap"><div class="proof-head"><p class="eyebrow">PROOF, NOT PROMISES</p></div><div class="grid g4">{proof_html()}</div></div></section>
"""
def stages_html():
    """Home: the five stages as tabs. Click or hover a stage, its services show on the right."""
    tabs, panels = "", ""
    for i, (key, num, name, line) in enumerate(STAGES):
        svcs = [x for x in SERVICES if STAGE_OF[x["slug"]] == key]
        on = i == 0
        tabs += (f'<li role="presentation"><button type="button" role="tab" id="st-t{i}" aria-controls="st-p{i}" aria-selected="{"true" if on else "false"}" data-i="{i}">'
                 f'<span class="n">{num}</span><span class="nm">{e(name)}</span><span class="ct">{len(svcs)} services</span></button></li>')
        lis = "".join(f'<li><a href="/services/{x["slug"]}"><span><b>{e(x["name"])}</b><small>{e(" · ".join(x["summary"][:3]))}</small></span><i>→</i></a></li>' for x in svcs)
        panels += (f'<div class="st-panel{" on open" if on else ""}" role="tabpanel" id="st-p{i}" aria-labelledby="st-t{i}" data-i="{i}">'
                   f'<button type="button" class="st-mob" aria-expanded="{"true" if on else "false"}"><span class="n">{num}</span>{e(name)}<i>+</i></button><p class="st-line">{e(line)}</p><ul>{lis}</ul></div>')
    return f'<div class="px-tabs reveal"><ol class="st-list" role="tablist" aria-label="GovCon stages">{tabs}</ol><div class="st-panels">{panels}</div></div>'

def rows_html(items):
    """Hairline rows: (number, title, text, extra-html)."""
    return '<div class="px-rows reveal">' + "".join(
        f'<div class="row"><p class="n">{n}</p><h3>{e(t)}</h3><div><p>{e(d)}</p>{x}</div></div>' for n, t, d, x in items) + "</div>"

def px_paths():
    cols = ""
    for n, k in enumerate(("start", "grow")):
        j = JOURNEYS[k]
        li = "".join(f"<li>{e(st[0])}</li>" for st in j["steps"])
        cols += (f'<div class="px-path"><p class="eyebrow">Path {"AB"[n]}</p><h3>{e(j["label"])}</h3><p class="q">“{e(j["short"])}.”</p>'
                 f'<ol>{li}</ol><a class="tl light" href="{j["path"]}">See the {"starting" if k == "start" else "growth"} roadmap <i>→</i></a></div>')
    return f'<div class="px-paths reveal">{cols}</div>'

sp = SPOTLIGHT
def _num(v):
    if v == "$5.6M+":
        return '<b>$5.6M+</b>'
    if v.endswith("%") and v[:-1].isdigit():
        return f'<b data-count="{v[:-1]}" data-post="%">{v}</b>'
    if v.endswith("+") and v[:-1].isdigit():
        return f'<b data-count="{v[:-1]}" data-post="+">{v}</b>'
    if v.isdigit():
        return f'<b data-count="{v}">{v}</b>'
    if v.startswith("$") and v.endswith("K"):
        return f'<b data-count="{v[1:-1]}" data-pre="$" data-post="K">{v}</b>'
    return f"<b>{e(v.replace('Sep 2024', 'Sep ’24'))}</b>"
case_nums = "".join(f"<div>{_num(v)}<span>{e(l[0].upper() + l[1:])}</span></div>" for v, l in sp["stats"] if v != "$5.6M+")
agencies = "".join(f"<span>{e(a)}</span>" for a in sp["agencies"])
partner_rows = rows_html([(f"0{i+1}", t, d, f'<p class="best">Best for: {e(b)}</p>') for i, (t, d, f, b) in enumerate(PARTNER_OPTS)])
home = f"""      <section class="px-hero">
        <div class="wrap">
          <p class="kicker hero-kick"><img class="hero-star" src="/assets/star.svg" alt="" width="16" height="24" />Direction that wins work · Veteran-led</p>
          <h1><span class="ln"><span>Federal contract support</span></span><span class="ln"><span class="blu">for small businesses.</span></span></h1>
          <div class="hero-sub reveal">
            <p class="lede">Small contractors rarely lose federal work on capability. They lose it to time, paperwork and process. Vorio carries that load, from registration to award, so your team stays on the work it does best.</p>
            <div class="acts"><a class="btn btn-primary" href="{BOOK_URL}">{BOOK} <i>→</i></a><a class="tl" href="/free-analysis">Get a free company analysis <i>→</i></a></div>
          </div>
          <div class="facts reveal">
            <div><b>$5.6M+</b><span>in contract value won for our client McCray Group Ventures</span></div>
            <div><b data-count="500" data-post="+">500+</b><span>primes and partners in the Vorio network</span></div>
            <div><b data-count="{len(SERVICES)}">{len(SERVICES)}</b><span>GovCon services, one accountable team</span></div>
            <div><b>Free</b><span>call with the founder. You leave with a plan.</span></div>
          </div>
        </div>
      </section>
      <section class="section" style="padding-top:clamp(40px,5vw,72px)">
        <div class="wrap">
          {secthead("Client story", "How McCray Group Ventures\nwon its first federal work")}
          <div class="px-case">
            <div class="reveal"><a href="{sp["url"]}" target="_blank" rel="noopener noreferrer"><img class="case-logo" src="/assets/mccray-logo.png" alt="{e(sp["name"])}" width="200" height="80" /></a><p class="eyebrow" style="margin-top:18px">SDVOSB · {e(sp["where"])}</p></div>
            <div>
              <p class="big reveal">{e(sp["name"])} came to Vorio with a strong team and no federal pipeline. We ran everything for them, from building that first pipeline to their first win. Since then, the work has kept coming.</p>
              <div class="case-nums reveal">{case_nums}</div>
              
            </div>
          </div>
        </div>
      </section>
      <section class="section bg-white">
        <div class="wrap">
          {secthead("What we do", "Everything between you and a federal award.", "Five stages, 24 services, one team. Start wherever you are today. We take you to the next stage, and the one after that.")}
          {stages_html()}
          <p style="margin-top:40px;display:flex;gap:16px 36px;flex-wrap:wrap"><a class="tl" href="/services/">See all {len(SERVICES)} services <i>→</i></a><a class="tl" href="/start">New to federal work? See the starting roadmap <i>→</i></a><a class="tl" href="/readiness">Take the 2-minute Readiness Score <i>→</i></a></p>
        </div>
      </section>
      <section class="section">
        <div class="wrap">
          {secthead("Proposal packs", "Monthly proposal packs", "One team finds the bids, writes the proposals, prices them with real supplier quotes and gets them submitted. You approve and sign every one.")}
          {packs_html(full=False)}
          <p style="margin-top:40px"><a class="tl" href="/pricing">Compare the packs <i>→</i></a></p>
        </div>
      </section>
      <section class="section bg-white">
        <div class="wrap">
          {secthead("Also included", "CIDK software and the partner network")}
          <div class="px-duo">
            <div>{cvid("dashboard", "CIDK dashboard recording, sample data", "px-shot")}
              <h3>CIDK pipeline software, free for clients</h3><p>Notices screened, bids priced and contracts run, in one workspace. You see everything we do, live.</p>
              <a class="tl" href="/cidk">Take the CIDK tour <i>→</i></a></div>
            <div><h3>Sub work in your state, through 500+ primes and partners</h3><p>Partners get introductions to primes that need what they do, as a network member, teaming partner or strategic partner. Terms are agreed with each partner.</p>
              <a class="tl" href="/partners">See partner options <i>→</i></a></div>
          </div>
        </div>
      </section>
      <section class="section bg-ivory">
        <div class="wrap">
          {secthead("Leadership", "A letter from our founder")}
          <div class="px-lead">
            <figure class="reveal"><img src="/assets/ceo-navy-duo.jpg" alt="Elijah Stolarski in U.S. Navy uniform" /><div class="inset"><img src="/assets/ceo-now-duo.jpg" alt="Elijah Stolarski today" /></div>
              <figcaption class="eyebrow">Then: Aviation Boatswain’s Mate (Fuels), U.S. Navy · Now: Founder &amp; CEO</figcaption></figure>
            <div class="reveal"><blockquote>Our philosophy is simple: as you grow, we grow.</blockquote>
              <div class="letter"><p>{e('As I transitioned into the government contracting industry, I began to recognize a challenge that many businesses face. Some of the most capable companies have the expertise and resources to perform government contracts but lack the time or dedicated personnel to pursue them effectively.')}</p>
              <p>{e('That is why I founded Vorio Advisory.')}</p></div>
              <p class="sig">{e(CEO_NAME)}</p><p class="eyebrow">Founder &amp; CEO</p>
              <p style="margin-top:30px;display:flex;gap:36px;flex-wrap:wrap"><a class="tl" href="/about#ceo">Read the full letter <i>→</i></a><a class="tl" href="{LINKEDIN_URL}" target="_blank" rel="noopener noreferrer">Connect on LinkedIn <i>→</i></a></p></div>
          </div>
        </div>
      </section>
      <section class="section">
        <div class="wrap">
          {secthead("Questions", "Common questions")}
          {faq_html(HOME_FAQ)}
          <p style="margin-top:36px"><a class="tl" href="/contact">Have a different question? Let’s talk <i>→</i></a></p>
        </div>
      </section>
{PROMISE_HTML}      <section class="section dark px-closing">
        <div class="wrap px-close has-form">
          <div class="reveal"><p class="eyebrow">Next step</p><h2>Book a free call<br />with Elijah</h2>
            <p class="side-p">A quick 15-minute intro or a 30-minute working session. Bring your NAICS codes and the work you want to win. You leave with a plan, whether or not we work together.</p>
            <div class="acts"><a class="btn btn-light" href="{BOOK_URL}">{BOOK} <i>→</i></a><a class="tl light" href="mailto:{EMAIL}">{EMAIL} <i>→</i></a></div></div>
          {form("Or send us a note", "New enquiry from vorioadvisory.com (home)", [NAME, WORK, [("UEI or CAGE code (optional)", "uei_cage", "text", False, ""), ("NAICS codes (optional)", "naics", "text", False, "")]], "Request a consultation", "Received. We will reply within one business day.", form_id="home-form")}
        </div>
      </section>
"""
pages.append(write("/index", "Federal Proposal Team for Small Businesses | Vorio Advisory",
                   "Vorio is the outsourced proposal team for small federal contractors: bids found, priced with real supplier quotes and submitted. Monthly proposal packs, quoted after a free call. Free company analysis.",
                   home, "/", [ORG_LD, faq_ld(HOME_FAQ)]))

# ---------------------------------------------------------------- PRICING
def bundles_html():
    out = ""
    for tier, price, save, desc, feats, topic in BUNDLES:
        name = "8(a) Launch" if tier == "8(a) LAUNCH" else tier.title()
        out += (f'<div class="brow"><h3>{e(name)}</h3><div><p class="for">{e(desc)}</p><p>{e(" · ".join(feats))}</p></div>'
                f'<div><b>{price}</b><small>Save {save}</small></div><a class="tl" href="/contact?topic={topic}#form">Start <i>→</i></a></div>')
    return f'<div class="px-blist reveal">{out}</div>'

def pricelist_html():
    out = ""
    for key, num, name, line in STAGES:
        rows = "".join(f'<a class="pl-row" href="/services/{x["slug"]}"><span>{e(x["name"])}</span><b class="go" aria-hidden="true">→</b></a>'
                       for x in SERVICES if STAGE_OF[x["slug"]] == key)
        out += f'<div class="pl-col"><p class="n">{num}</p><h3>{e(name)}</h3>{rows}</div>'
    return out

PRICING_FAQ = [
    ("What counts as a submission?", "One complete response to one solicitation, prepared to the bid’s instructions and handed to you for approval and signature."),
    ("How much does a pack cost?", "Every engagement is quoted for your business after a free call, based on your volume and the kind of bids you go after. You get the quote in writing before any work starts."),
    ("What is the pilot month?", "The Team pack can start with a pilot month, so you can see the work before committing to a full monthly plan."),
    ("Who approves pricing and submits?", "You do. We build the pricing from real supplier quotes; your authorized team approves, signs and submits."),
    ("Is registration or certification work included?", "Every pack includes free SAM renewal, opportunity intelligence and CIDK onboarding. Other services are quoted separately after a free call, based on what your business needs."),
    ("Can I change packs or cancel?", "Yes. Every pack is month to month. Move up or down a pack, or cancel, with notice before your next month starts."),
    ("What if there aren’t enough good bids in a month?", "We never submit a weak bid just to fill a count. If the right opportunities aren’t there, we tell you, and the unused submissions carry over to the next month."),
    ("Which pack should I start with?", "Most firms new to federal work start with Starter. Firms already bidding often start with the Team pilot month. The free company analysis shows how many fitting bids you could chase each month."),
]
incl = [("01", "Qualify", "We read the solicitation and make a bid/no-bid call with you."),
        ("02", "Map", "Instructions and evaluation factors become a compliance matrix."),
        ("03", "Write and price", "Sections drafted with your experts; pricing built from real supplier quotes."),
        ("04", "Hand off", "Final compliance check, then your approval, signature and submission.")]
other = [("SAM registration and renewals", "Registration itself is free on SAM.gov. We prepare your information and work through validation.", "/services/sam-registration"),
         ("Certifications", "8(a), WOSB / EDWOSB, VOSB / SDVOSB, HUBZone, and MBE, VBE and WBE supplier credentials.", "/services/certifications"),
         ("GSA Multiple Award Schedule", "Readiness review, offer package and planning for life after award.", "/services/gsa-schedule")]
pricing = f"""      <section class="pagehero">
        <div class="wrap">
          <p class="crumb"><a href="/">Home</a> / Proposal packs</p>
          {secthead("Proposal packs", "Monthly proposal packs", "Three monthly proposal packs. Every engagement is quoted for your business after a free call, in writing, before any work starts.", "h1")}
        </div>
      </section>
      <section class="section" style="padding-top:0">
        <div class="wrap">
          {secthead("The packs", "Three packs, one standard of work")}
          {packs_html()}
          <p class="fine">Every pack includes free SAM renewal, opportunity intelligence and CIDK onboarding. Month to month.</p>
        </div>
      </section>
      <section class="section bg-white">
        <div class="wrap">
          {secthead("Compare the packs", "Compare the packs", "Same team, same process, same quality on every bid. The packs differ in volume, who runs your bids and how complex the work gets.")}
          {compare_html()}
        </div>
      </section>
      <section class="section">
        <div class="wrap">
          {secthead("Your first month", "How a pack month works")}
          {month_html()}
        </div>
      </section>
      <section class="section" style="padding-top:0">
        <div class="wrap">
          {secthead("In every submission", "What a submission includes.")}
          {rows_html([(n, t, d, "") for n, t, d in incl])}
        </div>
      </section>
{f"""      <section class="section bg-ivory">
        <div class="wrap">
          {secthead("Bundles", "Service bundles", "The services most firms buy together, at one price.")}
          {bundles_html()}
        </div>
      </section>
""" if SHOW_BUNDLES else ""}      <section class="section">
        <div class="wrap">
          {secthead("Every service", "Every service, A to Z", "Registration, certifications, visibility, winning bids and scaling up. Each one is quoted for your business after a free call.")}
          <div class="pricelist reveal">{pricelist_html()}</div>
        </div>
      </section>
      <section class="section" style="padding-top:0">
        <div class="wrap">
          {secthead("Questions", "Questions about packs and quotes")}
          {faq_html(PRICING_FAQ)}
        </div>
      </section>
{cta("Not sure which pack fits?", "Start with the free company analysis. It shows how many bids you could be going after each month.")}"""
pages.append(write("/pricing", "Federal Proposal Writing Packs for Small Businesses | Vorio Advisory",
                   "Vorio proposal packs: Starter for 10 submissions a month, Team for 30, Premium for 60. Every engagement is quoted after a free call.",
                   pricing, "/pricing", [faq_ld(PRICING_FAQ)]))

# ---------------------------------------------------------------- PARTNERS
popts = "".join(f"""<div class="card white"><h3>{e(t)}</h3><p>{e(d)}</p><ul class="ticks" style="margin:0">{''.join(f'<li style="color:var(--navy)">{e(x)}</li>' for x in f)}</ul>
              <p class="cat" style="margin-top:8px">BEST FOR</p><p style="color:var(--navy);font-weight:600;font-size:14px">{e(b)}</p>
              <a class="btn btn-outline" style="margin-top:auto;justify-content:center" href="#form">Apply as a {e(t.lower())}&nbsp;→</a></div>""" for t, d, f, b in PARTNER_OPTS)
how = [("01", "Profile", "We review your capabilities, NAICS codes, certifications and state."),
       ("02", "Match", "We find primes in the network that need what you do."),
       ("03", "Introduce", "We make the introduction and prepare your part of the bid."),
       ("04", "Track", "Every pursuit lives in CIDK, so you see where each one stands.")]
partners = f"""      <section class="pagehero gridbg">
        <div class="wrap">
          <p class="crumb"><a href="/">Home</a> / Partners</p>
          {secthead("THE VORIO NETWORK", "Sub work in your state,\nthrough 500+ primes and partners.", "Primes need capable small businesses for their teams. We know who they are and what they need. Partners get the introductions.", "h1").replace('<h1>', '<h1 class="page-title">')}
          <div class="hero-net">{network_svg(11, 40)}</div>
          <div class="actions"><a class="btn btn-primary" href="#form">Become a partner&nbsp;→</a><a class="btn btn-outline-light" href="{BOOK_URL}">{BOOK}</a></div>
        </div>
      </section>
      <section class="section">
        <div class="wrap">
          {secthead("THREE WAYS IN", "Pick how involved you want us to be.", "Every option gives you access to the network. Terms are agreed with each partner.")}
          <div class="grid g3">{popts}</div>
        </div>
      </section>
      <section class="section bg-ivory">
        <div class="wrap">
          {secthead("HOW IT WORKS", "From first call to first sub award.")}
          <div class="grid g4">{''.join(f'<div class="card white"><p class="n">{n}</p><h3>{t}</h3><p>{e(d)}</p></div>' for n, t, d in how)}</div>
        </div>
      </section>
      <section class="section">
        <div class="wrap split form-right">
          <div>{secthead("APPLY", "Want primes to find you?", "Tell us your state, NAICS codes and certifications. We will tell you which partner option fits.")}</div>
          {form("Become a partner", "Partnership enquiry from vorioadvisory.com", [NAME, WORK, [("State", "state", "text", True, "address-level1"), ("NAICS codes", "naics", "text", False, "")], [("Certifications held (optional)", "certifications", "text", False, "")]], "Send partner enquiry", "Received. We will reply within one business day.", select=False, message=True)}
        </div>
      </section>
"""
pages.append(write("/partners", "Subcontracting Partnerships for Small Contractors | Vorio Advisory",
                   "Join Vorio's network of 500+ primes and partners and win subcontract work in your state. Network member, teaming partner or strategic partner.",
                   partners, "/partners"))

# ---------------------------------------------------------------- FREE ANALYSIS
fa_items = [("01", "Your SAM.gov record", "Registration status, expiry date, and anything that would stop an award."),
            ("02", "Certifications and NAICS fit", "Which set-asides you qualify for, and which codes buyers search for you under."),
            ("03", "Past awards", "What you, and firms like you, have won, from public award records."),
            ("04", "Matched open bids", "Live opportunities that fit your codes, set-asides and capacity."),
            ("05", "CIDK onboarding", "Your own pipeline in CIDK, Vorio’s partner software, with the matched bids loaded.")]
fa = f"""      <section class="pagehero gridbg">
        <div class="wrap">
          <p class="crumb"><a href="/">Home</a> / Free company analysis</p>
          <div class="split form-right">
            <div>
              <p class="eyebrow">FREE. NO OBLIGATION.</p>
              <h1 class="page-title" style="margin:16px 0 20px">Know where you stand in federal contracting.</h1>
              <p class="lede muted" style="font-size:18px">We review your company the way a contracting officer would, then send a plain-language write-up and walk you through it in 15 minutes. It costs nothing.</p>
              <ol class="steps">{''.join(f'<li><span class="n">{n}</span><div><h2>{e(t)}</h2><p>{e(d)}</p></div></li>' for n, t, d in fa_items)}</ol>
            </div>
            {form("Request your free analysis", "Free company analysis request", [NAME, WORK, [("UEI or CAGE code", "uei_cage", "text", False, ""), ("NAICS codes (if you know them)", "naics", "text", False, "")], [("Certifications held (optional)", "certifications", "text", False, ""), ("State", "state", "text", False, "address-level1")]], "Send me my analysis", "Received. We will start your analysis and reply within one business day.", select=False)}
          </div>
        </div>
      </section>
"""
pages.append(write("/free-analysis", "Free Federal Contracting Company Analysis | Vorio Advisory",
                   "Get a free analysis of your federal readiness: SAM record, certifications, NAICS codes, past awards and matched open bids, plus onboarding onto CIDK.",
                   fa, "/free-analysis"))

# ---------------------------------------------------------------- ABOUT
flow = [("01", "Capture", "Bids sourced from SAM.gov and our capture tools, qualified against your profile."),
        ("02", "Bid approval", "You decide bid or no-bid on every opportunity."),
        ("03", "Dedicated ops", "Writing, sourcing real supplier quotes and peer QA."),
        ("04", "Submission", "Final compliance check, your signature, on-time submission.")]
about = f"""      <section class="pagehero gridbg">
        <div class="wrap">
          <p class="crumb"><a href="/">Home</a> / About</p>
          <div class="about-hero">
            <div>{secthead("ABOUT VORIO", "A veteran-led GovCon team for small businesses.", "Vorio is a business development partner for small firms going after government and commercial work. We find the bids worth chasing, run the pursuit, and stay until it is won or lost.", "h1").replace('<h1>', '<h1 class="page-title">')}</div>
            <figure class="ah-photo"><img src="/assets/ceo-now-duo.jpg" alt="Elijah Stolarski, Founder and CEO" width="400" height="400" /><img class="ah-then" src="/assets/ceo-navy-duo.jpg" alt="Elijah Stolarski in U.S. Navy uniform" width="480" height="640" /><figcaption><b>{e(CEO_NAME or "")}</b>Founder &amp; CEO · U.S. Navy veteran</figcaption></figure>
          </div>
        </div>
      </section>
      <section class="section bg-ivory">
        <div class="wrap split">
          <div><p class="eyebrow">VORIO / NORTH</p><p style="font-size:28px;font-weight:500;line-height:1.35;margin-top:16px">The name comes from βόρειος, the north. We find your direction, then we follow it with you.</p></div>
          <div><p class="eyebrow">HOW WE CHARGE</p><p style="font-size:28px;font-weight:500;line-height:1.35;margin-top:16px">Quoted in writing, before any work starts.</p><p class="muted" style="margin-top:12px">Every engagement is quoted for your business after a free call. Our partnerships are built on your growth, not on hours billed.</p></div>
        </div>
      </section>
{spotlight_html()}{CEO_HTML}{team_html()}
      <section class="section">
        <div class="wrap">
          {secthead("FROM BID TO SUBMISSION", "How a proposal moves")}
          <div class="grid g4">{''.join(f'<div class="card"><p class="n">{n}</p><h3>{t}</h3><p>{e(d)}</p></div>' for n, t, d in flow)}</div>
        </div>
      </section>
      <section class="section tight bg-ivory">
        <div class="wrap grid g3">
          <div class="card white"><p class="cat">WHAT WE WORK WITH</p><h3 style="font-size:18px">SAM.gov, USASpending, SBA small business search and CIDK</h3></div>
          <div class="card white"><p class="cat">OFFICE</p><h3 style="font-size:18px">9211 Forest Hill Avenue, Suite 200<br />Richmond, VA 23235</h3></div>
          <div class="card white"><p class="cat">DISCLOSURE</p><p>Vorio is an independent consulting business, not a government agency. Government contracts are not guaranteed.</p></div>
        </div>
      </section>
{cta("Talk to Vorio about\nyour next bid", "Bring your goals and your questions. We will start with what matters to you.")}"""
pages.append(write("/about", "About Vorio Advisory | Business Development Partner, Richmond VA",
                   "Vorio Advisory is a business development partner and outsourced proposal team for small firms going after government and commercial work.",
                   about, "/about", [ORG_LD]))

# ---------------------------------------------------------------- CONTACT
li = f'<div><p class="eyebrow">LINKEDIN</p><p style="font-size:18px;font-weight:500;margin-top:4px"><a class="link" style="font-size:18px" href="{LINKEDIN_URL}" target="_blank" rel="noopener noreferrer">{e(LINKEDIN_LABEL)}</a></p></div>' if LINKEDIN_URL else ""
contact = f"""      <section class="pagehero gridbg">
        <div class="wrap">
          <p class="crumb"><a href="/">Home</a> / Contact</p>
          <div class="split form-right">
            <div style="display:grid;gap:24px;align-content:start">
              <div><p class="eyebrow">TALK TO US</p><h1 class="page-title" style="margin:16px 0 20px">Contact<br />Vorio Advisory</h1>
              <p class="muted" style="font-size:18px">Book a call, send us a note, or ask for the free company analysis. A person reads every message.</p></div>
              <div class="book-elijah"><img src="/assets/ceo-now.jpg" alt="Elijah Stolarski" width="72" height="72" /><div><p class="eyebrow">BOOK A CALL WITH ELIJAH</p><p class="muted" style="margin:4px 0 10px">15 or 30 minutes with our Founder &amp; CEO.</p><a class="btn btn-primary" href="{BOOK_URL}">{BOOK}&nbsp;→</a></div></div>
              <div><p class="eyebrow">EMAIL</p><p style="margin-top:4px"><a class="link" style="font-size:18px" href="mailto:{EMAIL}">{EMAIL}</a></p></div>
              <div><p class="eyebrow">PHONE</p><p style="margin-top:4px"><a class="link" style="font-size:18px" href="tel:{PHONE_TEL}">{PHONE}</a></p></div>
              {li}
              <div><p class="eyebrow">OFFICE</p><p style="font-size:18px;font-weight:500;margin-top:4px">{e(ADDRESS)}</p></div>
            </div>
            {form("Tell us about your business", "New enquiry from vorioadvisory.com (contact)", [NAME, WORK, [("UEI or CAGE code (optional)", "uei_cage", "text", False, ""), ("Phone (optional)", "phone", "tel", False, "tel")]], "Send message", "Received. We will reply within one business day.", message=True)}
          </div>
        </div>
      </section>
"""
pages.append(write("/contact", "Contact Vorio Advisory | Book a Free Call",
                   "Book a free call with Vorio Advisory, request a free company analysis, email elijah@vorioadvisory.com or call (540) 242-2647.",
                   contact, "/contact"))

# ---------------------------------------------------------------- SERVICES INDEX (lifecycle map)
cols = ""
for key, num, name, line in STAGES:
    items = "".join(f'<a class="lm-item" data-paths="{PATHS_OF[x["slug"]]}" href="/services/{x["slug"]}"><span>{e(x["name"])}<small>{e(svc_price(x["slug"])[0])} {e(svc_price(x["slug"])[1])}</small></span><i>→</i></a>'
                    for x in SERVICES if STAGE_OF[x["slug"]] == key)
    items += "".join(f'<a class="lm-item x" data-paths="{pp}" href="{h}">{e(nm)}<i>→</i></a>' for nm, h, st, pp in EXTRAS if st == key)
    cols += f'<div class="lm-col"><div class="lm-head"><span class="lm-dot"></span><p class="n">{num}</p><h2>{e(name)}</h2><p>{e(line)}</p></div>{items}</div>'
services = f"""      <section class="pagehero gridbg">
        <div class="wrap">
          <p class="crumb"><a href="/">Home</a> / Services</p>
          {secthead("THE GOVCON ONE-STOP SHOP", "Federal contracting services for small businesses", "Registration, certifications, marketing, bids, proposals, GSA and teaming. One team that knows your business at every stage, instead of five vendors who each know a piece.", "h1").replace('<h1>', '<h1 class="page-title">')}
          <div class="actions"><a class="btn btn-primary" href="/start">I’m just starting out&nbsp;→</a><a class="btn btn-outline" href="/grow">I already bid and want to grow&nbsp;→</a></div>
        </div>
      </section>
      <section class="section">
        <div class="wrap">
          <div class="lm-bar"><p class="eyebrow">{len(SERVICES)} SERVICES · 5 STAGES · ONE TEAM</p>
            <div class="lm-filters" role="group" aria-label="Show services for"><button type="button" data-f="all" aria-pressed="true">Everything</button><button type="button" data-f="start" aria-pressed="false">Just starting out</button><button type="button" data-f="grow" aria-pressed="false">Ready to grow</button></div></div>
          <div class="lifemap reveal" data-filter="all"><div class="lm-line"><span></span></div>{cols}</div>
        </div>
      </section>
{cta("Not sure where to start?", "The free company analysis shows which stage you are at and what to do next. It costs nothing.")}"""
pages.append(write("/services/index", "Federal Contracting Services: SAM, Certifications, GSA, Proposals | Vorio Advisory",
                   "SAM registration, 8(a), WOSB, SDVOSB and HUBZone certifications, GSA Schedule, bid proposal development, proposal management and opportunity intelligence.",
                   services, "/services/"))

# ---------------------------------------------------------------- SERVICE PAGES
# Plain page titles: the h1 names the service and who it is for (design review, 2026-12-11).
SVC_H1 = {
    "sam-registration": "SAM.gov registration help for small businesses", "certifications": "Small business certification help",
    "vosb-sdvosb": "VOSB and SDVOSB certification for veteran-owned firms", "wosb-edwosb": "WOSB and EDWOSB certification for women-owned firms",
    "hubzone": "HUBZone certification for small businesses", "8a-business-development": "8(a) program applications and support",
    "minority-business-enterprise": "MBE certification for minority-owned firms", "veteran-business-enterprise": "VBE certification for veteran-owned firms",
    "womens-business-enterprise": "WBE certification for women-owned firms", "gsa-schedule": "GSA Schedule help for small contractors",
    "bid-proposal-development": "Federal proposal writing for small businesses", "proposal-management": "Proposal management for small contractors",
    "opportunity-intelligence": "Federal bid sourcing and qualification", "capability-statements": "Capability statements for federal contractors",
    "supplier-diversity": "Supplier diversity program support", "email-marketing": "Email outreach to federal buyers and primes",
    "website-development": "Websites for government contractors", "business-development": "Business development for government contractors",
    "naics-dsbs": "NAICS codes and SBA DSBS profile setup", "past-performance": "Past performance write-ups and references",
    "teaming-agreements": "Teaming agreements and subcontracting support", "contract-management": "Contract management after award",
    "cmmc-readiness": "CMMC readiness for defense contractors", "sbir-sttr": "SBIR and STTR proposals for small businesses",
}
# Short name used in section headings, so no two service pages share the same headings.
SVC_SHORT = {
    "sam-registration": "SAM registration", "certifications": "certification help", "vosb-sdvosb": "VOSB / SDVOSB certification",
    "wosb-edwosb": "WOSB / EDWOSB certification", "hubzone": "HUBZone certification", "8a-business-development": "8(a) support",
    "minority-business-enterprise": "MBE certification", "veteran-business-enterprise": "VBE certification", "womens-business-enterprise": "WBE certification",
    "gsa-schedule": "GSA Schedule support", "bid-proposal-development": "proposal writing", "proposal-management": "proposal management",
    "opportunity-intelligence": "opportunity intelligence", "capability-statements": "capability statement writing", "supplier-diversity": "supplier diversity support",
    "email-marketing": "email outreach", "website-development": "website development", "business-development": "business development",
    "naics-dsbs": "NAICS and DSBS setup", "past-performance": "past performance write-ups", "teaming-agreements": "teaming support",
    "contract-management": "contract management", "cmmc-readiness": "CMMC readiness", "sbir-sttr": "SBIR / STTR support",
}
def cap1(t):
    return t[:1].upper() + t[1:]
for s in SERVICES:
    summ = "".join(f"<li>{e(x)}</li>" for x in s["summary"])
    scope = "".join(f'<div class="card"><p class="n">0{i+1}</p><h3>{e(t)}</h3><p>{e(d)}</p></div>' for i, (t, d) in enumerate(s["scope"]))
    reqs = "".join(f"<li>{e(r)}</li>" for r in s["reqs"])
    steps = "".join(f'<div class="card white"><p class="n">0{i+1}</p><h3>{e(t)}</h3><p>{e(d)}</p></div>' for i, (t, d) in enumerate(s["steps"]))
    related = [x for x in SERVICES if x["group"] == s["group"] and x["slug"] != s["slug"]][:3]
    sh = SVC_SHORT[s["slug"]]
    rel = "".join(f'<a class="card" href="/services/{x["slug"]}"><p class="cat">{e(x["cat"])}</p><h3>{e(x["name"])}</h3><span class="link">See {e(x["name"].split(" (")[0])} →</span></a>' for x in related)
    st = STAGE_OF[s["slug"]]; si = [k for k, *_ in STAGES].index(st)
    steps_bar = "".join(f'<li class="{"done" if n < si else "cur" if n == si else ""}"><b>{num}</b>{e(nm)}</li>' for n, (k, num, nm, _) in enumerate(STAGES))
    if si + 1 < len(STAGES):
        nk, _, nn, _ = STAGES[si + 1]; nx = next(x for x in SERVICES if STAGE_OF[x["slug"]] == nk)
        nxt = f'<a class="link" href="/services/{nx["slug"]}">Next stage · {e(nn)}: {e(nx["name"])} →</a>'
    else:
        nxt = '<a class="link" href="/partners">Next · Team up through the partner network →</a>'
    yah = f'<div class="yah"><div class="wrap"><p class="eyebrow">WHERE THIS FITS</p><ol>{steps_bar}</ol>{nxt}</div></div>\n'
    body = f"""      <section class="pagehero gridbg">
        <div class="wrap">
          <p class="crumb"><a href="/">Home</a> / <a href="/services/">Services</a> / {e(s["name"])}</p>
          <div class="svc-hero">
            <div>
              <p class="eyebrow" style="margin-bottom:16px">{e(s["cat"])}</p>
              <h1>{br(SVC_H1[s["slug"]])}</h1>
              <p class="intro">{e(s["intro"])}</p>
              <div class="actions"><a class="btn btn-primary" href="{BOOK_URL}">{BOOK}&nbsp;→</a><a class="btn btn-outline" href="/free-analysis">Free company analysis</a></div>
            </div>
            <aside class="summary"><p class="eyebrow">{e(s["name"])}</p><div class="svc-price"><b>{e(svc_price(s["slug"])[0])}</b><span>{e(svc_price(s["slug"])[1])}</span></div><p class="svc-pnote">{e(svc_price(s["slug"])[2])}</p><ul class="ticks" style="margin:0">{summ}</ul><a class="btn btn-light btn-block" href="{BOOK_URL}">{BOOK}&nbsp;→</a><p class="svc-who">15 or 30 minutes with Elijah, the founder. Free.</p></aside>
          </div>
        </div>
      </section>
{yah}      <section class="section">
        <div class="wrap">
          {secthead("01 / HOW VORIO HELPS", "What’s included in " + sh)}
          <div class="grid g3">{scope}</div>
        </div>
      </section>
      <section class="section bg-pale">
        <div class="wrap split">
          <div>{secthead("02 / IS THIS RIGHT FOR YOU?", "Who " + sh + " is for", s["fit"])}</div>
          <div><p class="eyebrow">{e(s["req_head"].upper())}</p><ul class="reqs">{reqs}</ul><p class="caveat">{e(s["caveat"])}</p></div>
        </div>
      </section>
      <section class="section">
        <div class="wrap">
          {secthead("03 / THE WAY FORWARD", "How " + sh + " works, step by step")}
          <div class="grid g4">{steps}</div>
        </div>
      </section>
      <section class="section" style="padding-top:0">
        <div class="wrap faq-wrap">
          <div><p class="eyebrow">Your questions</p><h2>Questions about {e(sh)}</h2><p class="muted">Straight answers before you make a commitment.</p></div>
          {faq_html(s["faq"])}
        </div>
      </section>
{cta(s["next_h"], s["next_d"])}      <section class="section tight">
        <div class="wrap">
          <p class="eyebrow" style="margin-bottom:20px">RELATED SERVICES</p>
          <div class="grid g3">{rel}</div>
        </div>
      </section>
"""
    title = s["name"].replace("’", "'")
    pages.append(write(f"/services/{s['slug']}", f"{title} help for small businesses | Vorio Advisory",
                       s["intro"][:155].rsplit(" ", 1)[0] + "…", body, "/services/",
                       [faq_ld(s["faq"]), {"@context": "https://schema.org", "@type": "Service", "name": s["name"],
                                           "provider": {"@type": "Organization", "name": "Vorio Advisory", "url": SITE + "/"},
                                           "areaServed": "US", "description": s["intro"]}]))

# ---------------------------------------------------------------- JOURNEYS
for k, other in (("start", "grow"), ("grow", "start")):
    j, o = JOURNEYS[k], JOURNEYS[other]
    rm = ""
    for i, (t, why, items) in enumerate(j["steps"]):
        chips = ""
        for it in items:
            if isinstance(it, tuple):
                chips += f'<a class="chip x" href="{it[1]}">{e(it[0])} →</a>'
            else:
                chips += f'<a class="chip" href="/services/{it}">{e(SV[it]["name"])} →</a>'
        rm += f'<li class="rm-step" id="step-{i+1}"><div class="rm-num">0{i+1}</div><div class="rm-body"><p class="eyebrow">STEP 0{i+1}</p><h2>{e(t)}</h2><p>{e(why)}</p><div class="chips">{chips}</div></div></li>'
    body = f"""      <section class="pagehero gridbg">
        <div class="wrap">
          <p class="crumb"><a href="/">Home</a> / <a href="/services/">Services</a> / {e(j["label"])}</p>
          {secthead("PATH " + ("A" if k == "start" else "B") + " · " + j["label"].upper(), j["title"], j["lede"], "h1").replace('<h1>', '<h1 class="page-title">')}
          <div class="actions"><a class="btn btn-primary" href="/free-analysis">Get a free company analysis&nbsp;→</a><a class="btn btn-outline" href="{o["path"]}">Not you? {e(o["label"])} →</a></div>
        </div>
      </section>
      <section class="section">
        <div class="wrap">
          <ol class="jmap"><li class="rm-line" aria-hidden="true"><span></span></li>{rm}</ol>
        </div>
      </section>
{cta("Ready for step one?", "Book a call or start with the free company analysis. We will tell you exactly where you are on this path.")}"""
    pages.append(write(j["path"], ("Start Government Contracting: Step-by-Step Roadmap" if k == "start" else "Grow Your Federal Contracting Business: Roadmap") + " | Vorio Advisory",
                       j["lede"][:155], body, "/services/"))

# ---------------------------------------------------------------- FREE TOOLS: READINESS SCORE
QUIZ = [
    ("Is your SAM.gov registration active?", [("Yes, it is active", 10), ("Expired or still in progress", 4), ("No, not yet", 0)], "sam-registration", "Get your SAM.gov registration active"),
    ("Have you picked your NAICS codes and filled in your SBA (DSBS) profile?", [("Yes, both are done", 10), ("Partly", 5), ("No / not sure", 0)], "naics-dsbs", "Choose your NAICS codes and build your DSBS profile"),
    ("Do you hold a small business certification (8(a), WOSB, SDVOSB or HUBZone)?", [("Yes", 10), ("We are applying", 5), ("No / not sure which fits", 0)], "certifications", "Find the certifications you qualify for"),
    ("Do you have a capability statement?", [("Yes, and it is up to date", 10), ("Yes, but it is old", 5), ("No", 0)], "capability-statements", "Write a capability statement buyers read in a minute"),
    ("Is your past performance written up (federal, state, local or commercial work)?", [("Yes, ready to drop into a bid", 10), ("We have the work, nothing written", 5), ("We have no relevant work yet", 0)], "past-performance", "Turn your past work into scored past performance"),
    ("How do you find bids today?", [("A vetted list every week", 10), ("We check SAM.gov now and then", 5), ("We do not look yet", 0)], "opportunity-intelligence", "Get a weekly list of bids worth your time"),
    ("How many federal proposals did you submit in the last 12 months?", [("10 or more", 10), ("1 to 9", 5), ("None", 0)], "bid-proposal-development", "Start submitting proposals every month"),
    ("Who writes your proposals?", [("A dedicated proposal team", 10), ("The owner, on nights and weekends", 3), ("No one yet", 0)], "proposal-management", "Get a proposal team without hiring one"),
    ("Are you on a contract vehicle such as a GSA Schedule?", [("Yes", 10), ("We are considering it", 4), ("No", 0)], "gsa-schedule", "Get on the GSA Multiple Award Schedule"),
    ("Do you work with primes or teaming partners?", [("Yes, regularly", 10), ("One or two, now and then", 5), ("Not yet", 0)], "teaming-agreements", "Team with primes from the Vorio network"),
]
quiz_json = json.dumps({"q": [{"t": q, "o": [[a, v] for a, v in opts], "s": slug, "fix": fix, "name": SV[slug]["name"],
                               "price": (svc_price(slug)[0] + " " + svc_price(slug)[1]).strip()} for q, opts, slug, fix in QUIZ]}, ensure_ascii=False).replace("</", "<\\/")
quiz_form = form("Email me my roadmap", "Readiness Score from vorioadvisory.com", [NAME, WORK], "Send my roadmap",
                 "Received. Your roadmap is on its way within one business day.", select=False, form_id="quiz-form").replace(
    '<input type="hidden" name="_captcha" value="false" />',
    '<input type="hidden" name="_captcha" value="false" /><input type="hidden" name="readiness_score" value="" /><input type="hidden" name="answers" value="" />')
readiness = f"""      <section class="pagehero gridbg quiz-hero">
        <div class="wrap">
          <p class="crumb"><a href="/">Home</a> / <a href="/free-tools">Free tools</a> / Readiness Score</p>
          {secthead("FREE · 2 MINUTES · 10 QUESTIONS", "How ready are you\nto win federal work?", "Answer ten quick questions. Get a score out of 100, the path you are on and the three moves that will make the biggest difference.", "h1").replace('<h1>', '<h1 class="page-title">')}
        </div>
      </section>
      <section class="section quiz-sec">
        <div class="wrap">
          <div class="quiz" id="quiz">
            <div class="quiz-top"><span class="quiz-count mono">QUESTION <b>1</b> OF {len(QUIZ)}</span><div class="quiz-bar"><span></span></div></div>
            <div class="quiz-stage" aria-live="polite"></div>
            <div class="quiz-nav"><button type="button" class="btn btn-outline quiz-back" hidden>← Back</button></div>
          </div>
          <div class="quiz-result" id="quiz-result" hidden>
            <div class="qr-score">
              <svg viewBox="0 0 200 200" aria-hidden="true"><circle cx="100" cy="100" r="86" class="qr-track"/><circle cx="100" cy="100" r="86" class="qr-fill"/></svg>
              <div class="qr-num"><b>0</b><span>/ 100</span></div>
            </div>
            <div class="qr-body">
              <p class="eyebrow">YOUR GOVCON READINESS SCORE</p>
              <h2 class="qr-title"></h2>
              <p class="qr-text"></p>
              <p class="eyebrow" style="margin-top:26px">YOUR THREE NEXT MOVES</p>
              <ol class="qr-moves"></ol>
              <div class="actions"><a class="btn btn-primary qr-path" href="/start">See your full roadmap&nbsp;→</a><a class="btn btn-outline" href="{BOOK_URL}">{BOOK}</a><button type="button" class="btn btn-outline quiz-again">Retake</button></div>
            </div>
            <div class="qr-form">{quiz_form}</div>
          </div>
          <script type="application/json" id="quiz-data">{quiz_json}</script>
        </div>
      </section>
"""
pages.append(write("/readiness", "GovCon Readiness Score: Free 2-Minute Quiz | Vorio Advisory",
                   "Ten questions, two minutes. Get your federal contracting readiness score out of 100 and the three moves that matter most.", readiness, "/services/"))

# ---------------------------------------------------------------- FREE TOOLS: HUB (cert checker, comparison, checklist, reminder)
CERTS = [
    ("8(a) Business Development", "8a-business-development", "51% owned and controlled by socially and economically disadvantaged U.S. citizens", "Economic limits on personal net worth, income and assets; usually 2 years in business (can be waived)", "Sole-source awards and 8(a) set-asides; a 9-year program"),
    ("WOSB / EDWOSB", "wosb-edwosb", "51% owned and controlled by women who are U.S. citizens", "EDWOSB adds economic-disadvantage limits", "Set-asides in industries where women-owned firms are underrepresented"),
    ("VOSB / SDVOSB", "vosb-sdvosb", "51% owned and controlled by veterans; SDVOSB owners have a service-connected disability", "Certified by SBA VetCert; disability rating from VA", "SDVOSB set-asides and sole-source awards; VA priority for both"),
    ("HUBZone", "hubzone", "Principal office in a HUBZone and at least 35% of employees living in one", "51% owned and controlled by U.S. citizens; ongoing residency checks", "HUBZone set-asides and a 10% price evaluation preference"),
]
cert_rows = "".join(f'<tr><th scope="row"><a href="/services/{slug}">{e(n)}</a></th><td>{e(who)}</td><td>{e(more)}</td><td>{e(gets)}</td><td>Free</td></tr>' for n, slug, who, more, gets in CERTS)
CHECK_Q = [("woman", "Is the business at least 51% owned and run day to day by one or more women?"),
           ("vet", "Is it at least 51% owned and run by one or more veterans?"),
           ("sdv", "Do those veteran owners have a VA service-connected disability rating?"),
           ("dis", "Are the owners socially and economically disadvantaged (for example, a member of a presumed group, with personal net worth under about $850K)?"),
           ("hub", "Is your main office in a HUBZone, with at least 35% of staff living in one?")]
check_html = "".join(f'<div class="cc-q"><p>{e(q)}</p><div class="cc-opts" data-k="{k}"><button type="button" data-v="y">Yes</button><button type="button" data-v="n">No</button><button type="button" data-v="u">Not sure</button></div></div>' for k, q in CHECK_Q)
remind_form = form("SAM renewal reminder", "SAM renewal reminder request (vorioadvisory.com)",
                   [WORK, [("SAM expiration date", "sam_expiration", "date", True, "")]], "Remind me",
                   "Done. We will email you 60 and 30 days before your SAM.gov registration expires.", select=False, form_id="remind-form")
TOOLS = [("01", "GovCon Readiness Score", "Ten questions, two minutes. A score out of 100 and your three next moves.", "/readiness", "Take the quiz"),
         ("02", "Certification fit checker", "Five yes or no questions show which SBA certifications are worth a closer look.", "#checker", "Check your fit"),
         ("03", "Certification comparison", "8(a), WOSB, SDVOSB and HUBZone side by side: who qualifies and what each one unlocks.", "#compare", "Compare them"),
         ("04", "Bid / no-bid checklist", "The 15 questions we ask before writing a single word. Print it or save it as a PDF.", "/bid-checklist", "Open the checklist"),
         ("05", "SAM renewal reminder", "Your registration lapses after 365 days. We will email you before it does.", "#remind", "Set a reminder")]
tools_cards = "".join(f'<a class="card tool" href="{h}"><div class="card-top"><span class="num-badge">{n}</span><span class="cat">FREE</span></div><h2>{e(t)}</h2><p>{e(d)}</p><span class="link">{e(l)} →</span></a>' for n, t, d, h, l in TOOLS)
tools_page = f"""      <section class="pagehero gridbg">
        <div class="wrap">
          <p class="crumb"><a href="/">Home</a> / Free tools</p>
          {secthead("FREE GOVCON TOOLS", "Free GovCon tools,\nno sign-up", "Work out where you stand, which certifications fit and which bids are worth it, before you spend a dollar.", "h1").replace('<h1>', '<h1 class="page-title">')}
          <div class="actions"><a class="btn btn-primary" href="/readiness">Get your Readiness Score&nbsp;→</a></div>
        </div>
      </section>
      <section class="section">
        <div class="wrap"><div class="grid g3 tools-grid">{tools_cards}</div></div>
      </section>
      <section class="section bg-pale" id="checker">
        <div class="wrap split">
          <div>{secthead("CERTIFICATION FIT CHECKER", "Which certifications\nshould you look at?", "Answer five questions. This is a first look, not a ruling: SBA decides eligibility, and we check the details in your free company analysis.")}</div>
          <div class="cc">{check_html}<div class="cc-out" aria-live="polite"><p class="muted">Answer the questions to see your matches.</p></div></div>
        </div>
      </section>
      <section class="section" id="compare">
        <div class="wrap">
          {secthead("CERTIFICATION COMPARISON", "The four SBA programs,\nside by side.", "SBA charges nothing to apply for any of them. If you want Vorio to prepare and file the application, we quote it after a free call.")}
          <div class="table-wrap reveal"><table class="ctable"><thead><tr><th>Program</th><th>Who qualifies</th><th>Also required</th><th>What it unlocks</th><th>SBA fee</th></tr></thead><tbody>{cert_rows}</tbody></table></div>
          <p class="caveat" style="margin-top:18px">Summary only. Rules change: check SBA.gov or ask us before you apply.</p>
        </div>
      </section>
      <section class="section bg-ivory" id="remind">
        <div class="wrap split form-right">
          <div>{secthead("SAM RENEWAL REMINDER", "Never let your SAM\nregistration lapse.", "A lapsed registration means no awards and no payments. Tell us your expiration date and we will email you 60 and 30 days before it. SAM.gov renewal is free, and we handle it for free on any monthly pack.")}</div>
          {remind_form}
        </div>
      </section>
{cta("Want the full picture?", "The free company analysis covers registration, certifications, bids and pricing for your business specifically.")}"""
pages.append(write("/free-tools", "Free GovCon Tools: Readiness Score, Certification Checker | Vorio Advisory",
                   "Free federal contracting tools: readiness score quiz, SBA certification fit checker and comparison, bid/no-bid checklist and SAM renewal reminders.", tools_page, "/services/"))

BID_CHECK = [("Fit", ["The work matches our NAICS codes and what we actually deliver", "We meet the set-aside or certification the bid requires", "We meet the size standard for the NAICS code on the bid", "We can perform in the place of performance listed"]),
             ("Capacity", ["We have the people, equipment and bonding (if required) to start on the start date", "We can meet the timeline without hurting current clients", "We have time to write a compliant proposal before the deadline"]),
             ("Competition", ["We know or can find out who holds the work today", "We have relevant past performance, or a teaming partner who does", "We know the buyer, or this is a set-aside where that matters less"]),
             ("Money", ["We can price to win and still make a margin", "We have real supplier or subcontractor quotes, not guesses", "We can carry the costs until the first payment arrives"]),
             ("Decision", ["The evaluation criteria favor our strengths", "Leadership agrees this bid is worth the effort"])]
n = 0; chk = ""
for sec, items in BID_CHECK:
    lis = ""
    for it in items:
        n += 1
        lis += f'<li><label><input type="checkbox" /> <span><b>{n:02d}</b>{e(it)}</span></label></li>'
    chk += f'<div class="bc-sec"><h2>{e(sec)}</h2><ul>{lis}</ul></div>'
bidcheck = f"""      <section class="pagehero gridbg">
        <div class="wrap">
          <p class="crumb"><a href="/">Home</a> / <a href="/free-tools">Free tools</a> / Bid / no-bid checklist</p>
          {secthead("FREE CHECKLIST", "Bid or no bid?\n15 questions first.", "The questions Vorio asks before writing a word. Tick them on screen or print the page. Twelve or more ticks: bid. Fewer than nine: think hard.", "h1").replace('<h1>', '<h1 class="page-title">')}
          <div class="actions"><button type="button" class="btn btn-primary" data-print>Print or save as PDF&nbsp;→</button><a class="btn btn-outline" href="/services/opportunity-intelligence">Have us qualify bids for you</a></div>
        </div>
      </section>
      <section class="section">
        <div class="wrap bidcheck"><div class="bc-score"><b>0</b> / {n} ticked<span class="bc-verdict"></span></div>{chk}</div>
      </section>
{cta("Rather we made the call?", "Every Vorio pack includes a bid or no-bid call on each opportunity, made with you.")}"""
pages.append(write("/bid-checklist", "Bid / No-Bid Checklist for Federal Contracts (Free) | Vorio Advisory",
                   "A free 15-question bid/no-bid checklist for small federal contractors. Use it on screen or print it as a PDF.", bidcheck, "/services/"))

# ---------------------------------------------------------------- CIDK SHOWCASE
CIDK_MODS = [
    ("capture", "CAPTURE", "Notice screening", "New SAM.gov notices are pulled on a schedule and screened as they land: the five Ws, the set-aside, the evaluation method, and a bid or no-bid with a fit score and the reasons.",
     ["Amendments re-read when a document changes the analysis", "PIEE solicitations and brand-name restrictions flagged", "Your standing instructions tune the screening"]),
    ("proposals", "PROPOSALS", "Quotes and bids", "Every quote sits beside the others with its lead time and validity. Set the bid, see the margin, mark it submitted and record the outcome.",
     ["Submission value, decision date and turnaround on every bid", "A win converts into a contract with its subs attached", "Win rate by client without a spreadsheet"]),
    ("operations", "OPERATIONS", "Contracts after award", "Contracts, task orders, option years, funded against invoiced, a twelve-month cash-flow projection, deliverables, past performance and closeout.",
     ["A health read on every contract: on track, watch or at risk", "Operations report with projections and P&L, to Excel", "Government contacts and sub compliance on the record"]),
    ("intelligence", "INTELLIGENCE", "Incumbent research", "The incumbent from the notice, USAspending and FPDS, with the last award, when it ends and the offers it drew. A contract radar tracks awards coming due.",
     ["Incumbent, last award, contract end and offers received", "Get notified when a watched contract’s recompete posts", "Competitors matched by UEI with lifetime obligations"]),    ("security", "SECURITY", "Team access and activity", "Each person on your team gets none, view or edit rights on each part of the workspace, and can be limited to the clients assigned to them. Access is checked on every request.",
     ["Rights set area by area: opportunities, outreach, quotes, contracts", "Assigned-only access for staff who work a few clients", "An activity log of who did what, and when"]),
]
mods = ""
for i, (img, tag, h, d, pts) in enumerate(CIDK_MODS):
    li = "".join(f"<li>{e(x)}</li>" for x in pts)
    mods += f"""<div class="cm{' flip' if i % 2 else ''} reveal">
            <div class="cm-txt"><p class="eyebrow">0{i+1} · {tag}</p><h2>{e(h)}</h2><p>{e(d)}</p><ul class="ticks check">{li}</ul></div>
            {cvid(img, f"CIDK {h.lower()} recording, sample data")}
          </div>"""
cidk = f"""      <section class="pagehero gridbg cidk-hero">
        <div class="wrap">
          <p class="crumb"><a href="/">Home</a> / CIDK</p>
          {secthead("CIDK · CENTRALIZED INTEGRATED DATA KNOWLEDGE", "Pipeline software,\nfree for Vorio clients", "CIDK pulls the notices from SAM.gov, screens the ones that fit you, tracks the bid and runs the contract after the award. Every Vorio client is onboarded free.", "h1").replace('<h1>', '<h1 class="page-title">')}
          <div class="actions"><a class="btn btn-primary" href="/free-analysis">Get free CIDK onboarding&nbsp;→</a><a class="btn btn-outline-light" href="{BOOK_URL}">{BOOK}</a></div>
          {cvid("dashboard", "CIDK dashboard recording, sample data", "cidk-dash")}
        </div>
      </section>
      <section class="section cidk-mods">
        <div class="wrap">{mods}</div>
      </section>
      <section class="section bg-pale">
        <div class="wrap">
          {secthead("WHERE THE WORK IS", "Every opportunity on one map", "Every opportunity pinned to its place of performance, coloured by stage, with the team on it. Pins pulse when a deadline is close.")}
          {cvid("map", "CIDK map of the work recording, sample data", "cm-img", " wide reveal")}
        </div>
      </section>
{cta("Want CIDK running for your business?", "Onboarding is free for every Vorio client, and it starts with the free company analysis.")}"""
pages.append(write("/cidk", "CIDK: Federal Pipeline Software, Free for Vorio Clients | Vorio Advisory",
                   "CIDK screens SAM.gov notices, compares quotes and runs contracts after award. Free onboarding for every Vorio client.", cidk, "/services/"))

# ---------------------------------------------------------------- BOOK A CALL (Cal.com)
CAL_EVENTS = [("15min", "15 minutes", "Quick intro", "Tell us where you are and get a straight answer on the next step."),
              ("30min", "30 minutes", "Working session", "Walk through your NAICS codes, certifications and the bids you want, and leave with a plan.")]
cal_tabs = "".join(f'<button type="button" class="bk-opt{" on" if i == 0 else ""}" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-cal="https://cal.com/{CAL_BASE}/{slug}" data-src="https://cal.com/{CAL_BASE}/{slug}/embed?embed=&amp;embedType=inline&amp;layout=month_view&amp;theme=light"><b>{e(dur)}</b><span>{e(name)}</span><small>{e(d)}</small></button>' for i, (slug, dur, name, d) in enumerate(CAL_EVENTS))
book = f"""      <section class="section book-page">
        <div class="wrap book-grid">
          <div class="book-side">
            <p class="crumb"><a href="/">Home</a> / Book a call</p>
            <h1 class="page-title">Book a free call with Elijah</h1>
            <p class="lede">Talk to Elijah Stolarski, our founder. Bring your NAICS codes and the work you want to win. You leave with a plan, whether or not we work together.</p>
            <div class="bk-opts" role="tablist" aria-label="Call length">{cal_tabs}</div>
            <ul class="book-facts">
              <li><b>Free</b><span>No obligation, no sales deck</span></li>
              <li><b>Video call</b><span>Invite and reminder sent by email</span></li>
            </ul>
            <p class="book-alt">Prefer email? <a class="link" href="mailto:{EMAIL}">{EMAIL}</a> · <a class="link" href="tel:{PHONE_TEL}">{PHONE}</a></p>
          </div>
          <div class="book-cal">
            <div id="cal-inline" class="cal-inline" data-cal-base="{CAL_BASE}" data-cal-slug="15min" aria-label="Pick a time for your free call"><p class="cal-loading">Loading Elijah's calendar…</p></div>
            <p class="book-fallback">Calendar not loading? <a class="link" id="cal-open" href="https://cal.com/{CAL_BASE}/15min" target="_blank" rel="noopener noreferrer">Open it in a new tab</a>.</p>
          </div>
        </div>
      </section>
"""
pages.append(write("/book", "Book a Free Call | Vorio Advisory", "Pick a time for a free 15- or 30-minute video call with Elijah Stolarski, founder of Vorio Advisory. Bring your NAICS codes and leave with a plan.", book))

# ---------------------------------------------------------------- PRIVACY, 404
LEGAL_CTX = dict(entity=LEGAL_ENTITY, address=e(ADDRESS), email=EMAIL, state=LEGAL_STATE, updated=LEGAL_UPDATED)
LEGAL_NAV = [("/privacy", "Privacy Policy"), ("/terms", "Terms of Use"), ("/accessibility", "Accessibility")]

def legal_page(path, crumb, title, intro, sections):
    toc = "".join(f'<li><a href="#{re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-")}">{e(h)}</a></li>' for h, _ in sections)
    body = ""
    for h, parts in sections:
        hid = re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-")
        inner = "".join(f'<ul>{"".join(f"<li>{x}</li>" for x in p[1])}</ul>' if isinstance(p, tuple) else f"<p>{p}</p>" for p in parts)
        body += f'<section aria-labelledby="{hid}"><h2 id="{hid}">{e(h)}</h2>{inner}</section>'
    others = " · ".join(f'<a class="link" href="{h}">{t}</a>' for h, t in LEGAL_NAV if h != path)
    return f"""      <section class="section">
        <div class="wrap legal">
          <p class="crumb"><a href="/">Home</a> / {e(crumb)}</p>
          <h1 class="page-title">{e(title)}</h1>
          <p class="legal-meta">Last updated {e(LEGAL_UPDATED)} · {others}</p>
          <p class="legal-intro">{intro}</p>
          <nav class="legal-toc" aria-label="On this page"><p class="legal-toc-h">On this page</p><ol>{toc}</ol></nav>
          <div class="legal-body">{body}</div>
        </div>
      </section>
"""

pages.append(write("/privacy", "Privacy Policy | Vorio Advisory", "What Vorio Advisory collects through its website and outreach, how it is used, and your choices.",
                   legal_page("/privacy", "Privacy Policy", "Privacy Policy", "How we handle the information you send us, and the business contact details we use to reach companies we can help.", legal.privacy(LEGAL_CTX))))
pages.append(write("/terms", "Terms of Use | Vorio Advisory", "The terms for using vorioadvisory.com and its free tools, including our independence and no-guarantee disclaimers.",
                   legal_page("/terms", "Terms of Use", "Terms of Use", "The rules for using this site and its free tools. Please read the sections on government affiliation, advice and results.", legal.terms(LEGAL_CTX))))
pages.append(write("/accessibility", "Accessibility | Vorio Advisory", "Vorio Advisory's accessibility commitment, what we have done, and how to report a problem.",
                   legal_page("/accessibility", "Accessibility", "Accessibility statement", "We want this site to work for everyone.", legal.accessibility(LEGAL_CTX))))
notfound = """      <section class="section">
        <div class="wrap">
          <p class="eyebrow">404</p>
          <h1 class="page-title" style="margin:16px 0 20px">This page is off the map.</h1>
          <p class="muted" style="font-size:18px;margin-bottom:28px">The page you wanted has moved or never existed.</p>
          <div class="actions"><a class="btn btn-primary" href="/">Go home&nbsp;→</a><a class="btn btn-outline" href="/services/">All services</a></div>
        </div>
      </section>
"""
write("/404", "Page not found | Vorio Advisory", "Page not found.", notfound)

# ---------------------------------------------------------------- REDIRECTS for retired pages
for old, new in [("govcon", "/"), ("commercial", "/services/business-development")]:
    with open(os.path.join(ROOT, old + ".html"), "w") as f:
        f.write(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8" /><title>Moved | Vorio Advisory</title>'
                f'<link rel="canonical" href="{SITE}{new}" /><meta http-equiv="refresh" content="0; url={new}" />'
                f'<meta name="robots" content="noindex" /></head><body><p>This page has moved to <a href="{new}">{SITE}{new}</a>.</p></body></html>\n')

# ---------------------------------------------------------------- SITEMAP
urls = "".join(f"  <url><loc>{SITE}{('/' if p == '/index' else p).replace('/index', '/')}</loc></url>\n" for p in pages)
with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
print(f"Built {len(pages)} pages")
