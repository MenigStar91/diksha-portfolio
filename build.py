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


def archive_entry(entry, *, dated=False):
    title = f'<h4>{e(entry["title"].rstrip(" :"))}</h4>' if entry.get("title") else ""
    details = entry["details"]
    date = f'<p class="dates">{e(details[0])}</p>' if dated else ""
    items = details[1:] if dated else details
    return f'<article class="archive-entry">{title}{date}<ul>{list_items(items)}</ul></article>'


def archive_group(label, entries, *, dated=False):
    content = "".join(archive_entry(entry, dated=dated) for entry in entries)
    return f'<details class="archive-group"><summary>{e(label)}</summary><div>{content}</div></details>'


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
archive = profile["archive"]
early_experience = archive_group("Earlier internships & open source", archive["Experience"], dated=True)
leadership = archive_group("Campus leadership & activities", archive["Position of Responsibilities"])
school = archive_group("Earlier education", archive["Education"], dated=True)
coursework = list_items(education["coursework"])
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
<a href="#work">Experience</a><a href="#projects">Projects</a><a href="#education">Education</a><a href="{e(links["linkedin"])}">Contact ↗</a>
</nav></header>
<main id="main">
<section class="hero" id="world" aria-labelledby="name">
<div class="hero-field" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
<div class="hero-copy"><p class="stack">Software Engineer · Backend &amp; Distributed Systems</p>
<h1 id="name">{e(first_name)} {e(last_name)}</h1>
<p class="stack">IIT Jodhpur · CSE</p>
<p class="lead">I build distributed financial systems and backend tools, and experiment with applied AI.</p></div>
<div class="actions"><a class="primary" href="#work">View experience <span aria-hidden="true">↓</span></a>
<a href="{e(links["github"])}">GitHub ↗</a></div>
</section>
<div class="journey">
<aside class="chapter-rail">
<nav aria-label="Portfolio chapters">
<a href="#work">Experience</a>
<a href="#projects">Projects</a>
<a href="#education">Education</a>
</nav>
</aside>
<div class="chapters">
<section id="work"><div class="section-heading"><h2>Experience</h2></div><div class="timeline">{experience}</div>{early_experience}</section>
<section id="projects" aria-labelledby="projects-title">
<div class="section-heading"><h2 id="projects-title">Projects</h2><p id="project-count" aria-live="polite">{len(projects)} projects</p></div>
<div class="features">{featured}</div>
<div id="filters" class="filters" role="group" aria-label="Filter projects" hidden>
<button type="button" data-filter="all" aria-pressed="true">All <span>{len(projects)}</span></button>{filters}</div>
<div class="project-index">{rows}</div>
</section>
<section id="education"><div class="section-heading"><h2>Education</h2></div><h3>{e(education["institution"])}</h3>
<p>{e(education["degree"])} {e(education["field"])} · {e(education["startYear"])}–{e(education["endYear"])}</p>
<p>Minor in {e(education["minor"])}</p>
<h3 class="coursework-title">Selected coursework</h3><ul>{coursework}</ul>
{leadership}{school}</section>
</div>
</div>
</main>
<dialog class="project-dialog" aria-labelledby="project-dialog-title">
<form method="dialog"><button class="dialog-close" autofocus aria-label="Close project">Close ×</button></form>
<h2 id="project-dialog-title"></h2><div class="dialog-content"></div>
</dialog>
<footer><span>{name}</span><a href="{e(links["linkedin"])}">LinkedIn ↗</a><a href="{e(links["github"])}">GitHub ↗</a></footer>
</body></html>
'''
(ROOT / "index.html").write_text(page, encoding="utf-8")
