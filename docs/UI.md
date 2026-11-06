# Live console

Serve the interface through `python3 -m nullradius serve`, not a static file server, for execution. See [RUN_TONIGHT.md](RUN_TONIGHT.md).

The UI uses a same-origin API and keeps the owner token only in memory. Rehearsal uses real Docker and fixed source; Live requests code from Vultr. Containment probes always use fixed test code. Without a running controller the UI stays disconnected and execution is disabled; it never invents telemetry.

Command center provides run creation, actual timestamped events with expandable details, results, history, trace export, and explicit report approval/delivery. Architecture and Evidence explain trust and historical versus new results. Decorative canvas and identity animations support pause and reduced motion.

The old `assets/console.png` documents a historical design, not the latest live interface. The existing private hosted preview is separate and may still serve the prior static version. The GitHub source is authoritative for this release.
