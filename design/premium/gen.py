#!/usr/bin/env python3
"""Generate the premium-direction prototype pages (Home, Pricing)."""
import html, os
e = html.escape
OUT = os.path.dirname(os.path.abspath(__file__))
BOOK = "https://calendar.app.google/obF8P7ZgFBAwsZR89"
CO = ('<svg viewBox="0 0 100 100" aria-hidden="true"><path fill-rule="evenodd" d="M50 4A46 46 0 1 1 49.99 4Z M50 4L57 43L96 50L57 57L50 96L43 57L4 50L43 43Z" fill="currentColor"/>'
      '<circle cx="50" cy="50" r="5" fill="#1E6BFF"/><path d="M50 4L54 40L50 46L46 40Z" fill="#1E6BFF"/></svg>')

def head(title, cur):
    nav = [("index.html", "Home"), ("#", "Services"), ("pricing.html", "Pricing"), ("#", "Partners"), ("#", "About")]
    links = "".join(f'<a href="{h}"{" class=on" if t == cur else ""}>{t}</a>' for h, t in nav)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{e(title)}</title><link rel="icon" href="assets/v-mark.svg"/>
<link rel="preconnect" href="https://fonts.googleapis.com"/><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600&family=IBM+Plex+Mono:wght@400&family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&family=Unbounded:wght@700&display=swap" rel="stylesheet"/>
<link rel="stylesheet" href="assets/p.css"/></head><body>
<header class="hd"><div class="wrap">
<a class="brand" href="index.html" aria-label="Vorio Advisory home"><img src="assets/v-mark.svg" alt=""/><span><b>VORI{CO}</b><small>ADVISORY</small></span></a>
<nav class="nav">{links}<a class="tl" href="{BOOK}" target="_blank" rel="noopener">Book a consultation <i>→</i></a></nav>
</div></header><main>
"""

FOOT = f"""</main>
<section class="dark sec" id="contact"><div class="wrap">
<div class="close rv"><div><p class="label" style="margin-bottom:28px">Next step</p><h2>Start with a<br/>conversation.</h2></div>
<div class="side"><p>Twenty minutes with Elijah. Bring your NAICS codes and the work you want to win. You leave with a plan, whether or not we work together.</p>
<a class="btn" href="{BOOK}" target="_blank" rel="noopener">Book a consultation <i>→</i></a>
<a class="tl" href="mailto:anass@vorioadvisory.com" style="color:#C9D0DA">anass@vorioadvisory.com <i>→</i></a></div></div>
<footer class="ft" style="margin-top:clamp(96px,10vw,140px)"><div class="ft-grid">
<div><a class="brand" href="index.html" style="color:var(--paper)"><img src="assets/v-mark-light.svg" alt=""/><span><b>VORI{CO}</b><small>ADVISORY</small></span></a>
<p class="muted" style="margin-top:22px;font-size:14px;max-width:300px">GovCon advisory and proposal teams for small federal contractors. Veteran-led.</p></div>
<div><span class="label">Services</span><a href="#">Register</a><a href="#">Certify</a><a href="#">Get visible</a><a href="#">Win bids</a><a href="#">Scale</a></div>
<div><span class="label">Firm</span><a href="#">About</a><a href="#">Partners</a><a href="pricing.html">Pricing</a><a href="#">CIDK</a></div>
<div><span class="label">Start</span><a href="#">Free company analysis</a><a href="#">Readiness score</a><a href="#">Free tools</a></div>
<div><span class="label">Contact</span><a href="mailto:anass@vorioadvisory.com">Email</a><a href="{BOOK}">Book a call</a><a href="https://www.linkedin.com/in/elijahstolarski">LinkedIn</a></div>
</div><div class="ft-bottom"><span>© 2026 Vorio Advisory LLC</span><span>Vorio is an independent consulting business, not a government agency. Government contracts are not guaranteed.</span></div></footer>
</div></section>
<script src="assets/p.js"></script></body></html>"""

PROMISE = """<section class="promise"><div class="wrap rv"><img src="assets/star.svg" alt=""/>
<h2>The more you grow,<br/><span class="grad">we grow.</span></h2><p>VORIO, FROM βόρειος: THE NORTH</p></div></section>"""

def sec_head(n, label, title, lede=""):
    lp = f"<p>{e(lede)}</p>" if lede else ""
    return f'<div class="sec-head rv"><p class="label"><b>{n}</b>{e(label)}</p><div><h2>{title}</h2>{lp}</div></div>'

STAGES = [
    ("01", "Register", "Get set up correctly the first time, so buyers can find and pay you.",
     ["SAM registration", "NAICS codes and DSBS profile"]),
    ("02", "Certify", "Unlock set-aside contracts reserved for firms like yours.",
     ["8(a)", "WOSB / EDWOSB", "VOSB / SDVOSB", "HUBZone", "CMMC readiness"]),
    ("03", "Get visible", "Show up where contracting officers and primes look.",
     ["Capability statement", "Past performance", "Supplier diversity", "Website"]),
    ("04", "Win bids", "The right bids, priced with real quotes, written and submitted on time.",
     ["Monthly proposal packs", "Opportunity intelligence", "SBIR / STTR"]),
    ("05", "Scale", "Grow from single awards to vehicles, teams and long-term contracts.",
     ["GSA Schedule", "Teaming agreements", "Contract management", "Business development"]),
]

def stages_html():
    out = ""
    for n, name, line, svcs in STAGES:
        lis = "".join(f'<li><a href="#">{e(s)}</a></li>' for s in svcs)
        out += f'<div class="stage rv"><p class="n">{n}</p><h3>{e(name)}</h3><div><p>{e(line)}</p><ul>{lis}</ul></div></div>'
    return f'<div class="stages">{out}</div>'

PACKS = [
    ("Starter", "$2,500", "10 submissions a month", "For firms starting to bid every month.",
     ["Bid sourcing on your NAICS codes", "Bid / no-bid call on every opportunity", "Compliance matrix, writing, pricing", "Monthly pipeline report"], False, "Talk about Starter"),
    ("Team", "$8,000", "30 submissions a month", "The core retainer. First month runs as a $6,000 pilot.",
     ["Everything in Starter", "A named proposal lead", "Pricing from real supplier quotes", "Weekly pipeline review"], True, "Start the $6,000 pilot"),
    ("Premium", "$14,000", "60 submissions a month", "High volume plus multi-volume proposals and IDIQs.",
     ["Everything in Team", "A dedicated proposal manager", "Teaming and sub coordination", "Priority turnaround"], False, "Talk about Premium"),
]

def packs_html(full=True):
    out = ""
    for i, (name, price, count, desc, feats, feat, btn) in enumerate(PACKS):
        tag = '<span class="tag">Most chosen</span>' if feat else ""
        lis = "".join(f"<li>{e(f)}</li>" for f in feats) if full else ""
        ul = f"<ul>{lis}</ul>" if full else ""
        out += (f'<div class="pk rv d{i}{" feature" if feat else ""}"><p class="label"><span>{name}</span>{tag}</p>'
                f'<p class="price">{price}</p><p class="per">per month</p><p class="count">{e(count)}</p><p class="desc">{e(desc)}</p>{ul}'
                f'<a class="tl{" blue" if feat else ""}" href="{BOOK}" target="_blank" rel="noopener">{e(btn)} <i>→</i></a></div>')
    return f'<div class="packs">{out}</div>'

# ---------------------------------------------------------------- HOME
home = head("Vorio Advisory — Direction that wins work.", "Home") + f"""
<section class="hero"><div class="wrap">
<img class="hero-star" src="assets/star.svg" alt=""/>
<h1><span class="ln"><span>Direction that</span></span><span class="ln"><span class="grad">wins work.</span></span></h1>
<div class="hero-sub rv d2"><p class="label">GovCon advisory<br/>Veteran-led · Est. in the USA</p>
<p class="lede">Vorio is the outsourced GovCon team for small federal contractors. We register and certify you, find the bids worth your time, price them with real supplier quotes and get them in on time. You approve and sign.</p>
<div class="acts"><a class="btn" href="{BOOK}" target="_blank" rel="noopener">Book a consultation <i>→</i></a><a class="tl" href="#">Get a free company analysis <i>→</i></a></div></div>
<div class="facts rv d3"><div><b data-count="500" data-suf="+">500+</b><span>primes and partners in the Vorio network</span></div>
<div><b data-count="24">24</b><span>GovCon services, one accountable team</span></div>
<div><b>5</b><span>stages, from first registration to scale</span></div>
<div><b>$0</b><span>to start: a free company analysis</span></div></div>
</div></section>

<section class="sec tight"><div class="wrap"><div class="agencies rv"><span class="label">Our clients win work with</span>
<span>Veterans Affairs</span><span>Air Force</span><span>Army</span><span>Homeland Security</span><span>Interior</span><span>USDA</span><span>GSA</span></div></div></section>

<section class="sec" style="padding-top:clamp(40px,5vw,72px)"><div class="wrap">
{sec_head("01", "Client story", "From founding to federal<br/>awards in a year.")}
<div class="case"><div class="rv"><img class="case-logo" src="assets/mccray-logo.png" alt="McCray Group Ventures"/><p class="label" style="margin-top:18px">SDVOSB · Charlotte, NC</p></div>
<div><p class="big rv">McCray Group Ventures came to Vorio with a strong team and no federal pipeline. We ran everything for them, from building that first pipeline to their first win. Today they deliver for seven agencies.</p>
<div class="case-nums rv d1"><div><b data-count="2023">2023</b><span>Founded</span></div><div><b>Sep ’24</b><span>First federal award</span></div><div><b data-count="7">7</b><span>Agencies awarding work</span></div><div><b data-count="197" data-pre="$" data-suf="K">$197K</b><span>Largest award, U.S. Air Force</span></div></div>
<p class="case-src">Award data from public federal records (USAspending).</p></div></div>
</div></section>

<section class="sec" style="background:var(--white)"><div class="wrap">
{sec_head("02", "What we do", "GovCon, from A to Z.<br/>One team for all of it.", "Five stages every federal contractor moves through. Start at any of them. We take you to the next.")}
{stages_html()}
</div></section>

<section class="sec dark"><div class="wrap">
{sec_head("03", "Where are you today", "Two paths.<br/>Same destination.")}
<div class="paths">
<div class="path rv"><p class="label">Path A</p><h3>Just starting out</h3><p class="q">“I’m new to government contracting.”</p>
<ol><li>Get registered</li><li>Pick your certifications</li><li>Look the part</li><li>Find your first bids</li><li>Submit, win, deliver</li></ol><a class="tl" href="#">See the starting roadmap <i>→</i></a></div>
<div class="path rv d1"><p class="label">Path B</p><h3>Ready to grow</h3><p class="q">“I already bid and want to win more.”</p>
<ol><li>See more of the market</li><li>Win more of what you bid</li><li>Get on contract vehicles</li><li>Team up</li><li>Grow the pipeline</li></ol><a class="tl" href="#">See the growth roadmap <i>→</i></a></div>
</div></div></section>

<section class="sec"><div class="wrap">
{sec_head("04", "Proposal packs", "The price is on the page.", "One team finds the bids, writes the proposals, prices them with real supplier quotes and gets them submitted. No success fees. No percentages.")}
{packs_html(full=False)}
<p class="rv" style="margin-top:40px"><a class="tl" href="pricing.html">Compare the packs and every service price <i>→</i></a></p>
</div></section>

<section class="sec" style="background:var(--paper-2)"><div class="wrap">
{sec_head("05", "Leadership", "A word from the founder.")}
<div class="lead"><figure class="rv"><img src="assets/ceo-navy-duo.jpg" alt="Elijah Stolarski in U.S. Navy uniform"/><div class="inset"><img src="assets/ceo-now-duo.jpg" alt="Elijah Stolarski today"/></div>
<figcaption class="label">Then: Aviation Boatswain’s Mate, U.S. Navy · Now: Founder &amp; CEO</figcaption></figure>
<div class="rv d1"><blockquote>I helped contractors on the flight deck. I still help them now.</blockquote>
<div class="letter"><p>On the Navy’s fighter-jet carriers, the small businesses that kept the ship running came aboard to fix, supply and maintain. Part of my job was helping them do theirs.</p>
<p>The firms doing the best work were rarely the ones winning the most contracts. They were too busy doing the job to chase the next bid. That is why I started Vorio.</p></div>
<p class="sig">Elijah Stolarski</p><p class="label">Founder &amp; CEO</p><p style="margin-top:30px"><a class="tl" href="#">Read the full letter <i>→</i></a></p></div></div>
</div></section>

{PROMISE}
""" + FOOT

# ---------------------------------------------------------------- PRICING
CMP = [("The basics", None), ("Monthly price", ("$2,500", "$8,000", "$14,000")), ("Submissions a month", ("10", "30", "60")),
       ("First month", ("Full rate", "$6,000 pilot", "Full rate")), ("Term", ("Month to month",) * 3),
       ("Finding the right bids", None), ("Bid sourcing on your NAICS codes", (1, 1, 1)), ("Bid / no-bid call with you", (1, 1, 1)),
       ("Opportunity intelligence", (1, 1, 1)), ("Capture planning for top pursuits", (0, 0, 1)),
       ("Writing and pricing", None), ("Compliance matrix for every bid", (1, 1, 1)), ("Writing and submission prep", (1, 1, 1)),
       ("Pricing with real supplier quotes", ("Standard pricing", 1, 1)), ("Proposal types", ("RFQs, simple RFPs", "RFQs, RFPs, sources sought", "All, incl. multi-volume and IDIQ")),
       ("Teaming and sub coordination", (0, 0, 1)),
       ("Your team", None), ("Who runs your bids", ("Vorio proposal team", "Named proposal lead", "Dedicated proposal manager")),
       ("Pipeline review", ("Monthly", "Weekly", "Weekly")), ("Debrief requests", (0, 1, 1)), ("Turnaround", ("Standard", "Standard", "Priority"))]

def cmp_html():
    rows = ""
    for lab, v in CMP:
        if v is None:
            rows += f'<tr class="g"><th colspan="4">{e(lab)}</th></tr>'; continue
        cells = "".join(f'<td>{"<span class=y>✓</span>" if x == 1 else ("<span class=n>—</span>" if x == 0 else e(x))}</td>' for x in v)
        rows += f"<tr><th>{e(lab)}</th>{cells}</tr>"
    return f'<div class="cmp-wrap rv"><table class="cmp"><thead><tr><th></th><th>Starter</th><th>Team</th><th>Premium</th></tr></thead><tbody>{rows}</tbody></table></div>'

MONTH = [("Day 1", "Kickoff", "Your capabilities, past work, NAICS codes and target agencies. CIDK workspace set up."),
         ("Every week", "Sourcing", "The bids that fit, each with a bid or no-bid recommendation."),
         ("Each bid", "Build", "Compliance matrix, writing with your experts, pricing and a final check."),
         ("Each bid", "Your sign-off", "You approve the price, sign and submit. Nothing goes out without you."),
         ("Month end", "Report", "Pipeline, submissions, decisions and next month’s targets.")]
BUNDLES = [("Launch", "For firms just starting out.", "SAM and DSBS, WOSB or SDVOSB certification, capability statement, CIDK onboarding.", "$1,495", "Save $190"),
           ("8(a) Launch", "For firms going after 8(a).", "SAM and DSBS, 8(a) application with narrative, capability statement, CIDK onboarding.", "$3,995", "Save $495"),
           ("Growth", "For firms ready to scale.", "GSA Schedule, then 3 months of Starter (30 proposals) with GSA upkeep and opportunity intelligence.", "$19,500", "Save $1,750")]
FAQ = [("What counts as a submission?", "One complete response to one solicitation, prepared to the bid’s instructions and handed to you for approval and signature."),
       ("Can I change packs or cancel?", "Yes. Every pack is month to month. Move up, move down or cancel with notice before your next month starts."),
       ("What if there aren’t enough good bids in a month?", "We never submit a weak bid to fill a count. Unused submissions carry over to the next month."),
       ("Do you ever take a percentage of my contract?", "No. Every price is a fixed fee or a monthly rate. No success fees, no percentages.")]

pricing = head("Pricing — Vorio Advisory", "Pricing") + f"""
<section class="phero"><div class="wrap"><img class="hero-star" src="assets/star.svg" alt="" style="opacity:1"/>
<h1 class="rv in">Every price.<br/><span class="grad">On the page.</span></h1>
<div class="sub rv d2"><p class="label">Pricing</p><p>Monthly proposal packs and bundles, priced in the open. No success fees and no percentages. You approve and sign every submission.</p></div></div></section>
<section class="sec" style="padding-top:0"><div class="wrap">{sec_head("01", "Proposal packs", "Three packs.<br/>One standard of work.")}{packs_html()}</div></section>
<section class="sec" style="background:var(--white)"><div class="wrap">{sec_head("02", "Compare", "Everything in each pack,<br/>side by side.")}{cmp_html()}</div></section>
<section class="sec"><div class="wrap">{sec_head("03", "How a month works", "What happens<br/>once you start.")}
<div class="month">{"".join(f'<div><p class="label">{e(w)}</p><h4>{e(t)}</h4><p>{e(d)}</p></div>' for w, t, d in MONTH)}</div></div></section>
<section class="sec" style="background:var(--paper-2)"><div class="wrap">{sec_head("04", "Bundles", "Need several services?<br/>One price.")}
<div class="blist">{"".join(f'<div class="brow rv"><h3>{e(n)}</h3><div><p style="color:var(--ink);font-weight:600;margin-bottom:6px">{e(f)}</p><p>{e(d)}</p></div><div><b>{p}</b><small>{s.upper()}</small></div><a class="tl" href="{BOOK}" target="_blank" rel="noopener">Start <i>→</i></a></div>' for n, f, d, p, s in BUNDLES)}</div></div></section>
<section class="sec"><div class="wrap">{sec_head("05", "Questions", "Straight answers.")}
<div class="faq rv">{"".join(f'<details><summary>{e(q)}<i>+</i></summary><p>{e(a)}</p></details>' for q, a in FAQ)}</div></div></section>
{PROMISE}
""" + FOOT

open(os.path.join(OUT, "index.html"), "w").write(home)
open(os.path.join(OUT, "pricing.html"), "w").write(pricing)
print("ok")
