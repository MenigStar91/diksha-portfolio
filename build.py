"""Render the static portfolio from data/profile.json."""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
profile = json.loads((ROOT / "data/profile.json").read_text())

def e(value):
    return escape(str(value), quote=True)

def list_items(items):
    return "".join(f"<li>{e(item)}</li>" for item in items)

def project_card(project):
    title = e(project["title"])
    url = project.get("url") or next(iter(project.get("urls", [])), None)
    link = f'<a href="{e(url)}">View project ↗</a>' if url and url.startswith("https://") else ""
    stack = " · ".join(project.get("technologies", []))
    return f'<article class="card"><h3>{title}</h3><p class="stack">{e(stack)}</p><ul>{list_items(project["highlights"])}</ul>{link}</article>'

def work_entry(job):
    return f'''<article class="role"><div><h3>{e(job["company"])}</h3>
    <p class="stack">{e(job["title"])}</p><p class="dates">{e(job["start"])} — {e(job["end"])}</p></div>
    <ul>{list_items(job["highlights"])}</ul></article>'''

identity = profile["identity"]
education = profile["education"][0]
links = identity["links"]
featured = "".join(project_card(p) for p in profile["projects"] if p["featured"])
archive = "".join(project_card(p) for p in profile["projects"] if not p["featured"])
experience = "".join(map(work_entry, profile["experience"]))
name = e(identity["name"])
page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{e(profile["summary"])}">
<title>{name} | Software Engineer</title>
<link rel="stylesheet" href="portfolio.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav"><a class="brand" href="#main">{name}</a><nav aria-label="Portfolio">
<a href="#work">Experience</a><a href="#projects">Projects</a><a href="{e(links["linkedin"])}">Contact ↗</a>
</nav></header>
<main id="main">
<section class="hero" aria-labelledby="name">
<div class="hero-copy"><p class="stack">Software engineer · IIT Jodhpur</p><h1 id="name">{name}</h1>
<p class="lead">Backend systems, distributed financial platforms, and AI engineering.</p>
<div class="actions"><a class="primary" href="#projects">Explore projects ↓</a><a href="{e(links["github"])}">GitHub ↗</a></div></div>
<div class="hero-art" aria-hidden="true"><span></span><span></span><span></span><span></span><b></b></div>
</section>
<section id="work"><h2>Experience</h2><div class="timeline">{experience}</div></section>
<section id="projects"><h2>Selected projects</h2><div class="grid">{featured}</div>
<details><summary>Explore the project archive</summary><div class="grid">{archive}</div></details></section>
<section id="education"><h2>Education</h2><h3>{e(education["institution"])}</h3>
<p>{e(education["degree"])} {e(education["field"])} · {e(education["startYear"])}–{e(education["endYear"])}</p></section>
</main>
<footer><span>{name}</span><a href="{e(links["linkedin"])}">LinkedIn ↗</a><a href="{e(links["github"])}">GitHub ↗</a></footer>
</body></html>
'''
(ROOT / "index.html").write_text(page)
