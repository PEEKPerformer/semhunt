"""A two-minute silent video of the scoring runs, built from their stored frames and traces.

    python scripts/make_video.py runs/hpc_scoring submission/3.2/video_draft.mp4

For every task the best operator's run is shown frame by frame, in the order the solver took them, with the
solver's own reason for each frame, the settings and the server's verdict. Needs pillow, numpy and ffmpeg.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
BG, FG, DIM, ACC, OK = (16, 18, 22), (236, 238, 240), (120, 126, 134), (255, 196, 64), (96, 208, 128)
FONT = "/System/Library/Fonts/Helvetica.ttc"
FPS = 10
FRAME_S, LAST_S, TITLE_S, METHOD_S, END_S, READER_S = 1.5, 3.0, 6.0, 9.0, 10.0, 11.0

TASKS = [   # order of the runs; what is sought; tolerance; locate answer?
    ("particle-find", "Loose particle: where is it?", "tolerance 2 um", True),
    ("particle-size", "Loose particle: its diameter", "tolerance 4 %", False),
    ("patch-unetched", "Metalens: side of the square of solid film", "tolerance 3 %", False),
    ("patch-etched", "Metalens: the square without pillars", "tolerance 3 um", True),
    ("pad-crack", "MEMS: the slot through a bond pad", "tolerance 1.5 um", True),
    ("track-short", "ASIC: a particle bridging two lines", "tolerance 0.6 um", True),
    ("track-crack", "ASIC: a 0.3 to 0.6 um break in one line", "tolerance 0.6 um", True),
    ("gap-particle", "MEMS: a 0.3 to 0.7 um particle between comb fingers", "tolerance 0.45 um", True),
    ("cone-angle", "Metalens: sidewall angle of 0.6 um pillars", "tolerance 10 %", False),
]


def font(size, bold=False):
    return ImageFont.truetype(FONT, size, index=1 if bold else 0)


def wrap(d, text, f, width):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            line = t
        else:
            out.append(line)
            line = w
    return out + [line] if line else out


def stretch(path):
    a = np.asarray(Image.open(path)).astype(np.float32)
    lo, hi = np.percentile(a, [0.5, 99.7])
    a = np.clip((a - lo) / max(hi - lo, 1.0), 0, 1) ** 0.9
    return Image.fromarray((a * 255).astype(np.uint8)).convert("RGB")


def runs_of(root):
    """{task: [(operator, folder, run.json, trace rows)]} with operators in the order their runs were made."""
    out = {}
    for i, d in enumerate(sorted(glob.glob(os.path.join(root, "*SCORING-*")))):
        task = d.split("SCORING-")[1]
        r = json.load(open(os.path.join(d, "run.json")))
        rows = [json.loads(l) for l in open(os.path.join(d, "trace.jsonl"))]
        out.setdefault(task, []).append((f"claude-{i // 9 + 1}", d, r, rows))
    return out


def slide_frame(k, n_tasks, task, what, tol, locate, op, d, r, rows, i, steps, last, file_i=None):
    """``i``: the step shown as current in ``steps``; ``file_i``: the frame's number less one where it is not i
    (a run of which only some frames are shown)."""
    im = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(im)
    fi = i if file_i is None else file_i
    meta = json.load(open(os.path.join(d, "frames", f"{fi + 1:04d}.json")))
    ro, c = meta["readouts"], meta["controls"]
    fr = stretch(os.path.join(d, "frames", f"{fi + 1:04d}.png")).resize((1280, 960), Image.LANCZOS)
    im.paste(fr, (40, 50))
    dr.rectangle((39, 49, 1320, 1010), outline=(60, 64, 70))
    pix_um = float(ro["pixel"]) * 1e6
    if last and locate and abs(float(c.get("srot", 0))) < 1e-9 and "x" in (r.get("answer") or {}):
        u = (r["answer"]["x"] + float(ro["stage"]["x"]) * 1e6) / pix_um + 512
        v = (r["answer"]["z"] + float(ro["stage"]["y"]) * 1e6) / pix_um + 384
        if 20 < u < 1004 and 20 < v < 748:
            X, Y = 40 + u * 1.25, 50 + v * 1.25
            for a, b in (((X - 70, Y), (X - 22, Y)), ((X + 22, Y), (X + 70, Y)), ((X, Y - 70), (X, Y - 22)), ((X, Y + 22), (X, Y + 70))):
                dr.line((a, b), fill=ACC, width=3)
            dr.text((X + 26, Y + 22), "answer", font=font(26, True), fill=ACC)
    # scale bar: a round length near a fifth of the field
    hfw = float(ro["hfw"]) * 1e6
    bar = min((x for x in (0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500) if x >= hfw / 6), default=500)
    bl = bar / hfw * 1280
    dr.rectangle((70, 955, 70 + bl, 963), fill=FG)
    dr.text((70, 918), (f"{bar * 1000:g} nm" if bar < 1 else f"{bar:g} um"), font=font(28, True), fill=FG)
    dr.text((40, 1022), f"{float(ro['mag']):,.0f}x   {float(ro['hv']) / 1000:.1f} kV   {str(ro['detector']).upper()}   "
            f"field {hfw:.3g} um   pixel {pix_um * 1000:.3g} nm   working distance {float(c['wd']) * 1000:.0f} mm",
            font=font(26), fill=DIM)
    x0, wd = 1360, 520
    dr.text((x0, 50), f"Task {k + 1} of {n_tasks}   scoring run of {op}", font=font(26), fill=DIM)
    dr.text((x0, 88), task, font=font(60, True), fill=FG)
    y = 168
    for line in wrap(dr, what + " (" + tol + ")", font(30), wd):
        dr.text((x0, y), line, font=font(30), fill=FG)
        y += 38
    y += 24
    dr.text((x0, y), "column aligned from the panel read-outs", font=font(25), fill=DIM)
    y += 30
    dr.text((x0, y), "(3 writes, no image)", font=font(25), fill=DIM)
    y += 46
    for j, s in enumerate(steps):
        cur = j == i
        f = font(28, cur)
        for q, line in enumerate(wrap(dr, f"{j + 1}. {s}", f, wd)):
            dr.text((x0, y), line, font=f, fill=FG if cur else (DIM if j < i else (70, 74, 80)))
            y += 34
        y += 6
    if last:
        v = r.get("verdict") or {}
        t = ((r.get("budget") or {}).get("server_run") or {}).get("wall_used")
        calls = sum(1 for q in rows if "latency_s" in q and q.get("kind") != "stream")
        yb = 830
        dr.rectangle((x0 - 14, yb - 14, x0 + wd, yb + 170), outline=OK, width=3)
        dr.text((x0, yb), "accepted" if v.get("correct") else "not accepted", font=font(34, True), fill=OK)
        dr.text((x0, yb + 44), f"{v.get('score'):.2f} of 1000", font=font(54, True), fill=FG)
        dr.text((x0, yb + 112), (f"{t:.1f} s on the server's clock, " if t else "") + f"{calls} calls", font=font(26), fill=DIM)
    return im


def card(lines, extra=None):
    im = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(im)
    y = 110
    for text, size, bold, colour, gap in lines:
        if "\t" in text:                                    # a table row: columns at fixed positions
            for x, cell in zip((160, 480, 700, 860), text.split("\t")):
                dr.text((x, y), cell, font=font(size, bold), fill=colour)
            y += int(size * 1.3) + gap
            continue
        for line in wrap(dr, text, font(size, bold), W - 320 if extra is None else 1050):
            dr.text((160, y), line, font=font(size, bold), fill=colour)
            y += int(size * 1.3)
        y += gap
    if extra is not None:
        im.paste(extra, (1230, 130))
    return im


def main(root, out):
    runs = runs_of(root)
    tmp = tempfile.mkdtemp(prefix="semhunt_video_")
    n = 0

    def emit(im, seconds):
        nonlocal n
        p = os.path.join(tmp, f"s{n:04d}.png")
        im.save(p)
        with open(os.path.join(tmp, "list.txt"), "a") as f:
            f.write(f"file '{p}'\nduration {seconds}\n")
        n += 1
        return p

    best = {}
    for task, *_ in TASKS:
        best[task] = max(runs[task], key=lambda x: (x[2].get("verdict") or {}).get("score") or 0)
    total = sum(b[2]["verdict"]["score"] for b in best.values())
    emit(card([("A scripted operator for the SEM defect hunt", 76, True, FG, 26),
               ("ML for Microscopy Hackathon 3, challenge 3.2: Universal SEM Defect Hunt Agent", 36, False, DIM, 60),
               (f"27 of 27 scoring answers accepted. Team score {total:.2f} of 9000.", 46, True, OK, 30),
               ("Three agent operators, nine tasks each, one attempt per task.", 36, False, FG, 60),
               ("Every image that follows is a frame of a scoring run, in the order the solver took it.", 36, False, FG, 16),
               ("Team Brenden. SEM digital twin by Diogo Aguiam and Joana Santos (INL).", 30, False, DIM, 0)]), TITLE_S)
    emit(card([("While the clock runs, a script measures, not a model", 64, True, FG, 34),
               ("The score is 1000 x quality x exp(-t / 900), and t runs during every round trip to the server. "
                "Thinking between actions costs about one point a second.", 36, False, FG, 40),
               ("1.  Align the column from the panel read-outs: three writes, no image.", 36, False, FG, 12),
               ("2.  Survey at a voltage that does not charge the specimen; score candidates against the frame's own noise.", 36, False, FG, 12),
               ("3.  Measure the hidden astigmatism from three frames and cancel it.", 36, False, FG, 12),
               ("4.  Answer from a sharp view with a slender beam: long working distance, smallest spot.", 36, False, FG, 40),
               ("Frames arrive over the scan-line stream while they are scanned. 10 to 29 calls and 1.3 to 5 s per task.", 34, False, ACC, 0)]), METHOD_S)
    emit(card([("A reader chooses the protocol, the script carries it out", 60, True, FG, 34),
               ("Before the run opens (so at no cost in time) the task's description is read and one of the nine protocols is named. "
                "Word rules decide when the wording is plain. Otherwise one call to a language model, checked against the answer "
                "type and the specimen. No protocol: no run.", 34, False, FG, 34),
               ("\u201cFinde die Mitte einer vollst\u00e4ndigen Unterbrechung in einer Leiterbahn der vierten Metallschicht (M4).\u201d", 34, False, ACC, 8),
               ("rules: abstain  \u2192  model: track-crack  \u2192  practice run on the server: correct, 4.0 s", 34, True, OK, 34),
               ("95 descriptions written by a second model (reworded, terse, other units, Portuguese, German, Spanish, 14 outside "
                "the toolbox): 81 of 81 right, 14 of 14 refused. The rules alone: 46 right, 35 abstained, none wrong.", 34, False, FG, 34),
               ("Added after the scored runs, which took the protocol from the task id.", 30, False, DIM, 0)]), READER_S)
    for k, (task, what, tol, locate) in enumerate(TASKS):
        op, d, r, rows = best[task]
        steps = [str((q.get("detail") or {}).get("why") or "frame") for q in rows if q.get("kind") == "stream"]
        nf = len(glob.glob(os.path.join(d, "frames", "*.png")))
        steps = (steps + ["frame"] * nf)[:nf]
        for i in range(nf):
            last = i == nf - 1
            emit(slide_frame(k, len(TASKS), task, what, tol, locate, op, d, r, rows, i, steps, last), LAST_S if last else FRAME_S)
    lines = [("Result", 64, True, FG, 24)]
    for task, *_ in TASKS:
        op, d, r, rows = best[task]
        t = r["budget"]["server_run"]["wall_used"]
        lines.append((f"{task}\t{r['verdict']['score']:.2f}\t{t:.1f} s\t{op}", 34, False, FG, 2))
    lines += [("", 10, False, FG, 14), (f"Team score {total:.2f} of 9000: about 24 points lost to time, 11 to measurement error.", 38, True, OK, 26),
              ("Checked on unseen seeds after every change (last rehearsal 1350 of 1350) and on about 2500 practice runs on the server.", 30, False, DIM, 10),
              ("Code and laboratory record: semhunt/ (README.md, HANDOFF.md).", 30, False, DIM, 0)]
    shot = sorted(glob.glob(os.path.join(os.path.dirname(out), "leaderboard-*-teams.png")))
    extra = None
    if shot:
        e = Image.open(shot[-1]).convert("RGB")
        e = e.crop((0, 0, e.width, min(e.height, 730)))
        extra = e.resize((600, int(e.height * 600 / e.width)), Image.LANCZOS)
    end = emit(card(lines, extra), END_S)
    with open(os.path.join(tmp, "list.txt"), "a") as f:
        f.write(f"file '{end}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"),
                    "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-crf", "20", "-movflags", "+faststart", out], check=True)
    print(out, n, "slides", tmp)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
