"""Render the public portfolio from data/profile.json."""
import json
from collections import Counter
from html import escape
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent
profile = json.loads((ROOT / "data/profile.json").read_text(encoding="utf-8"))
CATEGORIES = {
    "development": "Development",
    "database": "Data & systems",
    "machine learning": "AI & ML",
    "finance": "Finance",
    "blockchain": "Blockchain",
}
FEATURES = {
    "fifi": ("finance", "FiFi", "Question", "Query plan", "SQL result"),
    "trajectory-monitoring": ("machine learning", "Trajectory Monitoring", "Agent trace", "Monitor", "Evaluation"),
}


def e(value):
    return escape(str(value), quote=True)


def category(project):
    if project["id"] in FEATURES:
        return FEATURES[project["id"]][0]
    return (project.get("category") or "development").lower()


def list_items(items):
    return "".join(f"<li>{e(item)}</li>" for item in items)


def project_details(project):
    urls = dict.fromkeys(filter(None, [project.get("url"), *project.get("urls", [])]))
    links = "".join(
        f'<a href="{e(url)}">{e(url.split("/")[2])} ↗</a>'
        for url in urls if url.startswith("https://") and len(url.split("/")) > 2
    )
    stack = " · ".join(project.get("technologies", []))
    tools = f'<p class="stack">{e(stack)}</p>' if stack else ""
    return f'{tools}<ul>{list_items(project["highlights"])}</ul><div class="project-links">{links}</div>'


def project_row(project):
    group = category(project)
    return f'''<details class="project-row" id="{e(project["id"])}" data-category="{e(group)}">
    <summary><span class="project-title">{e(project["title"])}</span>
    <span class="category">{e(CATEGORIES.get(group, group))}</span><span class="toggle" aria-hidden="true"></span></summary>
    <div class="project-details">{project_details(project)}</div></details>'''


def featured_project(project):
    _, title, *steps = FEATURES[project["id"]]
    diagram = "".join(f'<span>{e(step)}</span>' for step in steps)
    identifier = e(project["id"])
    return f'''<a class="feature feature-{identifier}" href="#{identifier}" data-feature-link>
      <span class="feature-title">{e(title)} <span aria-hidden="true">↘</span></span>
      <span class="workflow" aria-hidden="true">{diagram}</span>
      <span class="feature-copy">{e(project["highlights"][0])}</span>
    </a>'''


def work_entry(job):
    return f'''<article class="role"><div><p class="dates">{e(job["start"])} — {e(job["end"])}</p>
    <h3>{e(job["company"])}</h3><p>{e(job["title"])}</p></div>
    <ul>{list_items(job["highlights"])}</ul></article>'''


identity = profile["identity"]
education = profile["education"][0]
links = identity["links"]
projects = profile["projects"]
counts = Counter(category(p) for p in projects)
filters = "".join(
    f'<button type="button" data-filter="{e(group)}" aria-pressed="false">{e(label)} <span>{counts[group]}</span></button>'
    for group, label in CATEGORIES.items() if counts[group]
)
featured = "".join(featured_project(p) for p in projects if p["id"] in FEATURES)
rows = "".join(map(project_row, projects))
experience = "".join(map(work_entry, profile["experience"]))
name = e(identity["name"])
first_name, _, last_name = identity["name"].partition(" ")
def versioned_asset(filename):
    checksum = sha256((ROOT / filename).read_bytes()).hexdigest()[:12]
    return f"{filename}?v={checksum}"


page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{e(profile["summary"])}">
<title>{name} | Software Engineer</title>
<link rel="stylesheet" href="{versioned_asset("portfolio.css")}">
<script src="{versioned_asset("portfolio.js")}" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav"><a class="brand" href="#world">{name}</a><nav aria-label="Portfolio">
<a href="#projects">Projects</a><a href="#work">Experience</a><a href="{e(links["linkedin"])}">Contact ↗</a>
</nav></header>
<main id="main">
<section class="hero" id="world" aria-labelledby="name">
<div class="hero-copy"><p class="stack">Software engineer · IIT Jodhpur</p>
<h1 id="name">{e(first_name)} {e(last_name)}</h1>
<p class="lead">Backend systems, distributed financial platforms, and AI engineering.</p></div>
<div class="viewport" aria-label="Portfolio world map">
<div class="map-world">
<div class="water" aria-hidden="true"></div>
<div class="island" aria-hidden="true"></div>
<div class="road road-a" aria-hidden="true"></div><div class="road road-b" aria-hidden="true"></div>
<div class="pinewoods" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>
<div class="rocks" aria-hidden="true"><i></i><i></i><i></i></div>
<a class="landmark observatory" href="#projects" data-scene="projects">
<span class="structure" aria-hidden="true"><i></i><b></b></span><strong>Projects</strong><small>{len(projects)} to explore</small>
</a>
<a class="landmark workshop" href="#work" data-scene="work">
<span class="structure" aria-hidden="true"><i></i><b></b></span><strong>Experience</strong>
</a>
<a class="landmark campus" href="#education" data-scene="education">
<span class="structure" aria-hidden="true"><i></i><b></b></span><strong>Education</strong>
</a>
</div>
</div>
</section>
<section id="projects" aria-labelledby="projects-title">
<a class="map-back" href="#world">↖ World map</a><div class="section-heading"><h2 id="projects-title">Projects</h2><p id="project-count" aria-live="polite">{len(projects)} projects</p></div>
<div class="features">{featured}</div>
<div id="filters" class="filters" role="group" aria-label="Filter projects" hidden>
<button type="button" data-filter="all" aria-pressed="true">All <span>{len(projects)}</span></button>{filters}</div>
<div class="project-index">{rows}</div>
</section>
<section id="work"><a class="map-back" href="#world">↖ World map</a><div class="section-heading"><h2>Experience</h2></div><div class="timeline">{experience}</div></section>
<section id="education"><a class="map-back" href="#world">↖ World map</a><div class="section-heading"><h2>Education</h2></div><h3>{e(education["institution"])}</h3>
<p>{e(education["degree"])} {e(education["field"])} · {e(education["startYear"])}–{e(education["endYear"])}</p></section>
</main>
<footer><span>{name}</span><a href="{e(links["linkedin"])}">LinkedIn ↗</a><a href="{e(links["github"])}">GitHub ↗</a></footer>
</body></html>
'''
(ROOT / "index.html").write_text(page, encoding="utf-8")
