"""A synthetic voice for a draft of a narrated video (ElevenLabs), until the real take is recorded.

    python scripts/voice_draft.py submission/3.3/narration.md runs/voice/3.3 [--voice Will] [--model eleven_multilingual_v2]

Reads the segments of a narration script (as ``make_video_narrated.py --script`` writes it), asks ElevenLabs for
one clip per segment and writes, into the output folder, ``narration.wav`` and ``timing.json`` ({segment id:
seconds}), which ``make_video_narrated.py --timing ... --audio ...`` takes. Clips are cached by text, voice and
model, so a second run with the same script spends no credits.

The key is read from ELEVENLABS_API_KEY or ~/.config/elevenlabs/api_key and is never printed. The narration text is
sent to ElevenLabs; nothing else is.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path

import numpy as np

SR = 44100
LEAD, TAIL, LAST_TAIL = 0.25, 0.55, 1.5          # silence around each segment's speech [s]
# how to write a few things so that the voice says them as a person would
SAY = [(r"\bSEM\b", "S E M"), (r"\b3\.3\b", "three point three"), (r"\b3\.2\b", "three point two"), (r"\bits id\b", "its I D"),
       (r"\b8965\b", "8,965"), (r"\b1350\b", "1,350")]


def segments(md: str) -> list[tuple[str, str]]:
    out = []
    for m in re.finditer(r"^\*\*(\w+)\*\* \([^\n]*\)\n\n([^\n]+)\n", md, re.M):
        out.append((m.group(1), m.group(2).strip()))
    return out


def spoken(text: str) -> str:
    for a, b in SAY:
        text = re.sub(a, b, text)
    return text


def eleven(path: str, body: dict | None = None) -> dict:
    kf = Path.home() / ".config" / "elevenlabs" / "api_key"
    key = os.environ.get("ELEVENLABS_API_KEY") or (kf.read_text().strip() if kf.exists() else "")
    if not key:
        sys.exit("no ElevenLabs key: set ELEVENLABS_API_KEY or put it in ~/.config/elevenlabs/api_key")
    req = urllib.request.Request("https://api.elevenlabs.io/v1/" + path, data=json.dumps(body).encode() if body else None,
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=180) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs refused the request ({e.code}): {e.read()[:300].decode(errors='replace')}")


def read_wav(p: Path) -> np.ndarray:
    with wave.open(str(p)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("out")
    ap.add_argument("--voice", default="Will", help="ElevenLabs voice, by the start of its name")
    ap.add_argument("--model", default="eleven_multilingual_v2")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    segs = [(sid, spoken(t)) for sid, t in segments(Path(a.script).read_text())]
    if not segs:
        sys.exit("no segments found in " + a.script)
    vid, parts, timing = None, [], {}
    for i, (sid, text) in enumerate(segs):
        tag = hashlib.sha1(f"{a.voice}|{a.model}|{text}".encode()).hexdigest()[:12]
        mp3, meta = out / f"el_{tag}.mp3", out / f"el_{tag}.json"
        if not (mp3.exists() and meta.exists()):
            if vid is None:
                vid = next((v["voice_id"] for v in eleven("voices")["voices"] if v["name"].lower().startswith(a.voice.lower())), None)
                if vid is None:
                    sys.exit(f"no ElevenLabs voice whose name starts with {a.voice!r}")
            body = {"text": text, "model_id": a.model}
            if i > 0:
                body["previous_text"] = segs[i - 1][1]
            if i < len(segs) - 1:
                body["next_text"] = segs[i + 1][1]
            r = eleven(f"text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128", body)
            mp3.write_bytes(base64.b64decode(r["audio_base64"]))
            meta.write_text(json.dumps(r["alignment"]))
        al = json.loads(meta.read_text())
        wav = out / f"seg_{sid}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(wav)], check=True)
        x = read_wav(wav)
        t0 = max(0.0, al["character_start_times_seconds"][0] - 0.03)
        t1 = min(len(x) / SR, al["character_end_times_seconds"][-1] + 0.15)
        x = x[int(t0 * SR):int(t1 * SR)]
        tail = LAST_TAIL if i == len(segs) - 1 else TAIL
        d = round((LEAD + len(x) / SR + tail) * 10) / 10                      # the picture runs at 10 frames a second
        seg = np.zeros(int(round(d * SR)), np.int16)
        seg[int(LEAD * SR):int(LEAD * SR) + len(x)] = x
        parts.append(seg); timing[sid] = d
        print(f"{sid:10s} {len(text.split()):3d} words  {len(x) / SR:5.1f} s spoken  segment {d:5.1f} s")
    with wave.open(str(out / "narration.wav"), "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(parts).tobytes())
    (out / "timing.json").write_text(json.dumps(timing, indent=1))
    print("total %.1f s -> %s" % (sum(timing.values()), out / "narration.wav"))


if __name__ == "__main__":
    main()
