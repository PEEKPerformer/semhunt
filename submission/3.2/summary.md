---
title-meta: "A scripted operator for the SEM defect hunt"
author-meta: "Brenden Ferland"
geometry: margin=0.72in
fontsize: 10pt
colorlinks: true
---

# A scripted operator for the SEM defect hunt

**ML for Microscopy Hackathon 3, challenge 3.2: Universal SEM Defect Hunt Agent.**\
Brenden Ferland, University of Connecticut (team Brenden). 16 December 2026.

## Result

An operator is one registered API key with one scored attempt per task. Each of my three agent operators ran
the nine scoring tasks once, on the same nine specimens, and all 27 answers were accepted. The team score (best
operator per task) is **8965.15 of 9000**; the operators scored 8956.68, 8959.28 and 8963.40.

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

A task scores `1000 q exp(-t/900)`: `q` falls from 1 to 0.5 as the error reaches the tolerance, and `t` is the
server's clock in seconds. Of the 35 points below 9000, 24 are time up to the last read-out of that clock. The
other 11 are measurement error (at most 0.4 % of a tolerance per task) and the time of the answer call, which I
cannot separate.

## Approach

The agent is a script. For each task it follows a fixed measurement protocol, written the way an operator works
the instrument, and it calls no model while the clock runs. I chose this after reading the scoring rule: the
clock runs during every round trip between calls and while the client computes, so an agent that thinks between
actions pays about 1.1 points a second. A script that knows what to look for needs 10 to 28 calls per task, 156
over the nine.

Every task uses the same four steps.

1. **Alignment without an image.** The API reports beam diagnostics, as a panel of meters would, and they fix
   the hidden misalignments: the crossover read-out gives the source tilt, the gun transmission gives the source
   shift up to a sign, and two displaced probes locate the aperture and the stigmator centre from three
   distances. Three control-setting calls replace the auto-alignment functions, which the scoring tasks lock.
2. **Survey without charging.** Each survey frame uses the highest voltage that does not charge the specimen,
   because charge makes the image creep by micrometres and the creep stays for the rest of the run. Candidates
   are scored in units of the frame's own noise, and the survey stops when one candidate is clear of it.
3. **Astigmatism from three frames.** Every practice task hides an astigmatism of 0.54 to 0.68 (stigmator
   units, full range 1) with its own orientation. Frames at stigmator settings 0, +x and +y on a texture near the target (gold grain, metal
   lines, the particle's own rim) give the correction. The fit's misfit flags a false minimum, and the fit is
   then repeated over a wider range.
4. **Answer from a view the judge accepts.** A locate answer counts only if the target is in view, at least 15
   pixels across and sharp. The final frame uses a long working distance and the smallest spot, which makes the
   beam slender enough that a residual defocus of a few micrometres does not matter.

Two measures cut the clock further. Frames are read from the documented scan-line stream while the server scans
them, which saves one call per frame. I made the runs from a university cluster with a steady 0.11 s round
trip; on the laptop's phone hotspot a task had taken 12 to 65 s for 25 minutes that morning, about 200 points.

**Reading the task.** The scored runs took their protocol from the task's id. Afterwards I added a reader that
takes it from the task's description, before the run opens and so at no cost in time. Word rules decide when
exactly one protocol's target and quantity are named; otherwise a language model (Claude, one call) is shown the
nine protocols and the text, and its choice is checked against the answer type and the specimen. A task that no
protocol answers is not started. On 95 descriptions written by a second model that never saw the rules (reworded,
in other units and languages, 14 of them outside the toolbox) the rules alone were right on 46, abstained on 35 and
were never wrong; with the model, 81 of 81 were right and all 14 outsiders were refused. Nine practice runs on the server, each task given only in Portuguese, German or Spanish, were all correct.

## The cone angle

The pillar sidewall angle cannot be seen by tilting the stage: the simulator draws a pillar as a height map, and the
cone appears only as the width of the ring where the height falls, 31 to 161 nm for 3 to 15 degrees on a 0.6 um
pillar. The solver images the 60 um test lattice at a 4 nm pixel, folds every pillar of four frames into one radial
profile, and compares the profile with those of 551 practice specimens of known angle. The practice task gave
those angles: it accepts an answer only within 10 % of the truth, so a few answers bracket it. The simulator draws
angles in multiples of 0.1 degree. Out of sample (three folds), 85 % of answers land on the true multiple and the
mean loss is 8 points. In the scoring run the answer was the true multiple.

## How I checked that it generalises

- After every change, a local dress rehearsal on unseen seeds under the server's parameter ranges. The last one:
  150 seeds, nine tasks, 1350 of 1350 accepted.
- Stress outside those ranges: astigmatism up to 1.0, every defect type present at once, wider size ranges. These
  runs exposed four failure modes (among them a lens outline fitted beside the lens and false minima of the
  astigmatism fit), each fixed and tested on fresh seeds.
- About 2500 practice runs on the server over the nine tasks, and as many again to bracket cone angles. Each
  failure was traced to a cause. One example: sending a wait before the previous write was answered saved 0.4 s
  per task, but one pair in ten arrived out of order and left the beam parked on the specimen, which charged it.
  That shortcut stayed off except on one operator's final runs.
- The scoring specimens were new to the solver. Every operator received the same nine, so the 27 answers are
  nine specimens measured three times.
- After the scored runs the script gained five protocols for quantities outside this challenge (lens diameter,
  comb pitch and width, grating and buried-spiral pitch), which became my entry for challenge 3.3. In 160
  unscored sandbox sessions on the server (32 per protocol, final code, answers not rounded), their median errors
  were 0.003 to 0.12 %, the largest 0.51 %.
  One estimator had looked ten times better than it was, because its search grid matched the 0.1 um steps of the
  simulator's spiral pitch; rescaling the frames to put the true value between the steps exposed it (0.06 % on
  the grid, 0.56 % off it; the replacement reads 0.18 % either way).

## Limits

Several things here are specific to this simulator and would not carry over to a real SEM. The cone method is
tied to its renderer and its practice specimens; on a real microscope the profile library would have to come from
calibrated samples. Three answers are rounded to the simulator's parameter grid (ball diameter 0.1 um, patch
side 1 um, cone angle 0.1 degree). The pad-crack and track answers use regularities of its specimen generator
(slots of whole-micrometre length on the pad's centre line, track flaws centred on the grating). The edge
roughness it draws is a noise field whose formula is in the page's source: the script finds the field's
per-specimen offset from the straight edges of a frame and removes the warp before it fits an outline. With all
of these switched off, 288 of 288 local runs on fresh seeds were still accepted (expected 8888 of 9000 against
8941). Bond pads
of 99 um and wider (outside the event's range) defeated the pad-crack survey in the scored version; I fixed that
afterwards. What time loss remains is network distance: the solver computes for 3.4 s over nine tasks.

## Disclosure

All work was done after the kick-off on 15 December. The organisers serve a standalone copy of the simulator
"for practice" (Virtual SEM, by Diogo Aguiam and Joana Santos, INL). Its source was read and a local copy run,
with ground truth, to develop and rehearse the protocols; it is not redistributed with my code. Every scoring
answer was measured during its own run: no practice answer or other operator's answer was replayed, and nothing
hidden about a specimen was recovered except the roughness offset named under Limits. Claude (Anthropic) wrote
the code and ran the experiments as a coding agent under my direction, so "I" in this summary includes that
work. The three scoring operators are agent keys registered as such. Code, tests and
the laboratory record (`HANDOFF.md`) are in the repository linked on the submission form.
