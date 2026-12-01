# Diksha Jena portfolio

Personal portfolio and canonical public profile. Serve this directory with
`python -m http.server 8000` for a local preview. The site can be hosted from
the root of the main branch on GitHub Pages.

`data/profile.json` holds the versioned public profile. It combines the
November 2026 resume and selected content from the original portfolio.
The companion private job-applier repository copies this file locally for
its FastAPI service.

The current site is the original layout. The planned redesign will read the
JSON at build time and feature professional experience, IIT Jodhpur, FiFi
and Trajectory Monitoring. It will use Astro and native View Transitions
with reduced-motion support.
