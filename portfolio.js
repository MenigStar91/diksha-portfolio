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
document.querySelectorAll("[data-feature-link]").forEach((link) => {
  link.addEventListener("click", () => {
    const project = document.getElementById(link.hash.slice(1));
    if (!project) return;
    if (project.hidden) filterProjects("all");
    project.open = true;
    project.querySelector("summary").focus({ preventScroll: true });
  });
});
if (window.location.hash) openLinkedProject();

const viewport = document.querySelector(".viewport");
const landmarks = [...document.querySelectorAll("[data-scene]")];
let cameraTimer;

function enterScene(landmark) {
  const position = viewport.getBoundingClientRect();
  const target = landmark.getBoundingClientRect();
  const x = 100 * (target.left + target.width / 2 - position.left) / position.width;
  const y = 100 * (target.top + target.height / 2 - position.top) / position.height;
  viewport.style.setProperty("--focus-x", `${x}%`);
  viewport.style.setProperty("--focus-y", `${y}%`);
  viewport.classList.add("is-zooming");

  cameraTimer = window.setTimeout(() => {
    const destination = document.getElementById(landmark.dataset.scene);
    history.pushState(null, "", landmark.hash);
    destination.scrollIntoView({ behavior: "instant" });
    const heading = destination.querySelector("h2");
    heading.tabIndex = -1;
    heading.focus({ preventScroll: true });
    viewport.classList.add("is-resetting");
    viewport.classList.remove("is-zooming");
    window.requestAnimationFrame(() => window.requestAnimationFrame(() => {
      viewport.classList.remove("is-resetting");
    }));
    cameraTimer = undefined;
  }, 625);
}

for (const landmark of landmarks) {
  landmark.addEventListener("click", (event) => {
    if (!motion.matches || event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (cameraTimer === undefined) enterScene(landmark);
  });
}
window.addEventListener("hashchange", () => {
  if (cameraTimer === undefined) return;
  window.clearTimeout(cameraTimer);
  viewport.classList.remove("is-zooming");
  cameraTimer = undefined;
});

document.querySelectorAll(".map-back").forEach((link) => {
  link.addEventListener("click", (event) => {
    if (!motion.matches || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const heading = document.querySelector("#name");
    const world = document.querySelector("#world");
    const map = viewport.querySelector(".map-world");
    history.pushState(null, "", link.hash);
    world.scrollIntoView({ behavior: "instant" });
    heading.tabIndex = -1;
    heading.focus({ preventScroll: true });
    if (map.animate) {
      map.animate([{ transform: "scale(2.4)" }, { transform: "scale(1)" }], {
        duration: 550, easing: "cubic-bezier(.2,.7,.25,1)",
      });
    }
  });
});
