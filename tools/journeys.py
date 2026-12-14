"""Journey paths and the GovCon lifecycle map. Used by build.py for the
path chooser, the /start and /grow pages, the services hub, the mega menu
and the "you are here" bar on service pages."""

# Lifecycle stages: (key, number, name, one line). Every service sits in one stage.
STAGES = [
    ("register", "01", "Register", "Get set up to sell to the government."),
    ("certify", "02", "Certify", "Earn the credentials that open set-aside doors."),
    ("visible", "03", "Get visible", "Make buyers and primes notice and trust you."),
    ("win", "04", "Win bids", "Find the right bids and submit strong proposals."),
    ("scale", "05", "Scale", "Contract vehicles, teaming and a bigger pipeline."),
]

STAGE_OF = {
    "sam-registration": "register",
    "certifications": "certify", "vosb-sdvosb": "certify", "wosb-edwosb": "certify", "hubzone": "certify",
    "8a-business-development": "certify", "minority-business-enterprise": "certify",
    "veteran-business-enterprise": "certify", "womens-business-enterprise": "certify",
    "capability-statements": "visible", "website-development": "visible", "email-marketing": "visible",
    "supplier-diversity": "visible",
    "opportunity-intelligence": "win", "bid-proposal-development": "win", "proposal-management": "win",
    "gsa-schedule": "scale", "business-development": "scale",
    "naics-dsbs": "register", "past-performance": "visible", "teaming-agreements": "scale",
    "contract-management": "scale", "cmmc-readiness": "certify", "sbir-sttr": "win",
}

# Which path(s) each service matters most for: "start", "grow" or both.
PATHS_OF = {
    "sam-registration": "start", "certifications": "start", "vosb-sdvosb": "start", "wosb-edwosb": "start",
    "hubzone": "start", "8a-business-development": "start grow", "minority-business-enterprise": "start grow",
    "veteran-business-enterprise": "start grow", "womens-business-enterprise": "start grow",
    "capability-statements": "start", "website-development": "start", "email-marketing": "grow",
    "supplier-diversity": "grow", "opportunity-intelligence": "start grow", "bid-proposal-development": "start grow",
    "proposal-management": "grow", "gsa-schedule": "grow", "business-development": "grow",
    "naics-dsbs": "start", "past-performance": "start grow", "teaming-agreements": "grow",
    "contract-management": "start grow", "cmmc-readiness": "grow", "sbir-sttr": "start grow",
}

# Extra one-shop items that are not service pages: (name, href, stage, paths)
EXTRAS = [
    ("Free company analysis", "/free-analysis", "register", "start grow"),
    ("Free CIDK onboarding", "/free-analysis", "win", "start grow"),
    ("Monthly proposal packs", "/pricing", "win", "start grow"),
    ("Vorio partner network (500+)", "/partners", "scale", "grow"),
]

# Journeys: key -> dict(title, who, promise, steps=[(title, why, [slugs or (name, href)])])
JOURNEYS = {
    "start": dict(
        path="/start", label="Just starting out", short="I’m new to government contracting",
        title="From zero to your\nfirst federal bid.",
        lede="Five steps that take a business with no federal history to its first real proposal. We do the paperwork, you keep running the business.",
        steps=[
            ("Get registered", "Nothing happens without an active SAM.gov registration, a UEI and the right NAICS codes. Get them right once.",
             ["sam-registration", "naics-dsbs", ("Free company analysis", "/free-analysis")]),
            ("Pick your certifications", "Set-aside certifications put you in smaller, protected competitions. We check which ones you qualify for before you apply.",
             ["certifications", "vosb-sdvosb", "wosb-edwosb", "hubzone", "8a-business-development"]),
            ("Look the part", "Contracting officers and primes check you out before they call. Give them a capability statement and a site that answer their questions.",
             ["capability-statements", "past-performance", "website-development"]),
            ("Find your first bids", "Not every bid is worth chasing. We match bids to your codes, set-asides and capacity, and onboard you onto CIDK for free.",
             ["opportunity-intelligence", "sbir-sttr", ("Free CIDK onboarding", "/free-analysis")]),
            ("Submit, win, deliver", "Compliance matrix, writing, pricing with real supplier quotes and on-time submission. You approve and sign. When you win, we run the contract paperwork.",
             ["bid-proposal-development", "contract-management", ("Starter pack: 10 submissions", "/pricing")]),
        ]),
    "grow": dict(
        path="/grow", label="Ready to grow", short="I already bid and want to win more",
        title="Grow your federal\ncontracting business.",
        lede="You already know the work. These five moves widen your pipeline, raise your win rate and put you on the vehicles and teams where the larger contracts are.",
        steps=[
            ("See more of the market", "Most firms only see the bids that land in their inbox. We qualify the whole market for your codes and give you a bid or no-bid call on each.",
             ["opportunity-intelligence", ("Free CIDK onboarding", "/free-analysis")]),
            ("Win more of what you bid", "A proposal team on call: capture, writing, pricing and reviews, without hiring. Up to 30 proposals a month.",
             ["proposal-management", "bid-proposal-development", ("Team pack: 30 submissions a month", "/pricing")]),
            ("Get on contract vehicles", "A GSA Schedule or 8(a) status opens buying routes that skip the open competition. CMMC keeps defense work open to you.",
             ["gsa-schedule", "8a-business-development", "cmmc-readiness"]),
            ("Team up", "Primes need capable subs in every state. Our 500+ network connects you to work you would not see alone.",
             [("Vorio partner network", "/partners"), "teaming-agreements", "supplier-diversity", "minority-business-enterprise", "womens-business-enterprise", "veteran-business-enterprise"]),
            ("Grow the pipeline", "Steady outreach to buyers and primes, and a business development plan that picks the right pursuits.",
             ["business-development", "contract-management", "past-performance", "email-marketing"]),
        ]),
}
