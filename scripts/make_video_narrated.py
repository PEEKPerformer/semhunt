"""The narrated video of an entry: the frames of the scored runs under a spoken account, in segments.

    python scripts/make_video_narrated.py 3.3 runs/um-scored   submission/3.3/video.mp4
    python scripts/make_video_narrated.py 3.2 runs/hpc_scoring submission/3.2/video.mp4
        [--script submission/3.3/narration.md]      also write the narration, segment by segment, with what is on screen
        [--timing timing.json]                      {"segment id": seconds}: the length of each segment as spoken
        [--audio take.wav]                          the recorded narration, laid under the picture

A segment is one or two sentences of narration and the slides shown under them. Without ``--timing`` a segment
lasts as long as its words take at 2.5 words a second, which gives a silent draft at about the final length. After a
take is recorded, the spoken length of each segment (read off the take's word times) goes into the timing file and
the video is built again with ``--audio``; within a segment the slides share its time by their weights.
"""
import argparse
import glob
import json
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw

import make_video as mv
import make_video_um as um
from make_video import ACC, BG, DIM, FG, FPS, H, OK, W, card, font, slide_frame, wrap

WPS = 2.5                      # words a second of an unhurried reading
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def figure_slide(title, path, caption):
    im = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(im)
    dr.text((110, 60), title, font=font(54, True), fill=FG)
    fig = Image.open(path).convert("RGB")
    k = min((W - 220) / fig.width, 700 / fig.height)
    fig = fig.resize((int(fig.width * k), int(fig.height * k)), Image.LANCZOS)
    im.paste(fig, ((W - fig.width) // 2, 160))
    y = 160 + fig.height + 30
    for line in wrap(dr, caption, font(32), W - 220):
        dr.text((110, y), line, font=font(32), fill=DIM)
        y += 42
    return im


def run_slides(best, tasks, names, most=4):
    """Slides of the named tasks' counted runs: up to ``most`` frames each, the last one held twice as long."""
    out = []
    order = [t[0] for t in tasks]
    for name in names:
        k = order.index(name)
        task, what, tol = tasks[k][:3]
        op, d, r, rows = best[task]
        why = [str((q.get("detail") or {}).get("why") or "frame") for q in rows if q.get("kind") == "stream"]
        nf = len(glob.glob(os.path.join(d, "frames", "*.png")))
        why = (why + ["frame"] * nf)[:nf]
        sel = um.picks(nf) if most >= 4 else sorted({0, nf - 1})
        steps = [why[j] for j in sel]
        for i, j in enumerate(sel):
            last = i == len(sel) - 1
            loc = bool(tasks[k][3]) if len(tasks[k]) > 3 else False
            out.append((slide_frame(k, len(tasks), task, what, tol, loc, op, d, r, rows, i, steps, last, file_i=j), 2.0 if last else 1.0))
    return out


def result_card(best, tasks, total, of, note, sub):
    lines = [("Result", 60, True, FG, 18), ("task\tscore\tserver clock\toperator", 24, False, DIM, 2)]
    size = 27 if len(tasks) > 10 else 34
    for task, *_ in tasks:
        op, d, r, rows = best[task]
        lines.append((f"{task}\t{r['verdict']['score']:.2f}\t{r['budget']['server_run']['wall_used']:.1f} s\t{op}", size, False, FG, 0 if len(tasks) > 10 else 2))
    lines += [("", 8, False, FG, 8), (f"Team score {total:.2f} of {of}. {note}", 34, True, OK, 18), ("github.com/PEEKPerformer/semhunt", 30, False, DIM, 0)]
    shot = sorted(glob.glob(os.path.join(HERE, "submission", sub, "leaderboard-*-teams.png")))
    extra = None
    if shot:
        e = Image.open(shot[-1]).convert("RGB")
        e = e.crop((0, 0, e.width, min(e.height, 350 if len(tasks) > 10 else 730)))
        extra = e.resize((600, int(e.height * 600 / e.width)), Image.LANCZOS)
    return card(lines, extra)


def segments_33(root):
    runs = um.runs_of(root)
    T = um.TASKS
    best = {t: max(runs[t], key=lambda x: (x[2].get("verdict") or {}).get("score") or 0) for t, *_ in T}
    total = sum(b[2]["verdict"]["score"] for b in best.values())
    title = card([("A scripted operator for SEM metrology", 76, True, FG, 26),
                  ("ML for Microscopy Hackathon 3, challenge 3.3: Universal SEM Metrology Agent", 36, False, DIM, 60),
                  (f"16 of 16 tasks solved. Team score {total:.2f} of 16000.", 46, True, OK, 30),
                  ("Every image that follows is a frame of a scored run, in the order the script took it.", 36, False, FG, 60),
                  ("Brenden Ferland, University of Connecticut. SEM digital twin by Diogo Aguiam and Joana Santos (INL).", 30, False, DIM, 0)])
    fig = os.path.join(HERE, "submission", "3.3", "fig_stripes_row.png")
    R = lambda *names: run_slides(best, T, names)
    return [
        ("open", "This is my entry for challenge 3.3, the universal SEM metrology agent. An agent drives a simulated SEM over "
                 "an API and reports one number per task. Here it is the diameter of a metalens. Each operator gets one "
                 "attempt per task, and the score drops with every second on the server's clock.",
         [(title, 1.0)] + R("lens-diameter")),
        ("script", "So I don't call a language model while the clock is running. Working as a coding agent, Claude wrote a measurement "
                   "protocol for each kind of quantity ahead of time, and rehearsed it on seeds it hadn't seen. During a run a plain "
                   "script does the work, in two or three seconds.",
         R("lens-period", "lens-pillar-diameter")),
        ("align", "Every run starts with a misaligned column and a blurred image. The script corrects that from the "
                 "instrument's read-outs with three control settings, without taking an image. Then it takes one or two "
                 "frames. The simulator draws every edge along a pixel row, so I turn the scan by two or three degrees and "
                 "average along the edge.",
         R("mems-width", "mems-pitch") + run_slides(best, T, ("pic-grating-pitch", "pic-grating-duty"), most=2)),
        ("buried", "A pitch is read from many periods at once, superimposed and averaged. Buried structures, like this spiral "
                 "under its cladding, or the metal of a bond pad under the passivation, are imaged at 30 kilovolts with the "
                 "backscatter detector. Each of these runs took between one and a half and three and a half seconds on the "
                 "server's clock.",
         R("pic-spiral-pitch", "asic-pad") + run_slides(best, T, ("asic-m1-width", "asic-m4-width"), most=2)),
        ("stripes", "The last two tasks need a height, seen at a tilt, and here the server differs from the public simulator "
                 "page. The server keeps depth in steps of a sixteenth of a micron, so every tilted face is striped, and the "
                 "stripes bury the edges of the wall. The stripes are contours of depth, though. Two parallel faces carry the "
                 "same stripes, shifted by their height difference, and that shift works as a ruler.",
         [(figure_slide("The server draws depth in steps; the public page does not", fig,
                        "The same wall of the MEMS specimen on the public page (a) and on the server (b). In the trench (c) the stripes on the floor "
                        "are those of the top face, shifted by the layer's height."), 1.0)]),
        ("ruler", "That is how these two were answered. In sandbox sessions the ruler agreed with the true height to about two "
                 "nanometres. It works only because of how this renderer stores depth, so it says nothing about measuring a "
                 "height on a real SEM.",
         R("pic-cladding", "tilt-height")),
        ("close", "One more finding for the organisers: the true values sit on the simulator's parameter steps, so a rounded "
                 "answer has zero error. With rounding off, my errors stay within a quarter of each tolerance. All sixteen "
                 "tasks are solved, for 15,916 points of 16,000. The code and the lab record are in the repository.",
         [(result_card(best, T, total, 16000, "Of the 84 points short, all but about 2 are time on the server's clock.", "3.3"), 1.0)]),
    ]


def segments_32(root):
    runs = mv.runs_of(root)
    T = mv.TASKS
    best = {t: max(runs[t], key=lambda x: (x[2].get("verdict") or {}).get("score") or 0) for t, *_ in T}
    total = sum(b[2]["verdict"]["score"] for b in best.values())
    title = card([("A scripted operator for the SEM defect hunt", 76, True, FG, 26),
                  ("ML for Microscopy Hackathon 3, challenge 3.2: Universal SEM Defect Hunt Agent", 36, False, DIM, 60),
                  (f"27 of 27 scoring answers accepted. Team score {total:.2f} of 9000.", 46, True, OK, 30),
                  ("Every image that follows is a frame of a scoring run, in the order the script took it.", 36, False, FG, 60),
                  ("Brenden Ferland, University of Connecticut. SEM digital twin by Diogo Aguiam and Joana Santos (INL).", 30, False, DIM, 0)])
    reader = card([("A reader chooses the protocol, the script carries it out", 60, True, FG, 34),
                   ("Before the run opens the task's description is read and one of the nine protocols is named. Word rules decide when "
                    "the wording is plain. Otherwise one call to a language model, checked against the answer type and the specimen. "
                    "No protocol: no run.", 34, False, FG, 34),
                   ("“Finde die Mitte einer vollständigen Unterbrechung in einer Leiterbahn der vierten Metallschicht (M4).”", 34, False, ACC, 8),
                   ("rules: abstain.  Model: track-crack.  Practice run on the server: correct, 4.0 s.", 34, True, OK, 34),
                   ("95 descriptions written by a second model (reworded, terse, other units, Portuguese, German, Spanish, 14 outside "
                    "the toolbox): 81 of 81 right, 14 of 14 refused.", 34, False, FG, 34),
                   ("Added after the scored runs, which took the protocol from the task id.", 30, False, DIM, 0)])
    R = lambda *names: run_slides(best, T, names)
    return [
        ("open", "This is my entry for challenge 3.2, the universal SEM defect hunt. An agent drives a simulated SEM over an "
                 "API, finds a defect, and reports where it is or how large it is. Here it is a loose particle. Each operator "
                 "gets one attempt per task, and the score drops by about a point for every second on the server's clock.",
         [(title, 1.0)] + R("particle-find")),
        ("script", "So the agent is a script, and no language model is called while the clock runs. Working as a coding agent, Claude "
                   "wrote a measurement protocol for each task ahead of time, and rehearsed it on seeds it hadn't seen. The last "
                   "rehearsal was 1350 runs out of 1350.",
         R("particle-size", "patch-unetched", "patch-etched")),
        ("steps", "Every task follows the same four steps. First, the script aligns the column from the instrument's read-outs, "
                 "with three control settings and no image. Second, it surveys at a voltage that does not charge the specimen, "
                 "because charge makes the image creep for the rest of the run.",
         R("pad-crack", "track-short")),
        ("sharp", "Third, it measures the hidden astigmatism from three frames and cancels it. Fourth, it answers from a sharp "
                 "view, with a long working distance and the smallest spot.",
         R("track-crack", "gap-particle")),
        ("cone", "The cone angle is the odd one out. The renderer shows a pillar's sidewall only as a ring, 30 to 160 "
                 "nanometres wide. So the script folds every pillar of the lattice into one radial profile and compares it "
                 "with the profiles of 551 practice specimens.",
         R("cone-angle")),
        ("reader", "After the scored runs I added a reader that picks the protocol from the task's description. The scored runs "
                 "had used the task's id. Word rules handle plain wording, and one call to Claude handles the rest, before the "
                 "run opens. I tested it on 95 reworded and translated descriptions. It named the right protocol for all 81 "
                 "that describe one of the nine tasks, and it refused the 14 that the toolbox does not cover.",
         [(reader, 1.0)]),
        ("close", "Three agent operators each ran the nine scoring tasks once, on the same nine specimens. All 27 answers were "
                 "accepted, for 8965 points of 9000. Most of what is missing is network time. Parts of the method are specific "
                 "to this simulator, and the write-up lists them. The code and the full lab record are in the repository.",
         [(result_card(best, T, total, 9000, "About 24 points lost to time; 11 to error and the answer call.", "3.2"), 1.0)]),
    ]


def narration_md(which, segs, durations):
    out = [f"# Narration, challenge {which}", "",
           "Read at an unhurried pace, with a short pause between segments. The times are estimates at 2.5 words a second;",
           "after a take is recorded the picture is retimed to the voice, so there is no need to match them.", ""]
    t = 0.0
    for (sid, say, slides), d in zip(segs, durations):
        out += [f"**{sid}** ({t // 60:.0f}:{t % 60:04.1f}, about {d:.0f} s, {len(slides)} slides)", "", say, ""]
        t += d
    out += [f"Total about {t // 60:.0f} min {t % 60:.0f} s, {sum(len(s[1].split()) for s in segs)} words."]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("which", choices=["3.2", "3.3"]); ap.add_argument("root"); ap.add_argument("out")
    ap.add_argument("--script"); ap.add_argument("--timing"); ap.add_argument("--audio")
    a = ap.parse_args()
    segs = (segments_33 if a.which == "3.3" else segments_32)(a.root)
    timing = json.load(open(a.timing)) if a.timing else {}
    durations = [float(timing.get(sid, len(say.split()) / WPS + 0.8)) for sid, say, _ in segs]
    if a.script:
        open(a.script, "w").write(narration_md(a.which, segs, durations))
    tmp = tempfile.mkdtemp(prefix="semhunt_video_n_")
    lst, n, last = os.path.join(tmp, "list.txt"), 0, None
    with open(lst, "w") as f:
        for (sid, say, slides), d in zip(segs, durations):
            wsum = sum(w for _, w in slides)
            for im, w in slides:
                last = os.path.join(tmp, f"s{n:04d}.png")
                im.save(last)
                f.write(f"file '{last}'\nduration {d * w / wsum:.3f}\n")
                n += 1
        f.write(f"file '{last}'\n")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst]
    if a.audio:
        cmd += ["-i", a.audio, "-c:a", "aac", "-b:a", "160k"]
    # the concat demuxer shows the closing file once more for the length of the last slide: stop at the script's end
    cmd += ["-t", "%.3f" % sum(durations), "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-crf", "20", "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    print(a.out, n, "slides,", "%.1f s" % sum(durations))


if __name__ == "__main__":
    main()
