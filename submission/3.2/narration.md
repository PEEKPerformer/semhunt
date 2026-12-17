# Narration, challenge 3.2

Read at an unhurried pace, with a short pause between segments. The times are estimates at 2.5 words a second;
after a take is recorded the picture is retimed to the voice, so there is no need to match them.

**open** (0:00.0, about 26 s, 3 slides)

This is my entry for challenge 3.2, the universal SEM defect hunt. An agent drives a simulated SEM over an API, finds a defect, and reports where it is or how large it is. Here it is a loose particle. Each operator gets one attempt per task, and the score drops by about a point for every second on the server's clock.

**script** (0:25.6, about 20 s, 10 slides)

So the agent is a script, and no language model is called while the clock runs. Working as a coding agent, Claude wrote a measurement protocol for each task ahead of time, and rehearsed it on seeds it hadn't seen. The last rehearsal was 1350 runs out of 1350.

**steps** (0:46.0, about 20 s, 8 slides)

Every task follows the same four steps. First, the script aligns the column from the instrument's read-outs, with three control settings and no image. Second, it surveys at a voltage that does not charge the specimen, because charge makes the image creep for the rest of the run.

**sharp** (1:06.0, about 12 s, 8 slides)

Third, it measures the hidden astigmatism from three frames and cancels it. Fourth, it answers from a sharp view, with a long working distance and the smallest spot.

**cone** (1:18.0, about 19 s, 4 slides)

The cone angle is the odd one out. The renderer shows a pillar's sidewall only as a ring, 30 to 160 nanometres wide. So the script folds every pillar of the lattice into one radial profile and compares it with the profiles of 551 practice specimens.

**reader** (1:37.2, about 31 s, 1 slides)

After the scored runs I added a reader that picks the protocol from the task's description. The scored runs had used the task's id. Word rules handle plain wording, and one call to Claude handles the rest, before the run opens. I tested it on 95 reworded and translated descriptions. It named the right protocol for all 81 that describe one of the nine tasks, and it refused the 14 that the toolbox does not cover.

**close** (2:08.4, about 24 s, 1 slides)

Three agent operators each ran the nine scoring tasks once, on the same nine specimens. All 27 answers were accepted, for 8965 points of 9000. Most of what is missing is network time. Parts of the method are specific to this simulator, and the write-up lists them. The code and the full lab record are in the repository.

Total about 2 min 32 s, 367 words.
