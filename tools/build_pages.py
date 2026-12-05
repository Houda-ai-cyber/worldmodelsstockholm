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
GITHUB = "https://github.com/Houda-ai-cyber"
TODAY = "2026-12-05"

ORG = {"@type": "Organization", "@id": f"{SITE}/#org", "name": "World Models Stockholm", "url": f"{SITE}/"}
AUTHOR = {"@type": "Person", "name": "Houda Abouelhouda", "jobTitle": "Founder, World Models Stockholm", "sameAs": [GITHUB]}


def nav(active):
    def a(href, label, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    return f'''<nav class="nav" aria-label="Main"><div class="wrap">
  <a class="brand" href="/"><img src="/assets/mark-112.webp" alt="" width="30" height="30"><span>World Models Stockholm</span></a>
  <div class="nav__links">{a("/events/", "Events", "events")}{a("/learn/", "Learn", "learn")}{a("/join/", "Join", "join")}</div>
  <a class="nav__cta" href="{LUMA_EVENT}">Join #1 →</a>
</div></nav>'''


FOOTER = f'''<footer><div class="wrap">
  <span>© 2026 World Models Stockholm</span>
  <span><a href="/events/">Events</a> · <a href="/learn/">Learn</a> · <a href="/join/">Join</a> · <a href="{LUMA_CAL}">Luma</a> · <a href="{GITHUB}">GitHub</a></span>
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
<meta name="theme-color" content="#05060d">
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
<link rel="preload" href="/fonts/space-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">{ld}</script>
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
  <div><h2>Be in the room <span class="grad">early</span></h2><p>Follow the calendar and you'll get every World Models Stockholm invite first.</p></div>
  <div class="btns"><a class="btn btn--primary" href="{LUMA_CAL}">Follow on Luma →</a><a class="btn btn--ghost" href="/join/">Ways to join</a></div>
</div></div></section>'''

# ---------------------------------------------------------------- events
EVENT1 = {
    "path": "/events/1-path-to-agi/",
    "num": 1,
    "name": "World Models: Path to AGI?",
    "date": "Fri 18 Dec 2026 · 18:00–20:00",
    "start": "2026-12-18T18:00:00+01:00",
    "end": "2026-12-18T20:00:00+01:00",
    "venue": "Underverket Coworking, Surbrunnsgatan 10, Stockholm",
    "summary": "Three perspectives on world models (research, data and building), then an open debate: are world models the missing piece for AGI, or a detour?",
}


def event_ld(e):
    return {"@type": "Event", "name": f"World Models Stockholm #{e['num']}: {e['name']}", "startDate": e["start"], "endDate": e["end"],
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "eventStatus": "https://schema.org/EventScheduled",
            "location": {"@type": "Place", "name": "Underverket Coworking", "address": {"@type": "PostalAddress", "streetAddress": "Surbrunnsgatan 10", "postalCode": "113 48", "addressLocality": "Stockholm", "addressCountry": "SE"}},
            "image": [f"{SITE}/assets/event-cover.jpg"], "description": e["summary"], "organizer": {"@id": f"{SITE}/#org"},
            "offers": {"@type": "Offer", "url": LUMA_EVENT, "price": "0", "priceCurrency": "SEK", "availability": "https://schema.org/InStock", "validFrom": "2026-11-25T00:00:00+01:00"},
            "url": f"{SITE}{e['path']}"}


def events_hub():
    e = EVENT1
    body = f'''<header class="sky"><div class="wrap">
  {crumbs(("/", "Home"), (None, "Events"))}
  <h1>Events, <span class="grad">numbered</span></h1>
  <p class="lead">One evening a month in Stockholm: short panels, an open debate and an afterwork. Every event gets a page here, and after it happens that page becomes its archive: recap, slides and readings.</p>
</div></header>

<section class="band"><div class="wrap">
  <div class="head"><div><div class="mono c">Upcoming</div><h2>Next up</h2></div></div>
  <a class="event" href="{e['path']}">
    <img src="/assets/event-cover.jpg" alt="World Models: Path to AGI? event cover" width="1080" height="1080" loading="lazy">
    <div class="event__body">
      <div><span class="tag live">#{e['num']} · Registration open</span></div>
      <div class="mono c">{e['date']}</div>
      <h3>{e['name']}</h3>
      <p>{e['summary']}</p>
      <p style="color:var(--muted)">◎ {e['venue']}</p>
      <div class="btns"><span class="btn btn--primary">See the event →</span></div>
    </div>
  </a>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><div class="mono c">Archive</div><h2>Past events</h2></div></div>
  <div class="empty"><b>The archive starts on 18 December.</b>After every event, its page gets a written recap, the key takeaways from the debate, the panel's slides and reading list, and from 2027, recordings. So if you miss one, you can still learn from it.</div>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><div class="mono c">Format</div><h2>What every event looks like</h2></div></div>
  <div class="grid">
    <div class="card"><div class="mono">18:00</div><h3>Arrive</h3><p>Drinks and introductions. Name tags say what you're working on.</p></div>
    <div class="card" style="--c:var(--violet)"><div class="mono">18:15</div><h3>Panel</h3><p>Three short perspectives: research, data and building. No product pitches.</p></div>
    <div class="card" style="--c:var(--pink)"><div class="mono">18:45</div><h3>Debate</h3><p>One big question, and the whole room argues it. Then an afterwork.</p></div>
  </div>
</div></section>
{CTA}'''
    page("/events/", title="Events | World Models Stockholm", active="events", body=body,
         description="World Models Stockholm events: monthly, numbered evenings in Stockholm with expert panels and open debates on world models in AI. Upcoming events and the full archive.",
         schema=[event_ld(e), breadcrumb_ld(("/", "Home"), ("/events/", "Events"))])


def event_pages():
    e = EVENT1
    body = f'''<header class="sky"><div class="wrap">
  {crumbs(("/", "Home"), ("/events/", "Events"), (None, f"#{e['num']}"))}
  <h1>#{e['num']} · World Models: <span class="grad">Path to AGI?</span></h1>
  <p class="lead">{e['summary']}</p>
  <div class="btns" style="margin-top:28px"><a class="btn btn--primary" href="{LUMA_EVENT}">Request to join on Luma →</a><a class="btn btn--ghost" href="#read">Read before you come</a></div>
</div></header>

<section class="band"><div class="wrap">
  <article class="event">
    <img src="/assets/event-cover.jpg" alt="World Models: Path to AGI? event cover" width="1080" height="1080">
    <div class="event__body">
      <div class="mono c">{e['date']}</div>
      <h3>The first gathering of World Models Stockholm</h3>
      <p>◎ {e['venue']}</p>
      <ul class="rows">
        <li><span class="mono">18:00</span>Doors open, grab a drink</li>
        <li><span class="mono">18:15</span>Panel: three perspectives on world models</li>
        <li><span class="mono">18:45</span>Open debate: the missing piece for AGI, or a detour?</li>
        <li><span class="mono">19:15</span>Afterwork and mingling</li>
      </ul>
      <p style="color:var(--muted);font-size:14px">Free. Guests are approved because spots are limited.</p>
    </div>
  </article>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><div class="mono c">The panel</div><h2>Three perspectives</h2></div><p class="lead" style="max-width:420px">Panelists will be announced in the final week before the event.</p></div>
  <div class="grid">
    <div class="card"><div class="mono">01 · Research</div><h3>How machines represent the world</h3><p>An academic view on what's genuinely new, and what's an old AI idea coming back.</p></div>
    <div class="card" style="--c:var(--violet)"><div class="mono">02 · Data</div><h3>What world models learn from</h3><p>The real-world video and sensor data every world model is trained on.</p></div>
    <div class="card" style="--c:var(--pink)"><div class="mono">03 · Building</div><h3>Putting world models to work</h3><p>What it takes to build them, and where they're heading next.</p></div>
  </div>
</div></section>

<section class="band" id="read"><div class="wrap">
  <div class="head"><div><div class="mono c">Pre-reading</div><h2>Read before you come</h2></div><p class="lead" style="max-width:420px">Optional, but you'll get more out of the debate. Start with our plain-English explainer.</p></div>
  <div class="grid">
    <a class="card feature" href="/learn/what-is-a-world-model/"><span class="tag live">10 min</span><h3>What is a world model? Explained simply</h3><p>Our own primer: what they are, how they work, and why people think they lead to AGI.</p><span class="more">Read →</span></a>
    <a class="card" href="https://openreview.net/forum?id=BZ5a1r-kVsf" style="--c:var(--violet)"><span class="tag">Position paper · 2022</span><h3>A Path Towards Autonomous Machine Intelligence</h3><p>Yann LeCun's case for world models and JEPA as the road to human-level AI.</p><span class="more">Open →</span></a>
    <a class="card" href="https://deepmind.google/discover/blog/genie-3-a-new-frontier-for-world-models/" style="--c:var(--pink)"><span class="tag">Google DeepMind · 2025</span><h3>Genie 3: a new frontier for world models</h3><p>A model that generates explorable 3D worlds in real time from a text prompt.</p><span class="more">Open →</span></a>
  </div>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><div class="mono c">After the event</div><h2>Recap</h2></div></div>
  <div class="empty"><b>Coming after 18 December.</b>This is where the recap will live: the main arguments from the debate, the panel's key points, slides and links, and photos.</div>
</div></section>
{CTA}'''
    page(e["path"], title=f"#{e['num']} World Models: Path to AGI? | Fri 18 Dec 2026, Stockholm", active="events", body=body,
         description=f"World Models Stockholm #{e['num']}: a panel and open debate on whether world models are the path to AGI. Fri 18 Dec 2026, 18:00, Underverket Coworking, Stockholm. Free, register on Luma.",
         og_image="/assets/event-cover.jpg",
         schema=[event_ld(e), breadcrumb_ld(("/", "Home"), ("/events/", "Events"), (e["path"], f"#{e['num']} {e['name']}"))])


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
        f'<li><span class="mono">{y}</span><div>{f"<a href=\"{u}\" style=\"color:var(--text)\">{html.escape(t)}</a>" if u else html.escape(t)} <small>{html.escape(a)} · {html.escape(n)}</small></div></li>'
        for y, t, a, u, n in PAPERS)
    body = f'''<header class="sky"><div class="wrap">
  {crumbs(("/", "Home"), (None, "Learn"))}
  <h1>Learn world models, <span class="grad">from zero</span></h1>
  <p class="lead">Plain-English explainers, a free course that builds world models from scratch, and the papers that matter. Written by the community, for anyone curious. No PhD needed.</p>
</div></header>

<section class="band"><div class="wrap">
  <div class="head"><div><div class="mono c">Start here</div><h2>Two ways in</h2></div></div>
  <div class="grid two">
    <a class="card feature" href="/learn/what-is-a-world-model/"><span class="tag live">Explainer · 10 min</span><h3>What is a world model? Explained simply</h3><p>What world models are, how they work, how they differ from ChatGPT-style language models, and why some of AI's biggest names think they lead to AGI.</p><span class="more">Read the explainer →</span></a>
    <a class="card feature" href="/learn/world-models-from-scratch/" style="--c:var(--violet)"><span class="tag live">Course · 20 modules</span><h3>World models from scratch</h3><p>A learning path from your first neural network to JEPA and a mini Genie. One idea per module, each one built in code.</p><span class="more">See the course →</span></a>
  </div>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><div class="mono c">Coming next</div><h2>On the writing desk</h2></div><p class="lead" style="max-width:420px">New explainers land here regularly. Follow the calendar to hear when they're out.</p></div>
  <div class="grid">
    <div class="card"><span class="tag soon">Soon</span><h3>World models vs LLMs</h3><p>Next word vs next moment: what each can and can't do.</p></div>
    <div class="card" style="--c:var(--violet)"><span class="tag soon">Soon</span><h3>Genie 3, explained</h3><p>How Google DeepMind generates playable worlds in real time.</p></div>
    <div class="card" style="--c:var(--pink)"><span class="tag soon">Soon</span><h3>JEPA, explained</h3><p>Yann LeCun's bet: why predict meaning instead of pixels.</p></div>
    <div class="card"><span class="tag soon">Soon</span><h3>Who's building world models</h3><p>The labs and startups, from DeepMind and NVIDIA to Stockholm.</p></div>
    <div class="card" style="--c:var(--violet)"><span class="tag soon">Soon</span><h3>Paper of the month</h3><p>One paper, read together, discussed at the next event.</p></div>
    <div class="card" style="--c:var(--pink)"><span class="tag soon">Soon</span><h3>Event recaps</h3><p>What we learned at each event, in the <a href="/events/" style="color:var(--cyan)">archive</a>.</p></div>
  </div>
</div></section>

<section class="band" id="papers"><div class="wrap">
  <div class="head"><div><div class="mono c">Reading list</div><h2>The papers that shaped the field</h2></div></div>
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
  <h1>What is a world model? <span class="grad">Explained simply</span></h1>
  <p class="lead">The idea behind self-learning robots, AI-generated games and Yann LeCun's road to AGI, without the jargon.</p>
  <div class="byline"><img src="/assets/mark-112.webp" alt="" width="36" height="36"><span>By Houda Abouelhouda · World Models Stockholm · Updated 5 Dec 2026 · 10 min read</span></div>
</div></header>

<section class="band"><div class="wrap article">
<div class="prose">
  <div class="answer"><span class="mono c">The short answer</span>A <strong>world model</strong> is an AI system that learns an internal picture of how the world works, so it can <strong>predict what will happen next</strong> and <strong>plan by imagining</strong> the results of its actions before it takes them. Language models predict the next word. World models predict the next moment.</div>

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
  <p>They aren't rivals so much as different halves of intelligence. Many researchers expect future systems to combine both.</p>

  <h2 id="history">A short history in six milestones</h2>
  <ul>
    <li><strong>2018, World Models (Ha &amp; Schmidhuber).</strong> An agent learns a model of a racing game, then trains entirely inside its own "dream" and still drives well in the real game.</li>
    <li><strong>2019, MuZero (DeepMind).</strong> Masters Go, chess, shogi and Atari without being told the rules, by learning the model it plans with.</li>
    <li><strong>2019 to 2023, Dreamer.</strong> Agents that learn behaviour from imagined experience. DreamerV3 collected diamonds in Minecraft from scratch.</li>
    <li><strong>2022, JEPA (Yann LeCun).</strong> A proposal to predict in an abstract representation space instead of pixel by pixel, followed by I-JEPA for images and V-JEPA for video.</li>
    <li><strong>2025, Genie 3 (Google DeepMind).</strong> Generates explorable 3D worlds in real time from a text prompt.</li>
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
  <div class="mono" style="margin-bottom:10px">On this page</div>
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
  <h1>World models <span class="grad">from scratch</span></h1>
  <p class="lead">A free learning path in 20 modules, from your first neural network to JEPA and a playable mini Genie. Each module is one idea, explained simply and built in code.</p>
  <div class="btns" style="margin-top:28px"><a class="btn btn--primary" href="{GITHUB}">Follow the code on GitHub →</a><a class="btn btn--ghost" href="/learn/what-is-a-world-model/">New to world models? Start here</a></div>
</div></header>

<section class="band"><div class="wrap">
  <div class="grid">
    <div class="card"><div class="mono">Who it's for</div><h3>Curious builders</h3><p>Engineers, students and researchers who know a little Python and want to really understand world models.</p></div>
    <div class="card" style="--c:var(--violet)"><div class="mono">How it works</div><h3>Learn in public</h3><p>Houda is building every module from scratch and publishing the code and notes along the way. Modules unlock as they’re written.</p></div>
    <div class="card" style="--c:var(--pink)"><div class="mono">Together</div><h3>Study groups</h3><p>From 2027 we plan to run study sessions alongside the events, one stage at a time.</p></div>
  </div>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><div class="mono c">Syllabus</div><h2>Six stages, twenty modules</h2></div></div>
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
  <h1>Join the <span class="grad">community</span></h1>
  <p class="lead">Membership is free. Follow our Luma calendar and you're in: you'll get every event invite first, before it's shared anywhere else.</p>
  <div class="btns" style="margin-top:28px"><a class="btn btn--primary" href="{LUMA_CAL}">Become a member on Luma →</a><a class="btn btn--ghost" href="{LUMA_EVENT}">Join event #1</a></div>
</div></header>

<section class="band"><div class="wrap">
  <div class="head"><div><div class="mono c">Get involved</div><h2>More ways to be part of it</h2></div><p class="lead" style="max-width:440px">To get in touch, use the Contact button on our Luma calendar, or talk to us at the next event.</p></div>
  <div class="grid">
    <div class="card"><div class="mono">Speak</div><h3>Take the stage</h3><p>Working on world models in research, data or a product? We're looking for panelists and short talks for upcoming events.</p></div>
    <div class="card" style="--c:var(--violet)"><div class="mono">Host</div><h3>Lend us a room</h3><p>Have a space in Stockholm for 30 to 80 people? Host an evening and put your team in front of the community.</p></div>
    <div class="card" style="--c:var(--pink)"><div class="mono">Partner</div><h3>Back an event</h3><p>One partner per event, a short intro on stage and a seat at the debate. Ideal for labs, startups and investors in the space.</p></div>
    <div class="card"><div class="mono">Write</div><h3>Explain an idea</h3><p>Write a plain-English explainer or a paper summary for our Learn section, with your name on it.</p></div>
    <div class="card" style="--c:var(--violet)"><div class="mono">Study</div><h3>Learn together</h3><p>Join study groups around our free course, World models from scratch, starting in 2027.</p></div>
    <div class="card" style="--c:var(--pink)"><div class="mono">Help</div><h3>Volunteer</h3><p>Help run the door, record a session, or write the recap. Great way to meet everyone.</p></div>
  </div>
</div></section>

<section class="band"><div class="wrap">
  <div class="head"><div><div class="mono c">Our principles</div><h2>What kind of room this is</h2></div></div>
  <ul class="rows">
    <li><span class="mono">01</span><div><strong style="color:var(--text)">Curious over credentialed.</strong><small>No PhD needed. Good questions are as welcome as good answers.</small></div></li>
    <li><span class="mono">02</span><div><strong style="color:var(--text)">Debate, not pitches.</strong><small>Speakers share ideas and evidence, not sales decks.</small></div></li>
    <li><span class="mono">03</span><div><strong style="color:var(--text)">Learn in public.</strong><small>Every event leaves something behind: a recap, readings, code.</small></div></li>
    <li><span class="mono">04</span><div><strong style="color:var(--text)">Kind and open.</strong><small>Everyone should feel welcome. Harassment of any kind isn't tolerated.</small></div></li>
  </ul>
</div></section>'''
    page("/join/", title="Join | World Models Stockholm", active="join", body=body,
         description="Join World Models Stockholm for free: follow the Luma calendar to get every event first. Speak, host, partner, write or volunteer with Stockholm's world models community.",
         schema=[breadcrumb_ld(("/", "Home"), ("/join/", "Join"))])


def not_found():
    body = f'''<header class="sky" style="min-height:70vh;display:flex;align-items:center"><div class="wrap">
  <div class="mono c">404</div>
  <h1>This world <span class="grad">wasn't predicted</span></h1>
  <p class="lead">The page you're looking for doesn't exist, or it moved.</p>
  <div class="btns" style="margin-top:28px"><a class="btn btn--primary" href="/">Back to home →</a><a class="btn btn--ghost" href="/events/">See events</a></div>
</div></header>'''
    page("/404", title="Page not found | World Models Stockholm", active=None, body=body, description="Page not found.")


def sitemap(paths):
    urls = "\n".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod></url>" for p in paths)
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')


if __name__ == "__main__":
    events_hub(); event_pages(); learn_hub(); article(); course(); join(); not_found()
    sitemap(["/", "/events/", EVENT1["path"], "/learn/", "/learn/what-is-a-world-model/", "/learn/world-models-from-scratch/", "/join/"])
    print("built")
