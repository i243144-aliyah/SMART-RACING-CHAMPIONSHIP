# Remaining Issues After Stage 9 Audit

Date: 21 November 2026. This file contains only unresolved mandatory or
release-gating work. Code/test details are in `docs/FINAL_AUDIT.md`.

## MISSING — technical report and PDF

No final technical report or report PDF exists. Section 9.2 requires:

1. title page with project, course, section, group members and registrations;
2. introduction/problem statement;
3. architecture/game flow;
4. models, assumptions, normalization and rules;
5. algorithm pseudocode, data structures, correctness and complexity;
6. actual gameplay integration for all algorithms;
7. testing strategy/cases/results;
8. all five experiments with tables/charts/interpretation;
9. limitations, completed bonuses and future work;
10. conclusion and references/acknowledgements.

Source material already exists in `docs/ARCHITECTURE.md`,
`docs/DECISIONS.md`, `docs/REQUIREMENTS.md`, `docs/FINAL_AUDIT.md`, tests and
`experiments/results/latest/`, but it has not been assembled into the required
report. Do not substitute those separate files for the final report PDF.

Required next action: obtain the real member names, registration numbers and
section; write/review the report; export it to PDF; open every page and verify
tables/charts/fonts before packaging.

## BLOCKED — real-display manual GUI verification

`docs/MANUAL_PLAYTEST.md` remains entirely unchecked. Automated SDL dummy-video
tests prove navigation and behavior but cannot prove readability, contrast,
display scaling, click-target feel, animation smoothness or a human-completed
manual-routing race.

Required next action: a human tester must run the checklist on the intended
demo machine and record tester, date, OS, resolution/scaling, versions, outcome
and any defects/screenshots. Fix and regress any observed defect before marking
this gate complete.

## BLOCKED — final team/archive/submission actions

The repository does not contain verified group membership/contribution data or
the exact registration-number/section archive name. There is no final ZIP to
audit. Originality, contribution, viva attendance, submission account, deadline
compliance and Classroom upload are human/external facts.

Required next action after report/manual completion:

- create `24I-XXXX_24I-YYYY_24I-ZZZZ_Section.zip` with the actual group data;
- include source, `dist/SmartRacingChampionship.exe`, README, technical-report
  PDF, experiment raw/results/charts and required documentation;
- extract into a fresh directory, verify expected files/hashes, run the
  executable smoke path and tests where possible, and scan the archive;
- submit from the authorized member account and verify Classroom accepted the
  correct uncorrupted file before the official deadline.

## BLOCKED — cross-machine executable verification

`dist/SmartRacingChampionship.exe` was built and smoke-tested successfully on
the Windows 11 AMD64 build machine only. Its recorded SHA-256 is
`22E225C9D8946603BD4882EE018394ED4272C011D07F192153A6267D77898536`.

Required next action: copy the final executable/archive to the actual demo or
submission machine, launch it normally, execute `--headless-smoke`, and record
the outcome. Do not claim cross-machine compatibility before this check.

## Current completion statement

There are no known failing mandatory code behaviors after automated QA. The
project is not submission-complete until all MISSING/BLOCKED items above are
resolved with real evidence.
