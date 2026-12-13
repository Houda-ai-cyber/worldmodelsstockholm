#!/usr/bin/env python3
"""Builds the inner pages of worldmodelsstockholm.se (Events, Learn, Join) from one template,
so the nav, footer and metadata stay identical everywhere.

    python3 tools/build_pages.py

To add an event: add an entry to EVENTS below, write its page in event_pages(), and re-run.
The home page (index.html) is hand-written because it carries the live 3D stage.
"""
import json, os, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://worldmodelsstockholm.se"
LUMA_EVENT = "https://luma.com/v3pe9rgn"
LUMA_CAL = "https://luma.com/worldmodels-stockholm"
TODAY = "2026-12-05"

ORG = {"@type": "Organization", "@id": f"{SITE}/#org", "name": "World Models Stockholm", "url": f"{SITE}/", "email": "hello@worldmodelsstockholm.se"}
AUTHOR = {"@type": "Person", "name": "Houda Abouelhouda", "jobTitle": "Founder, World Models Stockholm"}


def nav(active):
    def a(href, label, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    return f'''<nav class="nav" aria-label="Main"><div class="wrap">
  <a class="brand" href="/"><img src="/assets/mark-112.webp" alt="" width="30" height="30"><span>World Models Stockholm</span></a>
  <div class="nav__links">{a("/events/", "Events", "events")}{a("/learn/", "Learn", "learn")}{a("/join/", "Join", "join")}</div>
  <a class="nav__cta" href="{LUMA_CAL}">Follow</a>
</div></nav>'''


FOOTER = f'''<footer><div class="wrap">
  <div class="foot__brand"><a class="foot__logo" href="/"><img src="/assets/mark-112.webp" alt="" width="32" height="32"><span>World Models Stockholm</span></a> <span>Contact us: <a href="mailto:hello@worldmodelsstockholm.se">hello@worldmodelsstockholm.se</a></span></div>
  <nav class="foot" aria-label="Footer"><a href="/events/">Events</a><a href="/learn/">Learn</a><a href="/join/">Join</a><a href="{LUMA_CAL}">Get event invites</a></nav>
</div></footer>'''


def page(path, *, title, description, active, body, schema=None, og_image="/assets/og-sky.jpg", og_type="website"):
    url = f"{SITE}{path}"
    graph = [ORG] + (schema or [])
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    doc = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="theme-color" content="#edf2f3">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="{SITE}{og_image}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="{og_type}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="48x48" href="/assets/favicon-48.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<link rel="preload" href="/fonts/archivo-latin-wdth-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v=6">
<script type="application/ld+json">{ld}</script>
<script defer src="https://cloud.umami.is/script.js" data-website-id="ce3e439c-a4ae-4220-9852-ba8d9eac5bfd" data-domains="worldmodelsstockholm.se"></script>
<script>document.addEventListener("click",function(e){{var a=e.target.closest&&e.target.closest("a[href]");if(!a||!window.umami)return;var h=a.href;if(h.indexOf("luma.com/")>-1)umami.track(h.indexOf("worldmodels-stockholm")>-1?"Luma calendar click":"Luma event click");else if(h.indexOf("mailto:")===0)umami.track("Email click")}});</script>
</head>
<body>
{nav(active)}
<main>
{body}
</main>
{FOOTER}
</body>
</html>
'''
    out = os.path.join(ROOT, path.strip("/"), "index.html") if path != "/404" else os.path.join(ROOT, "404.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        f.write(doc)
    return path


def crumbs(*items):
    parts = []
    for href, label in items:
        parts.append(f'<a href="{href}">{label}</a>' if href else label)
    return '<div class="crumbs">' + " / ".join(parts) + "</div>"


def breadcrumb_ld(*items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": label, "item": f"{SITE}{href}"} for i, (href, label) in enumerate(items)]}


CTA = f'''<section class="band"><div class="wrap"><div class="cta">
  <div><h2>Hear about the next one</h2><p>Invites go out on Luma first. Follow the calendar and you'll get them.</p></div>
  <div class="btns"><a class="btn btn--primary" href="{LUMA_CAL}">Follow on Luma</a><a class="btn btn--ghost" href="/join/">Get involved</a></div>
</div></div></section>'''

# ---------------------------------------------------------------- events
EVENT1 = {
    "path": "/events/1-path-to-agi/",
    "num": 1,
    "name": "World Models: Path to AGI?",
    "date": "Friday 18 December 2026, 18:00–20:00",
    "start": "2026-12-18T18:00:00+01:00",
    "end": "2026-12-18T20:00:00+01:00",
    "venue": "Underverket Coworking, Surbrunnsgatan 10, Stockholm",
    "summary": "A researcher, someone who works with the data, and a builder each give a short take on world models. Then the room debates one question: are world models how we get to AGI, or a detour?",
    "luma": LUMA_EVENT,
    "image": "/assets/event-cover.jpg",
}

EVENT2 = {
    "num": 2,
    "name": "NeurIPS 2026 Recap: What's Next for AI in 2027?",
    "date": "Friday 22 January 2027, 18:00",
    "start": "2027-01-22T18:00:00+01:00",
    "end": "2027-01-22T20:30:00+01:00",
    "venue": "Underverket Coworking, Surbrunnsgatan 10, Stockholm",
    "summary": "NeurIPS was far from Stockholm this year, so we're bringing the conversation here. Stockholm researchers give short talks on NeurIPS 2026 highlights, then we unpack one world models paper together and discuss it in small groups.",
    "path": "/events/2-neurips-recap/",
    "luma": "https://luma.com/xex8fwye",
    "luma_id": "evt-dXY0tp6EW80rl4k",
    "image": "/assets/event-2-cover.jpg",
}

EVENT_BRAIN = {
    "label": "Special",
    "name": "Is the Brain a World Model?",
    "subtitle": "The Computer and the Brain, revisited",
    "date": "Friday 15 January 2027, 18:00",
    "start": "2027-01-15T18:00:00+01:00",
    "end": "2027-01-15T20:30:00+01:00",
    "venue": "Stockholm, venue to be announced",
    "summary": "In 1958, John von Neumann's last book asked how a computer differs from a brain. Almost 70 years later, neuroscientists and AI researchers sit at the same table for one night to find out how close the two really are.",
    "path": "/events/brain-world-model/",
    "luma": "https://luma.com/dnn3i8wx",
    "luma_id": "evt-XJngVozx2IvvjYD",
    "image": "/assets/event-brain-cover.jpg",
    "valid_from": "2026-12-14T00:00:00+01:00",
}


def event_ld(e):
    where = ({"@type": "Place", "name": "Stockholm", "address": {"@type": "PostalAddress", "addressLocality": "Stockholm", "addressCountry": "SE"}}
             if "num" not in e else
             {"@type": "Place", "name": "Underverket Coworking", "address": {"@type": "PostalAddress", "streetAddress": "Surbrunnsgatan 10", "postalCode": "113 48", "addressLocality": "Stockholm", "addressCountry": "SE"}})
    title = f"World Models Stockholm #{e['num']}: {e['name']}" if "num" in e else f"World Models Stockholm: {e['name']} {e['subtitle']}"
    return {"@type": "Event", "name": title, "startDate": e["start"], "endDate": e["end"],
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "eventStatus": "https://schema.org/EventScheduled",
            "location": where,
            "image": [f"{SITE}{e['image']}"], "description": e["summary"], "organizer": {"@id": f"{SITE}/#org"},
            "offers": {"@type": "Offer", "url": e["luma"], "price": "0", "priceCurrency": "SEK", "availability": "https://schema.org/InStock", "validFrom": e.get("valid_from", "2026-11-25T00:00:00+01:00")},
            "url": f"{SITE}{e['path']}" if "path" in e else e["luma"]}


def events_hub():
    e, e2, eb = EVENT1, EVENT2, EVENT_BRAIN
    body = f'''<header class="sky"><div class="wrap">
  {crumbs(("/", "Home"), (None, "Events"))}
  <h1>Events</h1>
  <p class="lead">We meet in Stockholm for a short panel, a debate and a drink afterwards. Each event has its own page, and after the evening we add what was said and what to read next.</p>
</div></header>

<section class="band"><div class="wrap">
  <div class="head"><div><h2>Upcoming events</h2></div></div>
  <a class="event" href="{e['path']}">
    <img src="/assets/event-cover.jpg" alt="World Models: Path to AGI? event cover" width="1080" height="1080" loading="lazy">
    <div class="event__body">
      <div><span class="tag live">#{e['num']}, open for requests</span></div>
      <div class="mono c">{e['date']}</div>
      <h3>{e['name']}</h3>
      <p>{e['summary']}</p>
      <p style="color:var(--muted)">{e['venue']}</p>
      <div class="btns"><span class="btn btn--primary">Event page</span></div>
    </div>
  </a>
  <div class="event">
    <a href="{eb['path']}"><img src="{eb['image']}" alt="Is the Brain a World Model? event cover: a pink brain wired like a circuit board" width="1080" height="1080" loading="lazy"></a>
    <div class="event__body">
      <div><span class="tag live">{eb['label']}, open for requests</span></div>
      <div class="mono c">{eb['date']}</div>
      <h3><a href="{eb['path']}" style="color:inherit;text-decoration:none">{eb['name']}</a></h3>
      <p>{eb['summary']}</p>
      <p style="color:var(--muted)">{eb['venue']}</p>
      <div class="btns"><a class="btn btn--primary" href="{eb['luma']}" data-luma-action="checkout" data-luma-event-id="{eb['luma_id']}" data-luma-utm-source="website">Request to join on Luma</a><a class="btn btn--ghost" href="{eb['path']}">Event page</a></div>
    </div>
  </div>
  <div class="event">
    <a href="{e2['path']}"><img src="{e2['image']}" alt="NeurIPS 2026 Recap in Stockholm event cover" width="1080" height="1080" loading="lazy"></a>
    <div class="event__body">
      <div><span class="tag live">#{e2['num']}, open for requests</span></div>
      <div class="mono c">{e2['date']}</div>
      <h3><a href="{e2['path']}" style="color:inherit;text-decoration:none">{e2['name']}</a></h3>
      <p>{e2['summary']}</p>
      <p style="color:var(--muted)">{e2['venue']}</p>
      <div class="btns"><a class="btn btn--primary" href="{e2['luma']}" data-luma-action="checkout" data-luma-event-id="{e2['luma_id']}" data-luma-utm-source="website">Request to join on Luma</a><a class="btn btn--ghost" href="{e2['path']}">Event page</a></div>
    </div>
  </div>
  <script id="luma-checkout" src="https://embed.lu.ma/checkout-button.js" defer></script>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><h2>Past events</h2></div></div>
  <div class="empty"><b>Nothing here yet.</b>The first event is on 18 December. Afterwards we'll post a short write-up of the debate and the readings the panel mentioned, so you can catch up if you couldn't come.</div>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><h2>How an evening runs</h2></div></div>
  <div class="grid">
    <div class="card"><div class="mono">18:00</div><h3>Arrive</h3><p>Get a drink and meet people.</p></div>
    <div class="card" style="--c:var(--violet)"><div class="mono">18:15</div><h3>Panel</h3><p>Three short talks from people working on world models. No sales pitches.</p></div>
    <div class="card" style="--c:var(--pink)"><div class="mono">18:45</div><h3>Debate</h3><p>One question, and everyone gets to weigh in. Then we stay for drinks.</p></div>
  </div>
</div></section>
{CTA}'''
    page("/events/", title="Events | World Models Stockholm", active="events", body=body,
         description="World Models Stockholm events: monthly, numbered evenings in Stockholm with expert panels and open debates on world models in AI. Upcoming events and the full archive.",
         schema=[event_ld(e), event_ld(eb), event_ld(e2), breadcrumb_ld(("/", "Home"), ("/events/", "Events"))])


def event_pages():
    e = EVENT1
    body = f'''<header class="sky"><div class="wrap">
  {crumbs(("/", "Home"), ("/events/", "Events"), (None, f"#{e['num']}"))}
  <h1>World Models: Path to AGI?</h1>
  <p class="lead">{e['summary']}</p>
  <div class="btns" style="margin-top:28px"><a class="btn btn--primary" href="{LUMA_EVENT}" data-luma-action="checkout" data-luma-event-id="evt-QTC2oBguFRRAlrZ" data-luma-utm-source="website">Request to join on Luma</a><script id="luma-checkout" src="https://embed.lu.ma/checkout-button.js" defer></script><a class="btn btn--ghost" href="#read">What to read first</a></div>
</div></header>

<section class="band"><div class="wrap">
  <article class="event">
    <img src="/assets/event-cover.jpg" alt="World Models: Path to AGI? event cover" width="1080" height="1080">
    <div class="event__body">
      <div class="mono c">{e['date']}</div>
      <h3>Our first evening</h3>
      <p>{e['venue']}</p>
      <ul class="rows">
        <li><span class="mono">18:00</span>Doors open</li>
        <li><span class="mono">18:15</span>Panel</li>
        <li><span class="mono">18:45</span>Debate: are world models the path to AGI?</li>
        <li><span class="mono">19:15</span>Drinks</li>
      </ul>
      <p style="color:var(--muted);font-size:14px">Free. The room is small, so we approve requests on Luma.</p>
    </div>
  </article>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><h2>Who's speaking</h2></div><p class="lead" style="max-width:420px">We'll name the panel here in the week before the event.</p></div>
  <div class="grid">
    <div class="card"><div class="mono">01</div><h3>Research</h3><p>What's actually new about world models, and which parts are old ideas coming back.</p></div>
    <div class="card" style="--c:var(--violet)"><div class="mono">02</div><h3>Data</h3><p>The video and sensor data these models learn from, and why getting it is hard.</p></div>
    <div class="card" style="--c:var(--pink)"><div class="mono">03</div><h3>Building</h3><p>What it takes to use world models in a real product.</p></div>
  </div>
</div></section>

<section class="band" id="read"><div class="wrap">
  <div class="head"><div><h2>What to read first</h2></div><p class="lead" style="max-width:420px">You don't need to, but it helps. If you only read one, read the first.</p></div>
  <div class="grid">
    <a class="card feature" href="/learn/what-is-a-world-model/"><span class="tag live">10 min</span><h3>What is a world model?</h3><p>Our short introduction. Ten minutes, no maths.</p><span class="more">Read</span></a>
    <a class="card" href="https://openreview.net/forum?id=BZ5a1r-kVsf" style="--c:var(--violet)"><span class="tag">Position paper, 2022</span><h3>A Path Towards Autonomous Machine Intelligence</h3><p>Yann LeCun's long paper arguing that AI needs world models. The first few sections are enough.</p><span class="more">Open</span></a>
    <a class="card" href="https://deepmind.google/discover/blog/genie-3-a-new-frontier-for-world-models/" style="--c:var(--pink)"><span class="tag">Google DeepMind, 2025</span><h3>Genie 3: a new frontier for world models</h3><p>Google DeepMind's announcement, with videos of worlds made from a single sentence.</p><span class="more">Open</span></a>
  </div>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><h2>Write-up</h2></div></div>
  <div class="empty"><b>After 18 December.</b>We'll add the main arguments from the debate and anything the panel recommended reading.</div>
</div></section>
{CTA}'''
    page(e["path"], title=f"#{e['num']} World Models: Path to AGI? | Fri 18 Dec 2026, Stockholm", active="events", body=body,
         description=f"World Models Stockholm #{e['num']}: a panel and open debate on whether world models are the path to AGI. Fri 18 Dec 2026, 18:00, Underverket Coworking, Stockholm. Free, register on Luma.",
         og_image="/assets/event-cover.jpg",
         schema=[event_ld(e), breadcrumb_ld(("/", "Home"), ("/events/", "Events"), (e["path"], f"#{e['num']} {e['name']}"))])


def event2_page():
    e = EVENT2
    body = f'''<header class="sky"><div class="wrap">
  {crumbs(("/", "Home"), ("/events/", "Events"), (None, f"#{e['num']}"))}
  <h1>NeurIPS 2026 Recap: What's Next for AI in 2027?</h1>
  <p class="lead">{e['summary']}</p>
  <div class="btns" style="margin-top:28px"><a class="btn btn--primary" href="{e['luma']}" data-luma-action="checkout" data-luma-event-id="{e['luma_id']}" data-luma-utm-source="website">Request to join on Luma</a><script id="luma-checkout" src="https://embed.lu.ma/checkout-button.js" defer></script><a class="btn btn--ghost" href="#read">What to read first</a></div>
</div></header>

<section class="band"><div class="wrap">
  <article class="event">
    <img src="{e['image']}" alt="NeurIPS 2026 Recap in Stockholm event cover" width="1080" height="1080">
    <div class="event__body">
      <div class="mono c">{e['date']}</div>
      <h3>Our second evening</h3>
      <p>{e['venue']}</p>
      <ul class="rows">
        <li><span class="mono">18:00</span>Doors open, drinks and snacks</li>
        <li><span class="mono">18:15</span>Lightning talks: highlights from NeurIPS 2026, explained by Stockholm researchers</li>
        <li><span class="mono">18:45</span>Paper deep dive: one world models paper we unpack together, then discuss in small groups</li>
        <li><span class="mono">19:45</span>Mingle</li>
      </ul>
      <p style="color:var(--muted);font-size:14px">Free. The room is small, so we approve requests on Luma. An independent community event, not affiliated with NeurIPS.</p>
    </div>
  </article>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><h2>Give a lightning talk</h2></div><p class="lead" style="max-width:460px">Ten minutes on a NeurIPS 2026 paper you think everyone should know about, and how it connects to your own work. Say so when you register, or email <a href="mailto:hello@worldmodelsstockholm.se">hello@worldmodelsstockholm.se</a>. We'll name the speakers here.</p></div>
</div></section>

<section class="band" id="read"><div class="wrap">
  <div class="head"><div><h2>What to read first</h2></div><p class="lead" style="max-width:460px">You don't need to, but it helps. One question ran through NeurIPS 2026's world models workshops: can a world model keep learning after it's deployed?</p></div>
  <div class="grid">
    <a class="card feature" href="https://continual-world-models-workshop.github.io/"><span class="tag live">NeurIPS 2026 workshop</span><h3>Continual World Models</h3><p>Sydney, 12 December. Today's world models are trained once and then frozen. This workshop asks how they can notice when their predictions go wrong and update themselves from new experience. Speakers include Danijar Hafner (Dreamer) and Sherry Yang; 39 accepted papers.</p><span class="more">Open</span></a>
    <a class="card" href="https://arxiv.org/abs/2606.32026" style="--c:var(--violet)"><span class="tag">Paper, 2026</span><h3>AdaJEPA: An Adaptive Latent World Model</h3><p>A JEPA world model that adapts as the world changes, co-authored by Yann LeCun. Accepted at the workshop.</p><span class="more">Open</span></a>
    <a class="card" href="https://neurips.cc/virtual/2026/159512" style="--c:var(--pink)"><span class="tag">Paper, 2026</span><h3>Continual World Modeling via Sleep</h3><p>Borrows an idea from the brain: the model consolidates what it learned during a "sleep" phase, so new experience doesn't wipe out the old.</p><span class="more">Open</span></a>
  </div>
  <p style="margin-top:20px"><a href="/learn/what-is-a-world-model/">New to world models? Start with our 10-minute introduction.</a></p>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><h2>Write-up</h2></div></div>
  <div class="empty"><b>After 22 January.</b>We'll add the papers from the talks and the main points from the table discussions.</div>
</div></section>
{CTA}'''
    page(e["path"], title=f"#{e['num']} NeurIPS 2026 Recap: What's Next for AI in 2027? | Fri 22 Jan 2027, Stockholm", active="events", body=body,
         description=f"World Models Stockholm #{e['num']}: lightning talks on NeurIPS 2026 highlights and a world models paper deep dive. Fri 22 Jan 2027, 18:00, Underverket Coworking, Stockholm. Free, register on Luma.",
         og_image=e["image"],
         schema=[event_ld(e), breadcrumb_ld(("/", "Home"), ("/events/", "Events"), (e["path"], f"#{e['num']} {e['name']}"))])


def event_brain_page():
    e = EVENT_BRAIN
    body = f'''<header class="sky"><div class="wrap">
  {crumbs(("/", "Home"), ("/events/", "Events"), (None, e['label']))}
  <h1>{e['name']}</h1>
  <p class="lead" style="margin-top:6px"><em>{e['subtitle']}</em></p>
  <p class="lead">{e['summary']}</p>
  <div class="btns" style="margin-top:28px"><a class="btn btn--primary" href="{e['luma']}" data-luma-action="checkout" data-luma-event-id="{e['luma_id']}" data-luma-utm-source="website">Request to join on Luma</a><script id="luma-checkout" src="https://embed.lu.ma/checkout-button.js" defer></script><a class="btn btn--ghost" href="#read">What to read first</a></div>
</div></header>

<section class="band"><div class="wrap">
  <article class="event">
    <img src="{e['image']}" alt="Is the Brain a World Model? event cover: a pink brain wired like a circuit board" width="1080" height="1080">
    <div class="event__body">
      <div class="mono c">{e['date']}</div>
      <h3>What we'll explore</h3>
      <p>{e['venue']}</p>
      <ul class="rows">
        <li><span class="mono">01</span>What von Neumann got right in 1958, and what he got wrong</li>
        <li><span class="mono">02</span>Voices from Amsterdam and Paris: scientists on whether the brain is a world model</li>
        <li><span class="mono">03</span>What the brain actually does: prediction, perception and memory</li>
        <li><span class="mono">04</span>What AI world models do: learning how the world works to imagine and plan</li>
        <li><span class="mono">05</span>Friston's free energy principle: the brain as a prediction machine</li>
        <li><span class="mono">06</span>The debate: should AI copy the brain, and what should it borrow next?</li>
      </ul>
      <p style="color:var(--muted);font-size:14px">Free. Only 20 places, so we approve requests on Luma.</p>
    </div>
  </article>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><h2>Who it's for</h2></div><p class="lead" style="max-width:460px">Neuroscientists, AI researchers, cognitive scientists, builders and anyone curious about minds and machines. No PhD needed. Speakers will be announced here.</p></div>
</div></section>

<section class="band" id="read"><div class="wrap">
  <div class="head"><div><h2>What to read first</h2></div><p class="lead" style="max-width:460px">You don't need to, but it helps.</p></div>
  <div class="grid">
    <a class="card feature" href="https://yalebooks.yale.edu/book/9780300181111"><span class="tag live">Book, 1958</span><h3>The Computer and the Brain</h3><p>John von Neumann's last book, written for lectures he never gave. Short, and still a good read.</p><span class="more">Open</span></a>
    <a class="card" href="https://www.ias.edu/von-neumann" style="--c:var(--violet)"><span class="tag">Biography</span><h3>John von Neumann: life, work and legacy</h3><p>The Institute for Advanced Study on the man who designed the architecture of the modern computer.</p><span class="more">Open</span></a>
    <a class="card" href="/learn/what-is-a-world-model/" style="--c:var(--pink)"><span class="tag">10 min</span><h3>What is a world model?</h3><p>Our short introduction to the AI side of the question. No maths.</p><span class="more">Read</span></a>
  </div>
</div></section>
{CTA}'''
    page(e["path"], title=f"{e['name']} {e['subtitle']} | Fri 15 Jan 2027, Stockholm", active="events", body=body,
         description="World Models Stockholm: neuroscientists and AI researchers ask whether the brain is a world model, almost 70 years after von Neumann's The Computer and the Brain. Fri 15 Jan 2027, 18:00, Stockholm. Free, 20 places, register on Luma.",
         og_image=e["image"],
         schema=[event_ld(e), breadcrumb_ld(("/", "Home"), ("/events/", "Events"), (e["path"], e['name']))])


# ---------------------------------------------------------------- learn
PAPERS = [
    ("1943", "The Nature of Explanation", "Kenneth Craik", None, "The original idea: a mind carries a small-scale model of reality and uses it to try out actions before taking them."),
    ("2018", "World Models", "Ha & Schmidhuber", "https://arxiv.org/abs/1803.10122", "The paper that named the field: an agent learns a compressed model of a game, then trains inside its own dream."),
    ("2019", "Learning Latent Dynamics for Planning from Pixels (PlaNet)", "Hafner et al.", "https://arxiv.org/abs/1811.04551", "Planning directly inside a learned latent world, from images."),
    ("2019", "Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model (MuZero)", "Schrittwieser et al.", "https://arxiv.org/abs/1911.08265", "Superhuman play without being told the rules: it learns the model it plans with."),
    ("2019", "Dream to Control (Dreamer)", "Hafner et al.", "https://arxiv.org/abs/1912.01603", "Learning behaviour purely from imagined trajectories."),
    ("2022", "A Path Towards Autonomous Machine Intelligence", "Yann LeCun", "https://openreview.net/forum?id=BZ5a1r-kVsf", "The JEPA manifesto: predict in representation space, not pixels."),
    ("2023", "Mastering Diverse Domains through World Models (DreamerV3)", "Hafner et al.", "https://arxiv.org/abs/2301.04104", "One algorithm, fixed settings, many domains, including diamonds in Minecraft from scratch."),
    ("2023", "Self-Supervised Learning from Images with a JEPA (I-JEPA)", "Assran et al.", "https://arxiv.org/abs/2301.08243", "The first JEPA for images."),
    ("2024", "Genie: Generative Interactive Environments", "Bruce et al.", "https://arxiv.org/abs/2402.15391", "A world you can play, learned from unlabelled internet videos."),
]


def learn_hub():
    rows = "\n".join(
        f'<li><span class="mono">{y}</span><div>{f"<a href=\"{u}\" style=\"color:var(--text)\">{html.escape(t)}</a>" if u else html.escape(t)} <small>{html.escape(a)}. {html.escape(n)}</small></div></li>'
        for y, t, a, u, n in PAPERS)
    body = f'''<header class="sky"><div class="wrap">
  {crumbs(("/", "Home"), (None, "Learn"))}
  <h1>Learn</h1>
  <p class="lead">Short explainers, a free course that builds world models step by step, and the papers worth reading. You don't need a research background to start.</p>
</div></header>

<section class="band"><div class="wrap">
  <div class="head"><div><h2>If you're new</h2></div></div>
  <div class="grid two">
    <a class="card feature" href="/learn/what-is-a-world-model/"><span class="tag live">Explainer, 10 min</span><h3>What is a world model?</h3><p>What they are, how they work, how they differ from ChatGPT, and why some researchers think they're needed for AGI.</p><span class="more">Read</span></a>
    <a class="card feature" href="/learn/world-models-from-scratch/" style="--c:var(--violet)"><span class="tag live">Course, 20 modules</span><h3>World models from scratch</h3><p>Twenty steps from a first neural network to JEPA and a small Genie, each one written in code.</p><span class="more">See the course</span></a>
  </div>
</div></section>

<section class="band" style="padding-top:0"><div class="wrap">
  <div class="head"><div><h2>Models in the news</h2></div></div>
  <div class="grid two">
    <a class="card feature" href="/learn/genie-3-explained/" style="--c:var(--pink)"><span class="tag live">New, 8 min</span><h3>Genie 3, explained</h3><p>How Google DeepMind turns a sentence into a world you can walk around in, where it falls short, and what Genie 4 changes.</p><span class="more">Read</span></a>
  </div>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><h2>Being written</h2></div><p class="lead" style="max-width:420px">These are next. Follow the calendar to hear when they're up.</p></div>
  <div class="grid">
    <div class="card"><span class="tag soon">Soon</span><h3>World models vs LLMs</h3><p>What each is good at, and where each breaks.</p></div>
    <div class="card" style="--c:var(--pink)"><span class="tag soon">Soon</span><h3>JEPA, explained</h3><p>Why Yann LeCun wants models to predict meaning instead of pixels.</p></div>
    <div class="card"><span class="tag soon">Soon</span><h3>Who's building world models</h3><p>Labs and startups working on them, including in Stockholm.</p></div>
    <div class="card" style="--c:var(--violet)"><span class="tag soon">Soon</span><h3>Paper of the month</h3><p>One paper we all read before an event and talk about there.</p></div>
    <div class="card" style="--c:var(--pink)"><span class="tag soon">Soon</span><h3>Event write-ups</h3><p>What was said at each event, in the <a href="/events/" style="color:var(--cyan)">archive</a>.</p></div>
  </div>
</div></section>

<section class="band" id="papers"><div class="wrap">
  <div class="head"><div><h2>Key papers</h2></div></div>
  <ul class="rows">
{rows}
  </ul>
</div></section>
{CTA}'''
    page("/learn/", title="Learn world models | World Models Stockholm", active="learn", body=body,
         description="Learn world models in AI from zero: plain-English explainers, a free 20-module course that builds world models from scratch, and a reading list of the key papers.",
         schema=[breadcrumb_ld(("/", "Home"), ("/learn/", "Learn"))])


ARTICLE_FAQ = [
    ("What is a world model in AI?", "A world model is an AI system that learns an internal representation of how its environment works, so it can predict what will happen next and plan by imagining the outcomes of actions before taking them."),
    ("How is a world model different from an LLM like ChatGPT?", "A large language model is trained to predict the next word in text. A world model is trained to predict how a world changes, usually from video, sensor data or interaction. LLMs are best at language; world models are aimed at acting in physical or simulated worlds."),
    ("What are examples of world models?", "Well-known examples include Ha and Schmidhuber's World Models (2018), DeepMind's MuZero, the Dreamer family, Meta's JEPA models (I-JEPA, V-JEPA), Google DeepMind's Genie 3 and NVIDIA's Cosmos world foundation models."),
    ("Are world models the path to AGI?", "It's an open debate. Researchers such as Yann LeCun argue that AI needs world models to reason and plan like humans do. Others think scaling language models, or combining both, will get there. It's the exact question World Models Stockholm debates at its first event."),
]


def article():
    faq_html = "\n".join(f"<h3>{html.escape(q)}</h3>\n<p>{html.escape(a)}</p>" for q, a in ARTICLE_FAQ)
    path = "/learn/what-is-a-world-model/"
    body = f'''<header class="sky"><div class="wrap">
  {crumbs(("/", "Home"), ("/learn/", "Learn"), (None, "Explainer"))}
  <h1>What is a world model?</h1>
  <p class="lead">What they are, how they work, and why robotics labs, game studios and Yann LeCun all care about them.</p>
  <div class="byline"><img src="/assets/mark-112.webp" alt="" width="36" height="36"><span>By Houda Abouelhouda, updated 5 December 2026, 10 min read</span></div>
</div></header>

<section class="band"><div class="wrap article">
<div class="prose">
  <div class="answer">A <strong>world model</strong> is an AI system that learns an internal picture of how the world works, so it can <strong>predict what will happen next</strong> and <strong>plan by imagining</strong> the results of its actions before it takes them. Language models predict the next word. World models predict the next moment.</div>

  <h2 id="analogy">An everyday analogy</h2>
  <p>Before you cross a street, you don't step out and see what happens. You glance at the car, guess its speed, and imagine whether you'll make it. That guess comes from a model of the world you've built up since childhood: objects keep moving, heavy things fall, cars don't stop instantly.</p>
  <p>The idea is old. In 1943 the psychologist Kenneth Craik suggested that the mind carries a "small-scale model" of reality and uses it to try out actions in its head. A world model gives an AI that same ability: a simulator in its head that it can run forward to test "what if?"</p>

  <h2 id="how">How a world model works</h2>
  <p>Almost every world model, from a 2018 research paper to Google DeepMind's Genie 3, has the same four parts:</p>
  <ol>
    <li><strong>Observe.</strong> It takes in the world: video frames, sensor readings, game screens.</li>
    <li><strong>Compress.</strong> It squeezes each observation into a small internal summary (a "latent state") that keeps what matters and drops the noise.</li>
    <li><strong>Predict.</strong> Given the current state and an action, it predicts the next state. Chain these predictions and you get an imagined future.</li>
    <li><strong>Plan.</strong> An agent tries many imagined futures and picks the action that leads to the best one, then acts in the real world and learns from the surprise.</li>
  </ol>
  <p>That's what the animation on our home page shows: a point moving across a landscape (the agent now), with a trail ahead of it (what its world model predicts). The further ahead it predicts, the less certain it gets.</p>

  <h2 id="vs-llm">World models vs large language models</h2>
  <table>
    <tr><th></th><th>Language models (LLMs)</th><th>World models</th></tr>
    <tr><td><strong>Predicts</strong></td><td>The next word</td><td>The next state of a world</td></tr>
    <tr><td><strong>Learns from</strong></td><td>Text</td><td>Video, sensors, interaction</td></tr>
    <tr><td><strong>Good at</strong></td><td>Language, knowledge, code</td><td>Physics, cause and effect, planning actions</td></tr>
    <tr><td><strong>Used in</strong></td><td>Chatbots, assistants</td><td>Robots, self-driving, games, simulation</td></tr>
  </table>
  <p>They aren't really competing. Many researchers expect future systems to use both.</p>

  <h2 id="history">A short history in six milestones</h2>
  <ul>
    <li><strong>2018, World Models (Ha &amp; Schmidhuber).</strong> An agent learns a model of a racing game, then trains entirely inside its own "dream" and still drives well in the real game.</li>
    <li><strong>2019, MuZero (DeepMind).</strong> Masters Go, chess, shogi and Atari without being told the rules, by learning the model it plans with.</li>
    <li><strong>2019 to 2023, Dreamer.</strong> Agents that learn behaviour from imagined experience. DreamerV3 collected diamonds in Minecraft from scratch.</li>
    <li><strong>2022, JEPA (Yann LeCun).</strong> A proposal to predict in an abstract representation space instead of pixel by pixel, followed by I-JEPA for images and V-JEPA for video.</li>
    <li><strong>2025, Genie 3 (Google DeepMind).</strong> Generates explorable 3D worlds in real time from a text prompt. <a href="/learn/genie-3-explained/">Genie 3, explained</a>.</li>
    <li><strong>2025, world foundation models.</strong> NVIDIA's Cosmos and others train large world models on huge amounts of video for robots and self-driving cars.</li>
  </ul>
  <p>Want to build these yourself? Our free course <a href="/learn/world-models-from-scratch/">World models from scratch</a> walks through them one module at a time.</p>

  <h2 id="uses">Where world models are used</h2>
  <ul>
    <li><strong>Robotics:</strong> robots practise in imagination before risking a real arm or a real fall.</li>
    <li><strong>Self-driving:</strong> predicting what other cars and people will do in the next few seconds, and generating rare situations to train on.</li>
    <li><strong>Games and virtual worlds:</strong> generating playable worlds on the fly instead of hand-building every level.</li>
    <li><strong>Science and industry:</strong> fast learned simulators for weather, materials and factories.</li>
  </ul>

  <h2 id="agi">Are world models the path to AGI?</h2>
  <p>This is the big debate. The case for: humans and animals learn mostly by watching and interacting with the world, not by reading, and a system that can predict consequences can reason and plan. Yann LeCun has argued for years that this is the missing piece.</p>
  <p>The case against, or at least "not yet": language models keep improving with scale, predicting the real world is extremely hard, and it's unclear whether one model can cover everything from physics to social situations. It's very likely the answer involves both.</p>
  <p>It's exactly the question we put to a panel and the whole room at <a href="/events/1-path-to-agi/">World Models Stockholm #1</a> on 18 December 2026.</p>

  <h2 id="faq">Frequently asked questions</h2>
  {faq_html}
</div>
<aside class="toc" aria-label="On this page">
  
  <a href="#analogy">An everyday analogy</a><a href="#how">How it works</a><a href="#vs-llm">World models vs LLMs</a><a href="#history">A short history</a><a href="#uses">Where they're used</a><a href="#agi">The path to AGI?</a><a href="#faq">FAQ</a>
</aside>
</div></section>
{CTA}'''
    schema = [
        {"@type": "Article", "headline": "What is a world model? Explained simply", "description": "A plain-English explanation of world models in AI: what they are, how they work, how they differ from LLMs, and whether they lead to AGI.",
         "author": AUTHOR, "publisher": {"@id": f"{SITE}/#org"}, "datePublished": TODAY, "dateModified": TODAY, "mainEntityOfPage": f"{SITE}{path}", "image": f"{SITE}/assets/og-sky.jpg", "inLanguage": "en"},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in ARTICLE_FAQ]},
        breadcrumb_ld(("/", "Home"), ("/learn/", "Learn"), (path, "What is a world model?")),
    ]
    page(path, title="What is a world model? Explained simply | World Models Stockholm", active="learn", body=body, og_type="article",
         description="A world model is an AI that learns how the world works so it can predict what happens next and plan by imagining. A plain-English guide: how they work, world models vs LLMs, key examples, and the AGI debate.",
         schema=schema)


GENIE_FAQ = [
    ("What is Genie 3?", "Genie 3 is a world model from Google DeepMind, announced in August 2025. From a text prompt it generates a 3D world you can walk around in real time, at 720p and around 24 frames per second, and it predicts each new frame from what came before and what you do."),
    ("Can I try Genie 3?", "Google opened Genie 3 to the public as Project Genie, an experimental Google Labs prototype, in January 2026. It started with Google AI Ultra subscribers aged 18+ in the US, each world lasts about 60 seconds, and access later widened to AI Ultra subscribers in more countries."),
    ("Is Genie 3 a game engine?", "No. A game engine runs hand-written rules and stored 3D assets. Genie 3 has no rules or assets: a neural network imagines every frame, learned from video. That's why it can make almost any world from a sentence, and also why physics and control can be imperfect."),
    ("How is Genie 3 different from a video model like Veo or Sora?", "A video model renders a fixed clip from start to finish. Genie 3 generates frame by frame in response to your actions, so the future depends on what you do. That action-conditioned prediction is what makes it a world model."),
    ("What is Genie 4?", "Genie 4 is the successor, announced by Google DeepMind on 27 October 2026. It adds natively generated audio and dialogue and lets you steer a world in real time with text, with Gemini guiding the simulation. It started as a research preview for trusted testers."),
    ("Why does Genie matter for AGI?", "Agents need somewhere to practise. If a world model can generate endless, varied, interactive worlds, robots and AI agents can train in them safely and cheaply. Google DeepMind presents the Genie models as a step toward that, and toward AGI."),
]


def genie():
    faq_html = "\n".join(f"<h3>{html.escape(q)}</h3>\n<p>{html.escape(a)}</p>" for q, a in GENIE_FAQ)
    path = "/learn/genie-3-explained/"
    body = f'''<header class="sky"><div class="wrap">
  {crumbs(("/", "Home"), ("/learn/", "Learn"), (None, "Genie 3"))}
  <h1>Genie 3, explained</h1>
  <p class="lead">How Google DeepMind's world model turns one sentence into a world you can walk around in, what it can and can't do, and what Genie 4 adds.</p>
  <div class="byline"><img src="/assets/mark-112.webp" alt="" width="36" height="36"><span>By Houda Abouelhouda, updated 5 December 2026, 8 min read</span></div>
</div></header>

<section class="band"><div class="wrap article">
<div class="prose">
  <div class="answer"><strong>Genie 3</strong> is a world model from Google DeepMind, announced in August 2025. You describe a world in a sentence and it <strong>generates it live, frame by frame, as you move through it</strong>, at 720p and around 24 frames per second. There's no game engine underneath: a neural network <strong>imagines every frame</strong> from what it has seen and what you just did.</div>

  <h2 id="what">What Genie 3 does</h2>
  <p>Type "a foggy harbour at dawn, seen from a small boat", and a few seconds later you're in it. Press a key to move forward and the next frame shows the harbour from a step further on. Turn around and the boats you passed are still there.</p>
  <p>Nothing in that world was built by hand. There are no 3D models, no level design and no physics code. Genie 3 learned what worlds look like and how they change by watching enormous amounts of video, and it predicts the next moment every 40 milliseconds or so.</p>

  <h2 id="how">How it works, in four steps</h2>
  <ol>
    <li><strong>A prompt sets the scene.</strong> Text (or, in Project Genie, a sketch image) describes the world and your character.</li>
    <li><strong>You act.</strong> Each key press is an action: move, turn, jump.</li>
    <li><strong>It predicts the next frame.</strong> Given everything it has generated so far plus your action, the model predicts what you'd see next. One frame at a time, in real time.</li>
    <li><strong>It remembers.</strong> It keeps roughly the last minute of the world in view, so a wall you painted or a door you passed is still there when you look back.</li>
  </ol>
  <p>That third step is the heart of every world model: <em>state + action → next state</em>. It's the same idea as the moving point and the trail ahead of it on <a href="/">our home page</a>. If that's new to you, start with <a href="/learn/what-is-a-world-model/">What is a world model?</a></p>

  <h2 id="timeline">From Genie 1 to Genie 4</h2>
  <ul>
    <li><strong>Early 2024, Genie 1.</strong> Learned to make playable 2D platformer games from unlabelled internet game videos. Its trick: it worked out what the "actions" were by itself, without anyone labelling the controls.</li>
    <li><strong>Dec 2024, Genie 2.</strong> Moved to 3D worlds generated from a single image, usually staying consistent for 10 to 20 seconds.</li>
    <li><strong>Aug 2025, Genie 3.</strong> Real time, from text, at 720p and around 24 fps, consistent for minutes instead of seconds. It also added "promptable world events": type "a storm rolls in" and the world changes while you're in it.</li>
    <li><strong>Jan 2026, Project Genie.</strong> Google opened Genie 3 to the public as an experimental Google Labs prototype, first for Google AI Ultra subscribers aged 18+ in the US, with each world lasting about 60 seconds. In May 2026 it added worlds built from Google Street View and widened access to AI Ultra subscribers in more countries.</li>
    <li><strong>Feb 2026, Waymo.</strong> Waymo built its own driving world model on top of Genie 3, to generate rare road situations for testing robotaxis.</li>
    <li><strong>Oct 2026, Genie 4.</strong> Adds sound generated with the world, including characters who talk back, and lets you steer a world with text in real time, with Gemini guiding the simulation. It started as a research preview for trusted testers.</li>
  </ul>

  <h2 id="limits">What it can't do (yet)</h2>
  <ul>
    <li><strong>Short memory.</strong> About a minute of visual memory, so worlds can drift over longer sessions.</li>
    <li><strong>Imperfect physics and control.</strong> Google itself says worlds may not always follow the prompt or real-world physics, and characters can be laggy or hard to control. Testers saw characters walk through walls.</li>
    <li><strong>Short sessions.</strong> Project Genie caps each world at around 60 seconds.</li>
    <li><strong>Hard things stay hard.</strong> Readable text in the world, several characters interacting, and exact real-world geography are still weak spots.</li>
  </ul>

  <h2 id="compare">Genie 3 vs video models vs game engines</h2>
  <table>
    <tr><th></th><th>Game engine</th><th>Video model (e.g. Veo, Sora)</th><th>Genie 3</th></tr>
    <tr><td><strong>Made of</strong></td><td>Hand-written rules and 3D assets</td><td>A neural network</td><td>A neural network</td></tr>
    <tr><td><strong>Interactive?</strong></td><td>Yes</td><td>No, it renders a fixed clip</td><td>Yes, every frame reacts to you</td></tr>
    <tr><td><strong>Any world from a sentence?</strong></td><td>No</td><td>Yes</td><td>Yes</td></tr>
    <tr><td><strong>Exact physics</strong></td><td>Yes</td><td>No</td><td>No, it's learned and approximate</td></tr>
  </table>
  <p>Being interactive is the line that matters. A video model shows you <em>a</em> future. A world model shows you <em>the</em> future that follows from what you do.</p>

  <h2 id="why">Why it matters</h2>
  <p>Robots and AI agents learn by trying things, and the real world is slow, expensive and sometimes dangerous to practise in. A model that can generate endless, varied worlds on demand is a training ground. Google DeepMind has already dropped its SIMA game-playing agent into Genie 3 worlds to pursue goals, and Waymo is using it for driving. That's why Google DeepMind presents Genie as a step toward AGI, and why the next event at <a href="/events/">World Models Stockholm</a> asks whether world models are the path there.</p>

  <h2 id="faq">Frequently asked questions</h2>
  {faq_html}
</div>
<aside class="toc" aria-label="On this page">
  
  <a href="#what">What it does</a><a href="#how">How it works</a><a href="#timeline">Genie 1 to Genie 4</a><a href="#limits">Limits</a><a href="#compare">vs video models</a><a href="#why">Why it matters</a><a href="#faq">FAQ</a>
</aside>
</div></section>
{CTA}'''
    schema = [
        {"@type": "Article", "headline": "Genie 3, explained simply", "description": "What Google DeepMind's Genie 3 world model is, how it generates playable worlds in real time, its limits, Project Genie access, and what Genie 4 adds.",
         "author": AUTHOR, "publisher": {"@id": f"{SITE}/#org"}, "datePublished": TODAY, "dateModified": TODAY, "mainEntityOfPage": f"{SITE}{path}", "image": f"{SITE}/assets/og-sky.jpg", "inLanguage": "en",
         "about": [{"@type": "Thing", "name": "Genie 3"}, {"@type": "Thing", "name": "World model"}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in GENIE_FAQ]},
        breadcrumb_ld(("/", "Home"), ("/learn/", "Learn"), (path, "Genie 3 explained")),
    ]
    page(path, title="Genie 3 explained: Google DeepMind's world model, simply | World Models Stockholm", active="learn", body=body, og_type="article",
         description="Genie 3 is Google DeepMind's world model that generates explorable 3D worlds from text in real time, at 720p and about 24 fps. How it works, its limits, how to try it (Project Genie) and what Genie 4 adds.",
         schema=schema)


STAGES = [
    ("Stage 1", "Seeing", "How networks learn to see.", [("CNN", "Convolutions from scratch"), ("AlexNet", "The 2012 breakthrough"), ("ResNet", "Going deep with skip connections")]),
    ("Stage 2", "Remembering and compressing", "Memory over time, and squeezing the world into a small code.", [("RNN / LSTM", "Memory across time steps"), ("VAE", "Compressing observations into a latent space"), ("Transformer / ViT", "Attention, for text and images")]),
    ("Stage 3", "Acting", "Agents that learn from reward.", [("DQN", "Learning to play Atari"), ("PPO", "Stable policy learning")]),
    ("Stage 4", "Dreaming", "The classic world models: learn a model, then plan or learn inside it.", [("World Models", "Ha & Schmidhuber: training in a dream"), ("PlaNet", "Planning in latent space"), ("Dreamer", "Learning behaviour from imagination"), ("MuZero", "Planning without knowing the rules"), ("TD-MPC2", "Scalable model-based control"), ("IRIS", "Transformers as world models")]),
    ("Stage 5", "Predicting meaning (JEPA)", "Yann LeCun's direction: predict representations, not pixels.", [("SimSiam / VICReg", "Self-supervised learning without collapse"), ("I-JEPA", "Joint-embedding prediction for images"), ("V-JEPA", "The same idea for video"), ("JEPA planning", "Using a JEPA world model to act")]),
    ("Stage 6", "Generating worlds", "From noise to playable worlds.", [("DDPM", "Diffusion models from scratch"), ("Mini Genie", "A tiny generative, playable world")]),
]


def course():
    n = 0
    blocks = []
    for code, name, blurb, mods in STAGES:
        items = []
        for t, d in mods:
            n += 1
            items.append(f'<li><span class="mono">{n:02d}</span><div><strong style="color:var(--text)">{html.escape(t)}</strong><small>{html.escape(d)}</small></div></li>')
        blocks.append(f'''<div class="card" style="padding:30px"><div class="mono c">{code}</div><h3>{html.escape(name)}</h3><p>{html.escape(blurb)}</p><ul class="rows" style="margin-top:10px">{"".join(items)}</ul></div>''')
    path = "/learn/world-models-from-scratch/"
    body = f'''<header class="sky"><div class="wrap">
  {crumbs(("/", "Home"), ("/learn/", "Learn"), (None, "Course"))}
  <h1>World models from scratch</h1>
  <p class="lead">A free course in 20 modules. It starts with a simple image classifier and ends with JEPA and a small playable Genie. Each module covers one idea and builds it in code.</p>
</div></header>

<section class="band"><div class="wrap">
  <div class="head"><div><h2>The 20 modules</h2></div></div>
  <div class="grid two">
    {"".join(blocks)}
  </div>
</div></section>
{CTA}'''
    schema = [
        {"@type": "Course", "name": "World models from scratch", "description": "A free 20-module learning path that builds world models in AI from scratch: from CNNs and VAEs to Dreamer, MuZero, JEPA and a mini Genie.",
         "provider": {"@id": f"{SITE}/#org"}, "url": f"{SITE}{path}", "isAccessibleForFree": True, "inLanguage": "en",
         "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "online", "courseWorkload": "PT20H"},
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "SEK", "category": "Free"}},
        breadcrumb_ld(("/", "Home"), ("/learn/", "Learn"), (path, "World models from scratch")),
    ]
    page(path, title="World models from scratch: a free 20-module course | World Models Stockholm", active="learn", body=body,
         description="A free learning path in 20 modules that builds world models from scratch: CNNs, VAEs, DQN, Dreamer, MuZero, JEPA, diffusion and a mini Genie. Explained simply, built in code.",
         schema=schema)


# ---------------------------------------------------------------- join
def join():
    body = f'''<header class="sky"><div class="wrap">
  {crumbs(("/", "Home"), (None, "Join"))}
  <h1>Join</h1>
  <p class="lead">There's no membership fee or form. Follow our calendar on Luma and you'll get the invite for every event.</p>
  <div class="btns" style="margin-top:28px"><a class="btn btn--primary" href="{LUMA_CAL}">Follow on Luma</a></div>
</div></header>

<section class="band"><div class="wrap">
  <div class="head"><div><h2>Want to help?</h2></div><p class="lead" style="max-width:440px">Email us at <a href="mailto:hello@worldmodelsstockholm.se">hello@worldmodelsstockholm.se</a>, or find us at the next event.</p></div>
  <div class="btns" style="margin:-8px 0 28px"><a class="btn btn--primary" href="mailto:hello@worldmodelsstockholm.se">Contact us</a></div>
  <div class="grid">
    <div class="card"><h3>Speak</h3><p>If you work on world models, in research or in a product, we'd like to hear from you for a future panel.</p></div>
    <div class="card" style="--c:var(--violet)"><h3>Host</h3><p>Have a room in Stockholm that fits 30 to 80 people? We're always looking for venues.</p></div>
    <div class="card" style="--c:var(--pink)"><h3>Sponsor</h3><p>Help cover food and drinks for an evening. Get in touch and we'll talk it through.</p></div>
    <div class="card"><h3>Write</h3><p>Write an explainer or a paper summary for the Learn section, under your own name.</p></div>
    <div class="card" style="--c:var(--violet)"><h3>Study</h3><p>Work through the free course with others, if there's interest in a study group.</p></div>
    <div class="card" style="--c:var(--pink)"><h3>Volunteer</h3><p>Help at the door, take photos, or write up the evening.</p></div>
  </div>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><h2>How we run things</h2></div></div>
  <ul class="rows">
    <li><span class="mono">01</span><div><strong style="color:var(--text)">Questions are welcome.</strong><small>You don't need a background in AI to come or to speak up.</small></div></li>
    <li><span class="mono">02</span><div><strong style="color:var(--text)">No pitches.</strong><small>Speakers talk about ideas and evidence, not their product.</small></div></li>
    <li><span class="mono">03</span><div><strong style="color:var(--text)">We write things down.</strong><small>After each event we post what was said and what to read.</small></div></li>
    <li><span class="mono">04</span><div><strong style="color:var(--text)">Be kind.</strong><small>Everyone should feel welcome. Harassment isn't tolerated.</small></div></li>
  </ul>
</div></section>'''
    page("/join/", title="Join | World Models Stockholm", active="join", body=body,
         description="Join World Models Stockholm for free: follow the Luma calendar to get every event first. Speak, host, partner, write or volunteer with Stockholm's world models community.",
         schema=[breadcrumb_ld(("/", "Home"), ("/join/", "Join"))])


def not_found():
    body = f'''<header class="sky" style="min-height:70vh;display:flex;align-items:center"><div class="wrap">
  <div class="mono c">404</div>
  <h1>Page not found</h1>
  <p class="lead">This page doesn't exist, or it has moved.</p>
  <div class="btns" style="margin-top:28px"><a class="btn btn--primary" href="/">Back to home</a><a class="btn btn--ghost" href="/events/">Events</a></div>
</div></header>'''
    page("/404", title="Page not found | World Models Stockholm", active=None, body=body, description="Page not found.")


def sitemap(paths):
    urls = "\n".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod></url>" for p in paths)
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')


if __name__ == "__main__":
    events_hub(); event_pages(); event_brain_page(); event2_page(); learn_hub(); article(); genie(); course(); join(); not_found()
    sitemap(["/", "/events/", EVENT1["path"], EVENT_BRAIN["path"], EVENT2["path"], "/learn/", "/learn/what-is-a-world-model/", "/learn/genie-3-explained/", "/learn/world-models-from-scratch/", "/join/"])
    print("built")
