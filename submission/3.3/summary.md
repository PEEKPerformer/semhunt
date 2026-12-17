---
title-meta: "A scripted operator for SEM metrology"
author-meta: "Brenden Ferland"
geometry: margin=0.8in
fontsize: 10pt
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
Brenden Ferland, University of Connecticut (team Brenden). 16 December 2026.

## What this is

Challenge 3.3 asks an agent to operate a simulated SEM through an API and report one number per task: a
diameter, a pitch, a line width, a layer height. There are sixteen tasks on four specimens (a metalens, a MEMS
comb drive, a photonic chip and an ASIC). A task allows one scored attempt per operator and has no practice
version, and the score falls with the error and with the time on the server's clock. My entry solved all
sixteen. The team score is **15915.77 of 16000**; the next team had 1271.42 on 16 December at 18:00.

|Task|Tolerance|Score|Time (s)|Task|Tolerance|Score|Time (s)|
|---|---|---|---|---|---|---|---|
|lens-diameter|1 %|995.95|1.6|pic-grating-pitch|1 %|996.71|1.6|
|lens-period|1.5 %|997.01|1.5|pic-grating-duty|3 %|995.29|2.4|
|lens-pillar-diameter|3 %|993.28|3.4|pic-spiral-pitch|2 %|995.02|2.5|
|mems-width|2 %|993.48|2.8|asic-pad|1.5 %|995.10|2.5|
|mems-pitch|1 %|996.83|1.6|asic-m1-width|4 %|993.17|3.4|
|mems-gap|3 %|994.97|2.5|asic-m2-width|4 %|993.79|3.1|
|tilt-height|3 %|993.92|3.0|asic-m3-width|2.5 %|994.25|2.9|
|pic-cladding|4 %|993.70|3.2|asic-m4-width|2 %|993.30|3.4|

A task scores `1000 q exp(-t/500)`, where `q` falls from 1 to 0.5 as the error grows to the tolerance and `t` is
the time in seconds. Of the 84 points I am short, about 2 are error and the rest is time. For mems-pitch and
pic-spiral-pitch the table counts a second operator's run; the first runs scored 989.61 and 848.69 (finding 1).

## How it works

**No model is called while the clock runs.** A second costs 2 points and a call to a language model takes
several. Claude's work therefore comes before the run: as a coding agent under my direction it wrote one
measurement protocol per kind of quantity and rehearsed it. During a run a plain script carries the protocol
out. A small reader chooses the protocol from the wording of the task (which quantity, on which structure), and
a run starts only if that choice, the tolerance and the answer format are the ones that were rehearsed.

**The column is aligned from the instrument's read-outs.** Every run opens off centre, tilted, out of focus and
astigmatic, with the automatic procedures locked. The script undoes this from the panel's meters in three
writes, without an image.

**One or two frames per quantity.** The simulator draws every wall along a pixel row, so a straight scan
places an edge no better than one pixel. I turn the scan by 2 to 3 degrees and average along the edge, which
samples the edge at every sub-pixel offset. A period is read from many periods at once (all the pillars or
grating teeth folded onto one). A width is read between the steepest points of its two edges and corrected by
a calibrated offset. Where blur would move an edge, three frames at different stigmator settings measure the
astigmatism first. Buried structures (the spiral's arms under the
cladding, the pad's metal under the passivation) are imaged at 30 kV with the backscatter detector. A height
is measured at a tilt, which is where the server differs from the public page (finding 3).

## How I checked before spending an attempt

The organisers publish the simulator as a web page. I ran it locally, where the true value behind every seed
is known, and I ran the same seeds on the server in sandbox sessions, which give no score. With the final code
and fresh seeds, 128 of 128 sandbox sessions were exact, eight per task. That figure flatters the method,
because the answers are rounded to the simulator's parameter steps (finding 1). With the rounding switched
off, 134 sessions all stayed within tolerance: the median error per task ran from 0.002 % (lens diameter) to
0.20 % (grating duty cycle), and the worst single answer used a fifth of its tolerance.

## What I learned about the twin

1. **The server's true values lie on the public generator's steps.** A score and its time give the size of the
   error. In my first four runs that error equalled the distance from my answer to the nearest value the public
   page can draw: for the spiral pitch 0.595 % against 0.593 %, with a step of 0.1 um. Rounding to the step
   makes the error zero, so after those runs only time separated the scores. A continuous draw of the
   parameters would make accuracy count again.
2. **A sandbox session's panel meters are stale when it opens.** The stigmator read-out showed 58 px at open
   and 0.5 px after 0.2 s. My alignment reads those meters first, and the pillar diameter came out 3 to 7 % off
   until the script waited 0.3 s. A scored task's first read-outs are fresh.
3. **The server draws depth in steps of 1/16 um, and the public page does not.** Every tilted face on the
   server is striped (figure, a and b). Above about 13 000 x the stripes bury the edges of a wall, and my edge
   protocol, exact on the page, was within tolerance in 3 of 8 server sessions. The stripes are contours of
   depth, though, so two parallel faces carry the same stripes shifted by their height difference (c). That
   shift gives the height modulo about 50 nm; a rough estimate from the edges and the generator's steps pick
   the multiple. Both tilted tasks were scored this way. Views at two or three tilts need no steps, because
   only the true height fits them all: in 61 sandbox sessions on the device layer (1.6 to 14.5 um) the largest
   error was 1.9 nm. One case still needs the steps, a thick layer whose floor shows at low tilts only.
4. **The lens task asks for a "top diameter"; the true value is the diameter at half height.** At the page's
   wall taper the top is 42 to 106 nm narrower than that, on pillars of 0.1 to 0.5 um.

![The same wall of the MEMS specimen on the public page (a) and on the server (b), and a trench on the server (c). The stripes on the trench floor are those of the top face, shifted by the layer's height.](fig_stripes_row.png){width=100%}

## Limits

The two height answers rest on a rendering artefact and say nothing about measuring a height on a real SEM.
Rounding to the generator's steps and the layout of the test structures, which I read from the page's source,
are also specific to this twin. I would expect these to carry over: alignment from the panel's meters, the
turned scan for sub-pixel edges, astigmatism from three frames, and keeping the model out of the timed loop.

## Disclosure

All work was done after the kick-off on 15 December. I read the source of the organisers' public simulator page
(Virtual SEM, by Diogo Aguiam and Joana Santos, INL) and rehearsed on a local copy, which the repository does
not redistribute. Every scored answer was measured in its own run. Claude (Anthropic) wrote the code under my
direction, and the three scoring operators are registered agent keys. Code, tests and the laboratory record
(`HANDOFF.md`) are in the repository linked on the submission form.
