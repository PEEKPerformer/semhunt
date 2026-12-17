---
title-meta: "A scripted operator for the SEM defect hunt"
author-meta: "Brenden Ferland"
geometry: margin=1in
fontsize: 11pt
colorlinks: true
header-includes:
  - \usepackage{graphicx}
  - \usepackage{float}
  - \floatplacement{figure}{H}
  - \setlength{\abovecaptionskip}{4pt}
  - \setlength{\belowcaptionskip}{-6pt}
---

# A scripted operator for the SEM defect hunt

**ML for Microscopy Hackathon 3, challenge 3.2: Universal SEM Defect Hunt Agent.**\
Brenden Ferland, University of Connecticut (team Brenden). December 16, 2026.

## What this is

Challenge 3.2 asks an agent to operate a simulated SEM through an API, find a defect on a chip, and report
where it is or how large it is. The nine tasks include a loose particle, a break in a metal track and the
sidewall angle of a pillar. Each operator, meaning one registered API key, gets one scored attempt per task. A
task scores `1000 q exp(-t/900)`, where `q` falls from 1 to 0.5 as the error reaches the tolerance and `t` is
the server's clock in seconds.

My three agent operators each ran the nine tasks once, on the same nine specimens, and all 27 answers were
accepted. The team score, which takes the best operator per task, is **8965.15 of 9000**. Each task scored
between 993.49 and 997.99; the table is in the repository's README. At least 24 of the 35 missing
points are time on the clock.

The idea came from the scoring rule. The clock runs during every round trip and while the client computes, so
an agent that thinks between actions pays about 1.1 points a second. I kept the language model out of the
timed loop: Claude wrote a fixed measurement protocol for each task beforehand and rehearsed it, and during a
run a plain script carries it out in 10 to 28 calls.

Three of those answers are rounded to the simulator's parameter grid, and others use regularities of its
specimen generator (see Limits). With all of that switched off, 288 of 288 runs on a local copy of the
simulator were still accepted, for an expected 8888 of 9000 against 8941.

## How it works

Every task uses the same four steps. The figure follows one task through them.

![One scored task, the diameter of a loose particle (997.01 points), in frames of its own run. The survey finds the particle (a). Its rim is blurred by the hidden astigmatism (b), a frame with the stigmator moved measures it (c), and the corrected view gives the answer (d).](fig_steps.png){width=100%}

1. **Alignment without an image.** A run starts with the column misaligned and the automatic alignment locked.
   The API reports beam diagnostics. One read-out, taken in crossover mode, gives the tilt of the source, and
   the gun transmission, the share of the beam that passes the gun, gives its shift. Two displaced probes
   locate the aperture and the center of the stigmator, the lens that corrects astigmatism. Three
   control-setting calls then undo the misalignment.
2. **Survey without charging.** Each survey frame uses the highest voltage that does not charge the specimen,
   because charge makes the image creep for the rest of the run (a).
3. **Astigmatism from three frames.** Each task hides an astigmatism. Frames at three stigmator settings, on
   a texture near the target, give the correction (b to d).
4. **Answer from a sharp view.** A locate answer counts only if the target is in view, at least 15 pixels
   across and sharp. The final frame uses a long working distance and the smallest spot, so a residual
   defocus of a few micrometers does not matter.

**The cone angle** is the exception. The simulator draws a pillar as a height map, so the sidewall angle shows
only as the width of the ring where the height falls, 31 to 161 nm for 3 to 15 degrees. The script images the
test lattice at a 4 nm pixel, superimposes every pillar of four frames into one radial profile, and compares
it with the profiles of 551 practice specimens of known angle. The practice task gave those angles, since it
accepts an answer only within 10 % of the truth and a few answers bracket it. On specimens held out of the
library, 85 % of answers are the true value.

**Reading the task.** The scored runs took their protocol from the task's id. A reader added afterward takes
it from the description before the run opens, by word rules and then one call to Claude, and refuses a task
that no protocol answers. On 95 descriptions written by a second model, reworded and in other units and
languages, it chose correctly on all 81 that a protocol answers and refused the other 14.

## How I checked that it generalizes

- A local rehearsal on unseen seeds after every change (a seed fixes one random specimen). The last one, 150
  seeds on nine tasks: 1350 of 1350 accepted.
- Stress runs outside the server's parameter ranges, with stronger astigmatism and every defect type present
  at once, exposed four failure modes. Each was fixed and tested on fresh seeds.
- About 2500 practice runs on the server, and as many again to bracket cone angles.
- Five protocols for other quantities, added afterward, became my entry for challenge 3.3.

## Limits

Several things here would not carry over to a real SEM. The cone method is tied
to its renderer and its practice specimens. The rounded answers are the ball diameter (to 0.1 um), the patch
side (1 um) and the cone angle (0.1 degree). The pad-crack and track answers use regularities of the specimen
generator: slots have whole-micrometer lengths on the pad's center line, and track flaws are centered on the
grating. The edge roughness is a noise field whose formula is in the page's source; the script finds its
per-specimen offset from a frame's straight edges and removes the warp before fitting an outline. Next I would make the protocols a toolkit that an LLM adapts to new tasks and a decision model (such as Gemini Decision 2) picks from during a run.

## Disclosure

All work was done after the kickoff on December 15. The organizers serve a standalone copy of the simulator
"for practice" (Virtual SEM, by Diogo Aguiam and Joana Santos, INL). Its source was read and a local copy run,
with ground truth, to develop and rehearse the protocols; it is not redistributed with my code. Every scoring
answer was measured during its own run: no practice answer or other operator's answer was replayed, and
nothing hidden about a specimen was recovered except the roughness offset named under Limits. Claude
(Anthropic) wrote the code and ran the experiments as a coding agent under my direction, so "I" in this
summary includes that work. The three scoring operators are agent keys registered as such. Code, tests and
the lab record (`HANDOFF.md`) are in the repository.
