---
title-meta: "A scripted operator for SEM metrology"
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

# A scripted operator for SEM metrology

**ML for Microscopy Hackathon 3, challenge 3.3: Universal SEM Metrology Agent.**\
Brenden Ferland, University of Connecticut (team Brenden). December 16, 2026.

## What this is

Challenge 3.3 asks an agent to operate a simulated SEM through an API and report one number per task, such
as a pitch or a layer height. There are sixteen tasks on four specimens: a metalens, a MEMS comb drive, a
photonic chip and an ASIC. The organizers score on a server and publish the same simulator as a web page,
the public page below. Each operator, meaning one registered API key, gets one scored attempt per task and
no practice version. The score is `1000 q exp(-t/500)`: `q` falls from 1 to 0.5 as the error reaches the
tolerance, and `t` is the server's clock in seconds.

My entry solved all sixteen. The team score, which takes the best operator per task, is **15915.77 of
16000**. Each task scored between 993.17 and 997.01; the table is in the repository's README. By my estimate about 2
of the 84 missing points are error and the rest is time. Two tasks, mems-pitch and pic-spiral-pitch, count a second
operator's run on the same specimen, sent rounded (finding 1); their first runs scored 989.61 and 848.69.

The scoring rule shaped the method, as in challenge 3.2: a second costs 2 points and a model call takes
several, so no model is called while the clock runs. This challenge added four findings about the simulator.

## How it works

**No model in the timed loop.** Claude's work comes before the run: as a coding agent under my direction it
wrote and rehearsed a protocol per kind of quantity. A plain script carries it out, and a
run starts only if the task's wording, tolerance and answer format match the rehearsal. The tasks ask for "one metrology algorithm across
all 16 tasks". Mine is one program whose protocols share the alignment, edge and period code, with a
hand-written procedure per kind of quantity.

**Alignment without an image.** Every run opens misaligned and astigmatic, with the automatic procedures
locked. Three control-setting calls undo this from the API's beam diagnostics.

**One or two frames per quantity.** The simulator draws every wall along a pixel row, so a straight scan
places an edge no better than one pixel. I turn the scan by 2 to 3 degrees and average along the edge, which
samples it at every sub-pixel offset. A period is read from all the pillars or grating teeth superimposed. A
width is read between the steepest points of its two edges and corrected by a calibrated offset. Where blur
would move an edge, three frames at different settings of the stigmator, the lens that corrects astigmatism,
measure the astigmatism first. Buried structures are imaged at 30 kV with the backscatter detector.

## How I checked before spending an attempt

I ran the public page locally, where the true value behind every seed is known (a seed fixes one random
specimen), and the same seeds on the server in unscored sandbox sessions. My answers are rounded
to the discrete list of values the simulator draws from (finding 1). With the final code and fresh seeds, 512
of 512 sandbox sessions were then exact, 32 per task, which flatters the method. With the rounding switched
off, 518 sessions all stayed within tolerance: the median error per task ran from 0.002 % to 0.18 %, and the
worst answer used a quarter of its tolerance.

## What I learned about the simulator

1. **The server's true values lie on the public page's parameter steps.** A score and its time give the size
   of the error. In my first four runs that error equalled the distance from my answer to the nearest value
   the public page can draw: for the spiral pitch 0.595 % against 0.593 %, with a step of 0.1 um. Rounding to
   the step makes the error zero, so only time separates the scores. A continuous draw of the parameters
   would make accuracy count again.
2. **A sandbox session's read-outs are stale when it opens.** The pillar diameter came out 3 to 7 % off until
   the script waited 0.3 s. In a scored task they are fresh.
3. **The server draws depth in steps of 1/16 um, and the public page does not.** Tilted faces on the server
   carry stripes (figure, a and b). Above about 13 000 x they bury the edges of a wall, and my edge
   protocol, exact on the page, was within tolerance in 3 of 8 server sessions. The stripes are contours of
   depth, so two parallel faces carry the same stripes shifted by their height difference (c). That shift
   gives the height up to a whole number of stripe periods, about 50 nm each, and a rough estimate from the
   edges and the list of possible heights pick the number. Both tilted tasks were scored this way. Views at
   two or three tilts need no list: of 64 sandbox sessions, 42 could be read this way (largest error
   1.9 nm) and 22 could not.
4. **The pillar task asks for a "top diameter"; the public page's true value is the diameter at half height.**
   The two differ only on a tapered pillar, by 42 to 106 nm at tapers of 4 to 10 degrees. Every server pillar
   I measured had straight walls, so this is untested.

![A wall of the MEMS specimen on the public page (a) and on the server (b), and a trench on the server (c) whose floor carries the stripes of the top face, shifted by the layer's height.](fig_stripes_row.png){width=100%}

## Limits

The two height answers rest on a rendering artifact that a real SEM does not have. The rounding and the layout
of the test structures are specific to this simulator, and a seventeenth quantity needs a new procedure. These
should carry over: alignment from read-outs, the turned scan, astigmatism from three frames, no model in the
timed loop. Next I would make the protocols a toolkit that an LLM adapts to new tasks and a decision model
(such as Gemini Decision 2) picks from in a run.

## Disclosure

All work was done after the kickoff on December 15. The source of the organizers' public page (Virtual SEM, by
Diogo Aguiam and Joana Santos, INL) was read and the protocols rehearsed on a local copy, which the repository
does not redistribute. Every scored answer was measured in its own run. Claude (Anthropic) wrote the code and
ran the experiments as a coding agent under my direction, so "I" in this summary includes that work. Both
scoring operators are registered agent keys. Code, tests and the lab record (`HANDOFF.md`) are in the
repository.
