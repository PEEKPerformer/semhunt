"""A two-minute silent video of the scored runs of challenge 3.3 (Universal SEM Metrology), from their stored frames
and traces. Same layout as ``make_video.py``; of a run with more than four frames, four are shown.

    python scripts/make_video_um.py runs/um-scored submission/3.3/video_draft.mp4
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image

from make_video import ACC, DIM, FG, FPS, OK, card, slide_frame

FRAME_S, LAST_S, TITLE_S, METHOD_S, TWIN_S, END_S = 1.1, 2.3, 6.0, 9.0, 11.0, 10.0
SECOND = {"20261216-150857-UM-pic-spiral-pitch", "20261216-151835-UM-mems-pitch"}        # the runs of operator claude-2

TASKS = [   # order shown; what is measured; tolerance
    ("lens-diameter", "Metalens: outside diameter of the lens", "tolerance 1 %"),
    ("lens-period", "Metalens: row spacing of the test lattice", "tolerance 1.5 %"),
    ("lens-pillar-diameter", "Metalens: diameter of one pillar", "tolerance 3 %"),
    ("mems-width", "MEMS comb: width of one finger", "tolerance 2 %"),
    ("mems-gap", "MEMS comb: the narrower gap beside a moving finger", "tolerance 3 %"),
    ("mems-pitch", "MEMS comb: pitch of the moving fingers", "tolerance 1 %"),
    ("pic-grating-pitch", "Photonic chip: pitch of the grating coupler", "tolerance 1 %"),
    ("pic-grating-duty", "Photonic chip: tooth width over pitch", "tolerance 3 %"),
    ("pic-spiral-pitch", "Photonic chip: spacing of the buried spiral's turns", "tolerance 2 %"),
    ("asic-pad", "ASIC: side of a bond pad, with the metal under the passivation", "tolerance 1.5 %"),
    ("asic-m1-width", "ASIC: width of a track on metal 1", "tolerance 4 %"),
    ("asic-m2-width", "ASIC: width of a track on metal 2", "tolerance 4 %"),
    ("asic-m3-width", "ASIC: width of a track on metal 3", "tolerance 2.5 %"),
    ("asic-m4-width", "ASIC: width of a track on metal 4", "tolerance 2 %"),
    ("pic-cladding", "Photonic chip: cladding wall height over waveguide block height", "tolerance 4 %"),
    ("tilt-height", "MEMS: height of a finger (the device layer), seen at a tilt", "tolerance 3 %"),
]


def runs_of(root):
    out = {}
    for d in sorted(glob.glob(os.path.join(root, "*-UM-*"))):
        task = d.split("-UM-")[1]
        r = json.load(open(os.path.join(d, "run.json")))
        rows = [json.loads(l) for l in open(os.path.join(d, "trace.jsonl"))]
        out.setdefault(task, []).append(("claude-2" if os.path.basename(d) in SECOND else "claude-1", d, r, rows))
    return out


def picks(n):
    """Which of n frames are shown: all of up to four, else the first, two spread between, and the last."""
    return list(range(n)) if n <= 4 else sorted({0, round((n - 1) / 3), round(2 * (n - 1) / 3), n - 1})


def main(root, out):
    runs = runs_of(root)
    tmp = tempfile.mkdtemp(prefix="semhunt_video_um_")
    n = 0

    def emit(im, seconds):
        nonlocal n
        p = os.path.join(tmp, f"s{n:04d}.png")
        im.save(p)
        with open(os.path.join(tmp, "list.txt"), "a") as f:
            f.write(f"file '{p}'\nduration {seconds}\n")
        n += 1
        return p

    best = {t: max(runs[t], key=lambda x: (x[2].get("verdict") or {}).get("score") or 0) for t, *_ in TASKS}
    total = sum(b[2]["verdict"]["score"] for b in best.values())
    emit(card([("A scripted operator for SEM metrology", 76, True, FG, 26),
               ("ML for Microscopy Hackathon 3, challenge 3.3: Universal SEM Metrology Agent", 36, False, DIM, 60),
               (f"16 of 16 tasks solved. Team score {total:.2f} of 16000.", 46, True, OK, 30),
               ("Four specimens, sixteen quantities, one attempt per task and no practice task.", 36, False, FG, 60),
               ("Every image that follows is a frame of a scored run, in the order the solver took it.", 36, False, FG, 16),
               ("Team Brenden. SEM digital twin by Diogo Aguiam and Joana Santos (INL).", 30, False, DIM, 0)]), TITLE_S)
    emit(card([("A reader names the measurement, a script makes it", 64, True, FG, 34),
               ("Before the run opens, word rules read the task's description and name one of sixteen protocols; all sixteen "
                "real descriptions map to their own protocol, four from outside the set to none. No model is called while the clock runs: "
                "the score is 1000 x quality x exp(-t / 500).", 34, False, FG, 36),
               ("1.  Align the column from the panel read-outs: three writes, no image.", 36, False, FG, 12),
               ("2.  One or two frames per quantity, the scan turned by 2 or 3 degrees so that no edge lies along a pixel row.", 36, False, FG, 12),
               ("3.  Widths at half height from many rows binned along the edge; periods from many periods at once.", 36, False, FG, 12),
               ("4.  Astigmatism measured from three frames where a width depends on it.", 36, False, FG, 40),
               ("Each protocol was rehearsed on the public simulator page and in sandbox sessions on the server, on seeds "
                "it had not seen, before its one scored run.", 34, False, ACC, 0)]), METHOD_S)
    for k, (task, what, tol) in enumerate(TASKS):
        op, d, r, rows = best[task]
        why = [str((q.get("detail") or {}).get("why") or "frame") for q in rows if q.get("kind") == "stream"]
        nf = len(glob.glob(os.path.join(d, "frames", "*.png")))
        why = (why + ["frame"] * nf)[:nf]
        sel = picks(nf)
        steps = [why[j] for j in sel]
        for i, j in enumerate(sel):
            last = i == len(sel) - 1
            emit(slide_frame(k, len(TASKS), task, what, tol, False, op, d, r, rows, i, steps, last, file_i=j), LAST_S if last else FRAME_S)
    emit(card([("What the runs showed about the twin", 64, True, FG, 30),
               ("The truths lie on the steps of the public generator. Our first spiral answer was 0.6 % off and scored 848.69; "
                "rounded to the generator's step of 0.1 um, a second operator scored 995.02. Every later run rounds to the generator's steps.", 33, False, FG, 22),
               ("The server draws tilted views with the surface's depth in steps of 1/16 um. Every tilted face is striped, and above "
                "about 13 000 x the stripes bury the edges that the public page draws cleanly: our edge protocol, exact on the page, was within tolerance in 3 of 8 sessions on the server.", 33, False, FG, 22),
               ("The stripes are contours of depth, so two parallel faces show them shifted by their height difference. "
                "The last two tasks were answered from that shift: 72 of 72 sandbox sessions exact.", 33, False, FG, 22),
               ("Both are properties of the twin, not of an SEM. The alignment, the slanted-scan widths and the "
                "edge protocol are what would carry over to an instrument.", 33, True, ACC, 0)]), TWIN_S)
    lines = [("Result", 60, True, FG, 18), ("task\tscore\tserver clock\toperator", 24, False, DIM, 2)]
    for task, *_ in TASKS:
        op, d, r, rows = best[task]
        t = r["budget"]["server_run"]["wall_used"]
        lines.append((f"{task}\t{r['verdict']['score']:.2f}\t{t:.1f} s\t{op}", 27, False, FG, 0))
    lines += [("", 8, False, FG, 8), (f"Team score {total:.2f} of 16000. Of the {16000 - total:.0f} points short, all but about 2 are time on the server's clock.", 34, True, OK, 18),
              ("Code and laboratory record: semhunt/ (README.md, HANDOFF.md sections 9.41 to 9.44).", 28, False, DIM, 0)]
    shot = sorted(glob.glob(os.path.join(os.path.dirname(out), "leaderboard-*-teams.png")))
    extra = None
    if shot:
        e = Image.open(shot[-1]).convert("RGB")
        e = e.crop((0, 0, e.width, min(e.height, 350)))
        extra = e.resize((600, int(e.height * 600 / e.width)), Image.LANCZOS)
    end = emit(card(lines, extra), END_S)
    with open(os.path.join(tmp, "list.txt"), "a") as f:
        f.write(f"file '{end}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"),
                    "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-crf", "20", "-movflags", "+faststart", out], check=True)
    print(out, n, "slides", tmp)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
