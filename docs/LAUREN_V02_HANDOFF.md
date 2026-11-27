# Lauren prototype v0.2 — engineering handoff

## What this build contains
- A browser-only Mini-World prototype with explicit join/leave and Mini Jacob visibility controls.
- A local activity queue with queued/running/paused/completed states.
- Local activity-loop behavior that starts one queued activity every five seconds while the page is open and the loop is enabled.
- Journal entries and JSON export.
- Recovery behavior: tasks found in `running` state after reload are changed to `paused`; the loop is disabled on reload.
- A prompt review/revision workflow for image and cinematic-video prompts.

## What it does not contain
- No AI model, independent agent, consciousness, remote account, network service, or background execution.
- No actual image/video generation or visual inspection model.
- The activity loop is a local state-machine demonstration, not autonomous task completion. A user must explicitly mark activities complete.
- Mini Jacob is a visual avatar placeholder and is not the user's consciousness, thoughts, or independent mind.

## Run
Open `lauren_prototype_v0_2.html` in a modern browser. Data is stored in that browser's localStorage under `lauren.prototype.v02`. Export the world data from the UI before clearing browser storage.

## Validation performed for this package
- HTML and JavaScript source generated.
- Inline JavaScript syntax check is performed separately when Node.js is available.
- Browser rendering and browser-storage integration have not been certified in this environment.
- No claim of production readiness is made.

## State model
`queued -> running -> paused -> running -> completed`
A running task is recovered as paused after reload to prevent silent continuation.

## Safety / side-effect boundary
This version performs no external actions. Future integrations must add explicit permissions, scoped capabilities, user confirmation for external side effects, audit logs, and a stop control before any real-world action is enabled.
