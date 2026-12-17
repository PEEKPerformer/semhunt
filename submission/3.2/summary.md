---
title-meta: "A scripted operator for the SEM defect hunt"
author-meta: "Brenden Ferland"
geometry: margin=0.8in
fontsize: 10pt
colorlinks: true
---

# A scripted operator for the SEM defect hunt

**ML for Microscopy Hackathon 3, challenge 3.2: Universal SEM Defect Hunt Agent.**\
Brenden Ferland, University of Connecticut (team Brenden). 16 December 2026.

## Result

Each of my three agent operators ran all nine scoring tasks once. All 27 answers were accepted. The team score
(best operator per task) is **8965.15 of 9000**; the operators scored 8956.68, 8959.28 and 8963.40.

| Task | Tolerance | Best score | Counted time |
|---|---|---|---|
| particle-find | 2 um | 996.59 | 1.3 s |
| particle-size | 4 % | 997.01 | 2.4 s |
| pad-crack | 1.5 um | 995.00 | 2.5 s |
| track-crack | 0.6 um | 996.29 | 2.2 s |
| track-short | 0.6 um | 996.08 | 2.2 s |
| patch-etched | 3 um | 996.49 | 2.2 s |
| patch-unetched | 3 % | 997.99 | 1.7 s |
| gap-particle | 0.45 um | 993.49 | 4.2 s |
| cone-angle | 10 % | 996.21 | 2.8 s |

Of the 35 points below 9000, 24 are time and 11 are measurement error (0.1 to 0.4 % of a tolerance per task).

## Approach

The agent is a script. For each task it follows a fixed measurement protocol, written the way an operator works
the instrument, and it calls no model while the clock runs. I chose this after reading the scoring rule: the score is
`1000 * q * exp(-t / 900)`, and `t` is the server's clock, which runs during every round trip between calls and
while the client computes. An agent that thinks between actions pays about 1.1 points a second. A script
that knows what to look for needs 10 to 29 calls per task, 160 over the nine.

Every task uses the same four steps.

1. **Alignment without an image.** The panel read-outs are enough: the crossover read-out gives the source tilt,
   the gun transmission gives the source shift up to a sign, and two displaced probes locate the aperture and the
   stigmator centre by trilateration. Three control writes replace the auto-alignment functions, which the
   scoring tasks lock.
2. **Survey without charging.** Each survey frame uses the highest voltage that does not charge the specimen,
   because charge makes the image creep by micrometres and the creep stays for the rest of the run. Candidates
   are scored in units of the frame's own noise, and the survey stops when one candidate is clear of it.
3. **Astigmatism from three frames.** Every practice task hides an astigmatism of 0.54 to 0.68 with its own
   orientation. Frames at stigmator settings 0, +x and +y on a texture near the target (gold grain, metal
   lines, the particle's own rim) give the correction. The fit's misfit flags a false minimum, and the fit is
   then repeated over a wider range.
4. **Answer from a view the judge accepts.** A locate answer counts only if the target is in view, at least 15
   pixels across and sharp. The final frame uses a long working distance and the smallest spot, which makes the
   beam slender enough that a residual defocus of a few micrometres does not matter.

Two measures cut the clock further. Frames are read from the documented scan-line stream while the server scans
them, which saves one call per frame. The runs were made from a university cluster with a steady 0.11 s round
trip; the laptop's phone hotspot had stalled for 25 minutes that morning, which would have cost about 200 points.

**Reading the task.** The scored runs took their protocol from the task's id. Afterwards I added a reader that
takes it from the task's description, before the run opens and so at no cost in time. Word rules decide when
exactly one protocol's target and quantity are named; otherwise a language model (Claude, one call) is shown the
nine protocols and the text, and its choice is checked against the answer type and the specimen. A task that no
protocol answers is not started. On 95 descriptions written by a second model that never saw the rules (reworded,
in other units and languages, 14 of them outside the toolbox) the rules alone were right on 46, abstained on 35 and
were never wrong; with the model, 81 of 81 were right and all 14 outsiders were refused. Nine practice runs on the server, each task given only in Portuguese, German or Spanish, were all correct.

## The cone angle

The pillar sidewall angle cannot be seen by tilting the stage: the twin draws a pillar as a height map, and the
cone appears only as the width of the ring where the height falls, 31 to 161 nm for 3 to 15 degrees on a 0.6 um
pillar. The solver images the 60 um test lattice at a 4 nm pixel, folds every pillar of four frames into one radial
profile, and compares the profile with those of 551 practice specimens of known angle. I learned those angles on
the practice task, where an answer is accepted only within 10 % of the truth, so a few answers bracket it. Out of
sample (three folds), 85 % of answers land on the exact 0.1 degree grid value and the mean loss is 8 points. In
the scoring run the answer was exact.

## How I checked that it generalises

- After every change, a local dress rehearsal on unseen seeds under the server's parameter ranges. The last one:
  150 seeds, nine tasks, 1350 of 1350 accepted.
- Stress outside those ranges: astigmatism up to 1.0, every defect type present at once, wider size ranges. These
  runs exposed four failure modes (a lens outline fitted beside the lens, false minima of the astigmatism fit, the
  size of a blurred view sent in place of the corrected one, a patch of the wrong polarity), each fixed and tested on fresh seeds.
- About 2500 practice runs on the server across three operator keys. The plain protocol's failures were each
  traced to a cause. One example: sending a wait before the previous write was answered saved 0.4 s per task, but
  one pair in ten arrived out of order and parked the beam on the specimen, which charged it. I added a drift
  check on every frame and kept that shortcut off except on one operator's final runs.
- The scoring specimens were new to the solver, and every operator received the same ones: 27 of 27.
- After the scored runs I wrote five protocols for quantities outside this challenge (lens diameter, comb
  pitch and width, grating and buried-spiral pitch), which became my entry for challenge 3.3. In 177 unscored
  sandbox sessions on the server,
  with the truth from the simulator built on the same seed, their median errors were 0.005 to 0.17 %, the
  largest 0.76 %.
  One estimator had looked four times better than it was, because its search grid matched the 0.1 um steps of the
  simulator's spiral pitch; rescaling the frames to put the true value between the steps exposed it (0.06 % on
  the grid, 0.56 % off it; the replacement reads 0.18 % either way).

## Limits

The cone method is tied to this twin's renderer and to its practice specimens; on a real microscope the profile
library would have to come from calibrated samples. Bond pads of 99 um and wider (outside the event's range)
defeated the pad-crack survey in the version that was scored; this was fixed afterwards. What time loss remains is network distance: the solver computes for 3.4 s over nine tasks.

## Disclosure

All work was done after the kick-off on 15 December. The organisers serve a standalone copy of the simulator
"for practice". I read its source and ran a local copy, with ground truth, to develop and rehearse the
protocols; it is not redistributed with my code (Virtual SEM, by Diogo Aguiam and Joana Santos, INL). Every scoring answer was measured during its own run: no seed was recovered and no
practice answer or other operator's answer was replayed. Claude (Anthropic) wrote the code as a coding
agent under my direction, and the three scoring operators are agent keys registered as such. Code, tests and
the laboratory record (`HANDOFF.md`) are in the repository linked on the submission form.
