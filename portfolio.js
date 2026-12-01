const filters = document.querySelector("#filters");
const buttons = [...filters.querySelectorAll("button")];
const projects = [...document.querySelectorAll(".project-row")];
const counter = document.querySelector("#project-count");
const motion = window.matchMedia("(prefers-reduced-motion: no-preference)");

function filterProjects(group) {
  let shown = 0;
  for (const project of projects) {
    project.hidden = group !== "all" && project.dataset.category !== group;
    if (!project.hidden) shown += 1;
  }
  for (const button of buttons) {
    button.setAttribute("aria-pressed", String(button.dataset.filter === group));
  }
  counter.textContent = `${shown} of ${projects.length} projects`;
  if (motion.matches && document.querySelector(".project-index").animate) {
    document.querySelector(".project-index").animate(
      [{ opacity: 0.72, transform: "translateY(5px)" }, { opacity: 1, transform: "none" }],
      { duration: 200, easing: "ease-out" },
    );
  }
}

filters.hidden = false;
filters.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-filter]");
  if (button) filterProjects(button.dataset.filter);
});

function openLinkedProject() {
  const project = projects.find((entry) => `#${entry.id}` === window.location.hash);
  if (!project) return;
  if (project.hidden) filterProjects("all");
  project.open = true;
  project.scrollIntoView();
}

window.addEventListener("hashchange", openLinkedProject);
if (window.location.hash) openLinkedProject();

const dialog = document.querySelector(".project-dialog");
let preview;
let zoom;

for (const link of document.querySelectorAll("[data-feature-link]")) {
  link.addEventListener("click", (event) => {
    if (!dialog.showModal || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const project = document.getElementById(link.hash.slice(1));
    if (!project) return;
    event.preventDefault();
    preview = link;
    const origin = link.getBoundingClientRect();
    dialog.querySelector("h2").textContent = project.querySelector(".project-title").textContent;
    dialog.querySelector(".dialog-content").replaceChildren(project.querySelector(".project-details").cloneNode(true));
    dialog.showModal();
    if (!motion.matches || !dialog.animate) return;
    const destination = dialog.getBoundingClientRect();
    const x = origin.left + origin.width / 2 - destination.left - destination.width / 2;
    const y = origin.top + origin.height / 2 - destination.top - destination.height / 2;
    const scale = Math.min(origin.width / destination.width, origin.height / destination.height, 0.95);
    zoom = dialog.animate(
      [{ transform: `translate(${x}px,${y}px) scale(${scale})`, opacity: 0.55 },
       { transform: "none", opacity: 1 }],
      { duration: 340, easing: "cubic-bezier(.2,.75,.25,1)" },
    );
  });
}
dialog.addEventListener("close", () => {
  zoom?.cancel();
  preview?.focus({ preventScroll: true });
});

const chapterLinks = [...document.querySelectorAll(".chapter-rail a")];
const chapterSections = chapterLinks.map((link) => document.getElementById(link.hash.slice(1)));

const hero = document.querySelector(".hero");
function highlightChapter() {
  if (motion.matches) {
    const { top, height } = hero.getBoundingClientRect();
    const progress = Math.max(0, Math.min(1, -top / height));
    hero.style.setProperty("--scene-progress", progress);
  }
  const readingLine = window.innerHeight * 0.38;
  let active = chapterSections[0];
  for (const section of chapterSections) {
    if (section.getBoundingClientRect().top <= readingLine) active = section;
  }
  for (const link of chapterLinks) {
    if (link.hash === `#${active.id}`) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  }
}

let chapterFrame = 0;
function scheduleChapterHighlight() {
  if (chapterFrame) return;
  chapterFrame = requestAnimationFrame(() => {
    chapterFrame = 0;
    highlightChapter();
  });
}
window.addEventListener("scroll", scheduleChapterHighlight, { passive: true });
window.addEventListener("resize", scheduleChapterHighlight);
highlightChapter();
