# Stage 9 Manual GUI Verification Checklist

This checklist is intentionally separate from automated dummy-driver tests.
Items must be checked only after observation on a real display with real input.
The application has **not yet been manually observed on a real display**, so
all manual boxes remain unchecked until a tester records a run.

## Automated checks actually performed — 21 November 2026

- [x] SDL dummy-video tests registered, reached and drew all five screens.
- [x] Automated keyboard/mouse events exercised navigation, settings, route
  choice, dynamic effects, Lab controls, dashboard controls and clean quit.
- [x] An automated UI-managed Quick Race completed and recorded results.
- [x] All 12 Lab entries used their production implementation and bounded
  traces.
- [x] The PyInstaller executable initialized the same five-screen application,
  drew one dummy-video frame and exited 0 with `--headless-smoke`.

These checks prove deterministic functionality only. They do not check the
visual/manual items below.

## Environment

- [ ] Record tester, date, OS, display resolution/scaling, Python and pygame-ce versions.
- [ ] Launch `python main.py`; confirm a 1280×720 window opens without console errors.
- [ ] Confirm text is readable, focus outlines are visible, colors have useful contrast, and no panel clips.
- [ ] Close using both the window close control and Main Menu **Quit**; confirm clean exit.

## Keyboard and mouse accessibility

- [ ] Navigate every button with Tab/up/down and activate with Enter/Space.
- [ ] Navigate every screen with the mouse and confirm click targets match their labels.
- [ ] Open Instructions/Settings; toggle two/three laps and manual/automatic player routing.
- [ ] Confirm Escape returns to Main Menu without crashing.

## Track Explorer / Route Planner

- [ ] Visit all three circuits with left/right and identify checkpoints, shortcuts, services, blocked/restricted states, cycle/branches and dead end.
- [ ] Click source and destination vertices; confirm BFS reachability and DFS result text changes.
- [ ] Cycle alternatives with **A**; confirm the pink path and displayed vertex sequence change.
- [ ] Cycle all four presets with **P**; confirm distance/time/fuel/exact scalar values are visible and the highlighted optimized route is consistent.
- [ ] Start a race using both mouse and keyboard.

## Racing Screen

- [ ] In manual-routing mode, complete a full race by using the numbered/clickable outgoing-road list at every player decision.
- [ ] In automatic-routing mode, complete a two-lap and a three-lap race.
- [ ] Confirm all four cars remain on rendered graph edges and interpolate smoothly.
- [ ] Use Nitro, Replan and Refuel; confirm valid actions apply and invalid actions show a readable reason.
- [ ] Observe events around 15/20/25/30 seconds: pink oil, orange restriction, blocked road/shortcut, service changes and descriptive event feedback.
- [ ] Pause/resume and confirm simulation time stops while rendering/input remains responsive.
- [ ] Confirm finish/DNF status and Results navigation.

## Algorithm Lab

- [ ] Select all 12 families across all logical groups.
- [ ] For each family, step forward and confirm intermediate production trace state, counters and final result are coherent.
- [ ] Test play, pause, resume, reset, slower and faster controls.
- [ ] Confirm trace playback remains responsive and visibly bounded on the current circuit.

## Championship Dashboard

- [ ] Complete all three championship races using the predefined order.
- [ ] Inspect each race-history page and verify positions, times/unfinished state, fastest laps and awarded points.
- [ ] Switch Merge/Quick/Heap ranking and confirm identical complete standings.
- [ ] Change top-k highlighting and confirm it matches the ranking prefix.
- [ ] Confirm the final champion and tie-break statistics are displayed after race three.

## Result record

- Tester/date: _Not run_
- Outcome: _Not run_
- Defects/screenshots: _None recorded_
