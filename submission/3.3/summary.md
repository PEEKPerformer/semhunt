---
title-meta: "A scripted operator for SEM metrology"
author-meta: "Brenden Ferland"
geometry: margin=0.72in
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
comb drive, a photonic chip and an ASIC). The organisers run the simulator on a server, which scores, and
publish the same simulator as a web page, which I call the public page. A task allows each operator (one
registered API key) one scored attempt and has no practice version, and the score falls with the error and
with the time on the server's clock. My entry solved all sixteen. The team score (best operator per task) is
**15915.77 of 16000**. One other team had scored by 18:00 on 16 December (1271.42), when entry was still by
invitation.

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
the time in seconds. The server reports no clock after the answer call, so the time column is what the score
implies if the rounded answers were exact (finding 1); the last read-out before each answer was 0.1 to 0.6 s
lower. On that reading about 2 of the 84 missing points are error and the rest is time. For mems-pitch and
pic-spiral-pitch the table counts a second operator's run on the same specimen, measured again and sent
rounded; the first runs scored 989.61 and 848.69.

## How it works

**No model is called while the clock runs.** A second costs 2 points and a call to a language model takes
several. Claude's work therefore comes before the run: as a coding agent under my direction it wrote one
measurement protocol per kind of quantity and rehearsed it. During a run a plain script carries the protocol
out. A small reader chooses the protocol from the wording of the task (which quantity, on which structure), and
a run starts only if that choice, the tolerance and the answer format are the ones that were rehearsed. The
tasks ask for "one metrology algorithm across all 16 tasks". Mine is one program whose protocols share the
alignment, edge and period code, with a separate hand-written procedure for each kind of quantity.

**The column is aligned from the instrument's read-outs.** Every run opens off centre, tilted, out of focus and
astigmatic, with the automatic procedures locked. The API reports beam diagnostics, as a panel of meters would,
and the script undoes the misalignment from them in three control-setting calls, without an image.

**One or two frames per quantity.** The simulator draws every wall along a pixel row, so a straight scan
places an edge no better than one pixel. I turn the scan by 2 to 3 degrees and average along the edge, which
samples the edge at every sub-pixel offset. A period is read from many periods at once (all the pillars or
grating teeth superimposed at the fitted period and averaged). A width is read between the steepest points of its two edges and corrected by
a calibrated offset. Where blur would move an edge, three frames at different stigmator settings measure the
astigmatism first. Buried structures (the spiral's arms under the
cladding, the pad's metal under the passivation) are imaged at 30 kV with the backscatter detector.

## How I checked before spending an attempt

I ran the public page locally, where the true value behind every seed is known, and I ran the same seeds on
the server in sandbox sessions, which give no score. The simulator draws each dimension from a discrete list of
values, and my answers are rounded to that list (finding 1). With the final code and fresh seeds, 512 of 512
sandbox sessions were then exact, 32 per task, which flatters the method. With the rounding switched
off, 518 sessions all stayed within tolerance: the median error per task ran from 0.002 % (lens period) to
0.18 % (pillar diameter), and the worst single answer used a quarter of its tolerance.

## What I learned about the simulator

1. **The server's true values lie on the public page's parameter steps.** A score and its time give the size of the
   error. In my first four runs that error equalled the distance from my answer to the nearest value the public
   page can draw: for the spiral pitch 0.595 % against 0.593 %, with a step of 0.1 um. Rounding to the step
   makes the error zero, so after those runs only time separated the scores. A continuous draw of the
   parameters would make accuracy count again.
2. **A sandbox session's read-outs are stale when it opens** (stigmator read-out 58 px at open, 0.5 px after
   0.2 s). The pillar diameter came out 3 to 7 % off until the script waited 0.3 s. In a scored task they are fresh.
3. **The server draws depth in steps of 1/16 um, and the public page does not.** Every tilted face on the
   server is striped (figure, a and b). Above about 13 000 x the stripes bury the edges of a wall, and my edge
   protocol, exact on the page, was within tolerance in 3 of 8 server sessions. The stripes are contours of
   depth, though, so two parallel faces carry the same stripes shifted by their height difference (c). That
   shift gives the height up to a whole number of stripe periods, about 50 nm each; a rough estimate from the
   edges and the list of possible heights pick the number. Both tilted tasks were scored this way. Views at two
   or three tilts need no list, because only the true height fits them all: of 64 sandbox sessions on the MEMS
   device layer, 42 could be read this way, with a largest error of 1.9 nm. The other 22, thick layers whose
   floor shows at low tilts only, still needed the list.
4. **The pillar task asks for a "top diameter"; the public page's true value is the diameter at half height.**
   The two differ on a tapered pillar only (by 42 to 106 nm at tapers of 4 to 10 degrees). Every server specimen
   I measured had straight walls, so I could not test which of the two the server scores.

![The same wall of the MEMS specimen on the public page (a) and on the server (b), and a trench on the server (c). The stripes on the trench floor are those of the top face, shifted by the layer's height.](fig_stripes_row.png){width=86%}

## Limits

The two height answers rest on a rendering artefact and say nothing about measuring a height on a real SEM.
Rounding to the parameter steps and the layout of the test structures, which came from the page's source, are
also specific to this simulator. A seventeenth quantity would need a new procedure. I would expect these to
carry over: alignment from the instrument's read-outs, the
turned scan for sub-pixel edges, astigmatism from three frames, and keeping the model out of the timed loop.

## Disclosure

All work was done after the kick-off on 15 December. The source of the organisers' public page (Virtual SEM, by
Diogo Aguiam and Joana Santos, INL) was read and the protocols rehearsed on a local copy, which the repository
does not redistribute. Every scored answer was measured in its own run. Claude (Anthropic) wrote the code and
ran the experiments as a coding agent under my direction, so "I" in this summary includes that work. The two
operators that made scored runs are registered agent keys. Code, tests and the laboratory record
(`HANDOFF.md`) are in the repository linked on the submission form.
