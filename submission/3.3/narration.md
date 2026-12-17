# Narration, challenge 3.3

Read at an unhurried pace, with a short pause between segments. The times are estimates at 2.5 words a second;
after a take is recorded the picture is retimed to the voice, so there is no need to match them.

**open** (0:00.0, about 21 s, 3 slides)

This is my entry for challenge 3.3, the universal SEM metrology agent. An agent drives a simulated SEM over an API and reports one number per task. Here it is the diameter of a metalens. Each task allows one attempt, and the score drops with every second on the server's clock.

**script** (0:21.2, about 22 s, 6 slides)

So I don't call a language model while the clock is running. Working as a coding agent, Claude wrote a measurement protocol for each kind of quantity ahead of time, and rehearsed it on seeds it hadn't seen. During a run a plain script does the work, in two or three seconds.

**align** (0:42.8, about 23 s, 9 slides)

Every run starts misaligned: off centre, out of focus and astigmatic. The script corrects that from the panel read-outs in three writes, without an image. Then it takes one or two frames. The simulator draws every edge along a pixel row, so I turn the scan by two or three degrees and average along the edge.

**buried** (1:06.0, about 23 s, 12 slides)

A pitch is read from many periods folded together. Buried structures, like this spiral under its cladding, or the metal of a bond pad under the passivation, are imaged at 30 kilovolts with the backscatter detector. Each of these runs took between one and a half and three and a half seconds on the server's clock.

**stripes** (1:29.2, about 31 s, 1 slides)

The last two tasks ask for a height, seen at a tilt, and here the server differs from the public simulator page. The server keeps depth in steps of a sixteenth of a micron, so every tilted face is striped, and the stripes bury the edges I meant to measure. But the stripes are contours of depth. Two parallel faces carry the same stripes, shifted by their height difference, and that shift is a ruler.

**ruler** (2:00.0, about 12 s, 8 slides)

That is how these two were answered. It is good to about a nanometre, but it measures this renderer, not a real specimen, and the write-up says so.

**close** (2:12.0, about 22 s, 1 slides)

One more finding for the organisers: the true values sit on the generator's parameter steps, so a rounded answer has zero error. With rounding off, my errors stay within a quarter of each tolerance. All sixteen tasks are solved, for 15,916 points of 16,000. The code and the lab record are in the repository.

Total about 2 min 34 s, 372 words.
