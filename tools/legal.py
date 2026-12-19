"""Text of the legal pages: Privacy Policy, Terms of Use, Accessibility statement.

Written to match what the site actually does (audited 2026-12-10):
- No analytics, no advertising pixels, no cookies set by Vorio.
- Forms post to FormSubmit (formsubmit.co), which emails them to Vorio.
- Fonts are self-hosted (no Google Fonts request); the booking button opens a Google Calendar page.
- Hosted on GitHub Pages, which logs visitor IP addresses for security.
- Quiz, fit checker and bid checklist run in the browser; nothing is sent unless a form is submitted.
If any of that changes (for example, analytics are added), update the Privacy Policy before going live.

This is a careful draft, not legal advice. Have a lawyer review it.
Each page is a list of (heading, [paragraphs or ("ul", [items])]). Paragraphs are HTML.
"""


def privacy(c):
    mail = f'<a class="link" href="mailto:{c["email"]}">{c["email"]}</a>'
    return [
        ("Who we are", [
            f'{c["entity"]} (“Vorio”, “we”, “us”) runs vorioadvisory.com. This policy explains what information we collect through the site and in our business development work, how we use it, and the choices you have.',
            f'Questions or requests: {mail}, or {c["entity"]}, {c["address"]}.',
        ]),
        ("The short version", [("ul", [
            "We collect what you type into our forms, and business contact details we use to reach companies we think we can help.",
            "We do not sell personal information, and we do not share it for targeted advertising.",
            "This site does not use analytics, advertising pixels or tracking cookies.",
            "You can ask us to see, correct or delete your information, or to stop emailing you, at any time.",
        ])]),
        ("Information you give us", [
            "When you send a form on this site (contact, consultation, free company analysis, partnership, Readiness Score, SAM renewal reminder), we receive what you enter. Depending on the form that is:",
            ("ul", [
                "Your name, work email, company name and, if you choose, phone number.",
                "Business details such as your UEI or CAGE code, NAICS codes, certifications held, state, and your SAM.gov expiration date.",
                "Your message, the topic you picked, and for the Readiness Score, your answers and score.",
            ]),
            "Please only send business information. Do not send classified information, Controlled Unclassified Information (CUI), export-controlled data, or sensitive personal data such as Social Security numbers through the site or by email. If an engagement needs that kind of data, we will agree a secure way to exchange it.",
            "If you book a call, the booking page collects your name, email and the time you choose. If you become a client, we collect the information needed to do the work under our written agreement with you.",
        ]),
        ("Information from other sources", [
            "To find small businesses we may be able to help, we use public records (such as SAM.gov, the SBA Dynamic Small Business Search and USASpending.gov), company websites, professional networks and business contact databases. From these we may collect business contact details such as name, job title, work email, company and the company’s public contracting history. We use them only to contact you about our services, and you can opt out at any time.",
        ]),
        ("Information collected automatically", [
            "We do not run analytics, advertising pixels or session recording on this site, and the site does not set its own cookies. The free tools (Readiness Score, certification fit checker, bid checklist) run in your browser, and nothing you click in them is sent to us unless you submit a form.",
            "Some technical data is still processed by the services that deliver the site:",
            ("ul", [
                "Hosting. The site is hosted on GitHub Pages. GitHub logs visitors’ IP addresses for security purposes.",
                "Spam protection. When you send a form, your browser keeps a note of the time in its local storage so we can limit repeat sends. The note never leaves your browser and holds nothing about you.",
                "Booking. The “Book a free call” button opens a Google Calendar booking page, which is run by Google under its own privacy policy.",
            ]),
        ]),
        ("How we use information", [("ul", [
            "To answer your request, prepare your free company analysis, send your roadmap or SAM renewal reminders, and schedule calls.",
            "To deliver and manage services you buy from us.",
            "To send you relevant business emails about our services. Every marketing email identifies Vorio, includes our postal address and has a simple way to opt out.",
            "To keep the site and our systems secure, prevent spam and abuse, and keep business records.",
            "To meet legal obligations and enforce our agreements.",
        ])]),
        ("Who we share it with", [
            "We share personal information only with service providers that help us run the business, and only as needed for that purpose:",
            ("ul", [
                "FormSubmit (formsubmit.co), which receives form submissions and forwards them to us by email.",
                "Google, for business email, calendar and booking.",
                "Business tools we use for prospecting and client work, such as our CRM and email tools, and CIDK, the pipeline software we use with clients.",
            ]),
            "We may also disclose information if the law requires it, to protect our rights or someone’s safety, or as part of a merger, sale or reorganization of our business. We do not sell personal information, and we do not share it for cross-context behavioral advertising.",
        ]),
        ("How long we keep it", [
            "We keep enquiry and prospect details for as long as they are useful for the conversation, usually no more than two years after our last contact, unless you ask us to delete them sooner. Client records are kept for the length of the engagement and afterwards as long as needed for legal, tax and contract record-keeping. Opt-out requests are kept so we can honor them.",
        ]),
        ("Your choices and rights", [
            f"You can ask us to tell you what personal information we hold about you, to correct it, to delete it, or to stop contacting you. Email {mail} with your request. We may need to confirm your identity first, and we aim to respond within 45 days.",
            "Depending on where you live (for example Virginia, California, Colorado, Connecticut, Texas and other states with consumer privacy laws), you may have these rights by law, including the right to appeal if we decline a request. We honor these requests for everyone, wherever they live, and we will not treat you differently for making one.",
            "To stop marketing emails, use the opt-out link or reply “unsubscribe” to any email. We honor opt-outs within 10 business days. Because we do not sell or share personal information for advertising, there is nothing further to opt out of; we treat browser signals such as Global Privacy Control consistently with that.",
        ]),
        ("Cookies", [
            "Vorio does not set cookies on this site. Third-party services you choose to use from the site, such as the Google booking page, may set their own cookies under their own policies. You can block or delete cookies in your browser settings.",
        ]),
        ("Security", [
            "We use reasonable safeguards for the information we hold, including encrypted connections (HTTPS) and access-controlled business accounts. No method of transmission or storage is completely secure, so we cannot guarantee absolute security.",
        ]),
        ("Children", [
            "This site is for businesses and is not directed at children. We do not knowingly collect personal information from anyone under 16. If you believe a child has sent us information, contact us and we will delete it.",
        ]),
        ("Other websites", [
            "The site links to other websites, including SAM.gov, SBA.gov and client websites. Their privacy practices are their own, and we are not responsible for them.",
        ]),
        ("Changes to this policy", [
            "We will update this page when our practices change and change the date at the top. If a change is significant, we will say so on the site.",
        ]),
        ("Contact", [
            f'{c["entity"]}, {c["address"]}. Email: {mail}.',
        ]),
    ]


def terms(c):
    mail = f'<a class="link" href="mailto:{c["email"]}">{c["email"]}</a>'
    return [
        ("Agreement", [
            f'These Terms of Use apply to vorioadvisory.com and the free tools on it. The site is run by {c["entity"]} (“Vorio”, “we”, “us”). By using the site you agree to these terms. If you do not agree, please do not use the site. Paid services are governed by a separate written agreement or statement of work; if it conflicts with these terms, the agreement wins.',
        ]),
        ("Vorio is not a government agency", [
            "Vorio is an independent, privately owned consulting business. We are not part of, affiliated with, or endorsed by the U.S. Small Business Administration (SBA), the General Services Administration (GSA), SAM.gov, the Department of Defense or any other federal, state or local government body. Agency names, program names and logos are used only to describe the programs we help clients with.",
            "Registering an entity on SAM.gov is free, and the SBA charges no fee to apply for its certification programs. Our fees are for optional consulting, preparation and proposal work, which you can choose to do yourself.",
        ]),
        ("No legal, tax or financial advice", [
            "Vorio is not a law firm or an accounting firm. Information on this site, including guides, checklists, the Readiness Score, the certification fit checker and the certification comparison, is general business information. It is not legal, tax, accounting or financial advice, and it may not fit your situation. Eligibility for any program is decided by the government agency that runs it. For legal or tax questions, talk to a qualified attorney or accountant.",
        ]),
        ("No guarantee of results", [
            "Nobody can promise a contract award, certification approval, registration outcome or revenue figure, and we do not. Government agencies make those decisions. Results described on this site, including client results, are specific to that client and are not a promise or prediction of what you will achieve. Screens marked “illustrative data” show sample data, not real customers or contracts.",
        ]),
        ("Quotes and engagements", [
            "Packages and timelines on the site are given in good faith for planning. Every engagement is quoted after a call, and terms become binding only when set out in a written agreement or invoice that we both accept. Government fees, certifying-body fees and other third-party costs are separate unless the agreement says otherwise.",
        ]),
        ("Using the site", [
            "You may use the site for lawful purposes only. You agree not to:",
            ("ul", [
                "Send false information, or information about another person without their permission.",
                "Send classified information, Controlled Unclassified Information (CUI), export-controlled data or sensitive personal data through the site’s forms.",
                "Try to break, overload, scrape at scale or gain unauthorized access to the site or the services behind it.",
                "Send spam, malware or unlawful content through the forms.",
            ]),
        ]),
        ("Our content", [
            "The site’s text, design, graphics, logos and tools belong to Vorio or its licensors and are protected by intellectual property laws. You may view and print pages, and print or save the free checklists for your own business use. You may not copy, republish or sell the site’s content without our written permission. “Vorio” and the Vorio logo are our marks. Other names and marks belong to their owners.",
        ]),
        ("Links and third-party services", [
            "The site links to and uses services run by others, including SAM.gov, SBA.gov, Google (booking), FormSubmit (form delivery), LinkedIn and client websites. We do not control them and are not responsible for their content, availability or privacy practices.",
        ]),
        ("Disclaimer", [
            "The site and its content are provided “as is” and “as available”. To the fullest extent the law allows, we disclaim all warranties, express or implied, including warranties of accuracy, completeness, merchantability, fitness for a particular purpose and non-infringement. Rules, deadlines and program requirements change often; always check the official source before acting.",
        ]),
        ("Limitation of liability", [
            "To the fullest extent the law allows, Vorio and its owners, staff and partners are not liable for any indirect, incidental, special, consequential or punitive damages, or for lost profits, lost contracts or lost data, arising from your use of the site or reliance on its content. Our total liability for any claim relating to the site is limited to one hundred U.S. dollars (US$100). Some states do not allow certain limits, so some of these may not apply to you.",
        ]),
        ("Governing law", [
            f'These terms are governed by the laws of the {"Commonwealth" if c["state"] in ("Virginia", "Kentucky", "Massachusetts", "Pennsylvania") else "State"} of {c["state"]}, without regard to conflict-of-law rules. Any dispute about the site will be handled in the state or federal courts located in {c["state"]}, and you agree to their jurisdiction.',
        ]),
        ("Changes", [
            "We may update these terms. The date at the top shows when they last changed. Using the site after a change means you accept the updated terms.",
        ]),
        ("Contact", [
            f'{c["entity"]}, {c["address"]}. Email: {mail}.',
        ]),
    ]


def accessibility(c):
    mail = f'<a class="link" href="mailto:{c["email"]}">{c["email"]}</a>'
    return [
        ("Our commitment", [
            "We want everyone to be able to use vorioadvisory.com, including people who use screen readers, keyboard navigation, magnification or other assistive technology. We aim to meet the Web Content Accessibility Guidelines (WCAG) 2.1, level AA.",
        ]),
        ("What we have done", [("ul", [
            "Every page has a “Skip to content” link, a logical heading structure and a labelled main navigation.",
            "Every form field has a visible label, and form results are announced to screen readers.",
            "The site can be used with a keyboard alone, with a visible focus outline on links, buttons and fields.",
            "Text and controls are checked for color contrast against WCAG AA.",
            "Animations stop when your device is set to reduce motion.",
            "Images that carry meaning have text alternatives; decorative images are hidden from screen readers.",
            "We test pages with automated accessibility checks (axe-core) when the site changes.",
        ])]),
        ("Known limitations", [
            "Some product screenshots on the CIDK page are images of software screens. Their text alternatives describe what each screen shows, not every number on it. If you need the details in another format, ask us and we will provide them.",
        ]),
        ("Tell us about a problem", [
            f"If something on the site is hard to use, or you need information in a different format, email {mail} and tell us the page and the problem. We aim to reply within two business days and will work with you to get you what you need.",
        ]),
        ("Last review", [
            f'This statement was last reviewed on {c["updated"]}.',
        ]),
    ]
