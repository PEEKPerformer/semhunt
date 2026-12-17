# Narration, challenge 3.3

What to say, shot by shot. Generated from `scripts/video/script_33.json` by `scripts/video/build.py`; edit the
JSON, not this file.

Total 418 words. The draft with the synthetic voice runs 2:14.

- Leave about one second of silence between shots, and no long pause inside one.
- Keep the order of ideas inside each shot: the drawings appear when their phrase is spoken.
- If a sentence does not sound like you, change it in the JSON, and keep each cue phrase somewhere in its shot.

## Shot 1: hook (about 24 s in the draft)

This is a simulated electron microscope, and the task is to measure this lens. A script reported four hundred and twenty-eight microns, in about two seconds. It measured all sixteen quantities of challenge three point three, for fifteen thousand nine hundred and sixteen points out of sixteen thousand. No language model ran while the clock did.

*On screen, in order: the frame of the lens-diameter run from the first moment; the lens ringed; its diameter; the time; the score; no language model while the clock ran*

## Shot 2: edge (about 28 s in the draft)

Claude, as a coding agent, wrote the procedures beforehand. A plain script aligns the column from the instrument's read-outs, then takes one or two frames. The simulator draws every edge along a pixel row, so every column samples it at the same place. The script turns the scan by two or three degrees. Now each column cuts the edge at a different height, and averaging along it places the edge to a fraction of a pixel.

*On screen, in order: the comb fingers of the pitch run; a pixel grid with an edge along a row; the edge turned; one dot per column; a pixel row drawn across the frame*

## Shot 3: buried (about 14 s in the draft)

Widths, gaps and pitches on four chips are all read that way. Structures buried under a top layer, like this spiral and this bond pad, are imaged at thirty kilovolts with the backscatter detector.

*On screen, in order: the answer frames of six tasks with their scores; then the buried spiral and the bond pad, with 30 kV and backscatter*

## Shot 4: stripes (about 31 s in the draft)

Two tasks need a height, seen at a tilt, and here the server differs from the public simulator page. On the page a tilted wall is smooth. On the server the same wall is striped, because depth is stored in steps of a sixteenth of a micron. The stripes are contours of depth. So two parallel faces carry the same stripes, shifted by their height difference, and that shift is a ruler. In practice sessions it matched the true height to about two nanometers.

*On screen, in order: a step and a tilted view; the wall on the public page; the same wall on the server; a staircase of depth steps; then a trench: top face, wall, floor; the stripes of the two faces side by side; the shift*

## Shot 5: grid (about 15 s in the draft)

Every true value sits on a step of the simulator's parameters, so an answer rounded to that step has no error at all. With rounding switched off, my errors still stayed within a quarter of each tolerance.

*On screen, in order: a number line of parameter steps; the true value on a step; my answer beside it, then rounded onto it; a tolerance bar with a quarter filled*

## Shot 6: close (about 22 s in the draft)

What carries over to a real microscope? Turn the scan so edges cross the pixel rows, average along them, and use high voltage with backscatter for buried layers. The stripe ruler and the rounding do not carry over. Both depend on how this renderer works. Next, I'd make these protocols a toolkit for an LLM: scripts it can pick from and adapt when it meets a task it hasn't seen. A fast decision model, like Google's Gemini Decision 2, could make that pick while the clock runs. The better the simulator, the further agents can push scripts like these on their own, at almost no cost. And every shortcut they find tells you where the simulator still differs from the microscope. The code and the lab record are in the repository.

*On screen, in order: three things that carry over, ticked; two that do not, crossed; the repository*
