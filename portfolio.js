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
