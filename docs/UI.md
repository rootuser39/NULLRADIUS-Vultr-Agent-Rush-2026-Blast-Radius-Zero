# Containment console

The `ui/` directory is a static, dependency-free browser demonstration. All scenario traces are predefined local replays. It does not execute generated code, invoke an AI model, or connect to the Vultr VM.

## Run

From the repository root:

```bash
python3 -m http.server 8080 --directory ui
```

Visit http://localhost:8080. Python serves static files only. Stop it with Ctrl+C. Serve only on a trusted local machine; use `--bind 127.0.0.1` to restrict listening to that machine.

## Views and controls

- Command center: select one of three scenarios and run/replay it. Selections lock while the replay runs.
- Event stream: four staged events per run. Timestamps are illustrative, not measured execution latency.
- Export trace: JSON includes `mode: SIMULATION`, `live_backend_connected: false`, the executed scenario, completion state and the events emitted so far. Before any run, the scenario is null and completion is false.
- Architecture: distinguishes VM prototype work, specific manual restriction tests and planned components.
- Evidence: preserves the qualification of each prior observation.
- Pause motion: pauses the decorative canvas and the INVARIANT logo/brand CSS animations. OS reduced-motion preference starts animations paused or disabled. Replay controls still function.

Layout collapses to a single column below 760 CSS pixels. Controls support keyboard navigation and visible focus. The event stream is a polite live region. Background canvas animation suspends while the document is hidden.

## Next integration

Replace the local replay adapter with an authenticated server-side controller contract. The controller must enforce permissions independently of the UI and model, own execution lifecycle and cleanup, and return redacted events. Browser state is never an authority source. Do not connect the browser to Docker or embed cloud credentials.

A future transport should distinguish: disconnected, connecting, authorized, running, denied, failed, timed out and complete. Keep simulation visible until actual telemetry is connected and tested. A visually successful replay is not evidence that containment works.

## Hosting

The private hosted UI preview is separate from the Vultr project deployment. GitHub contains the portable `ui/` source; the preview uses an identical static file set. Hosting the UI on Vultr remains a later integration task.
