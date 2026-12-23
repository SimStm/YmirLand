"""Turns the raw recordings of record.mjs into the published tutorials: a timelapse (the waits run fast, a step lasts
at least as long as its caption takes to read), the subtitles (SRT to download, WebVTT for the page) and a poster.

Usage: python scripts/tutorials/edit.py [name-lang ...]      (needs ffmpeg; reads and writes out/tutorials/)"""
import json
import re
import subprocess
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "out" / "tutorials"
ACT, SLOW, WAIT, LONGEST = 2.0, 1.2, 7.0, 1.2  # speed of the actions, slowest they get, speed of the waits, seconds a wait lasts at most
LINE = 46


def run(*args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf8", errors="replace")


def zero(raw, crop):
    """The black moment record.mjs shows before the title ends where the log starts."""
    log = run("ffmpeg", "-hide_banner", "-t", "20", "-i", str(raw), "-vf", f"{crop},blackdetect=d=0.25:pix_th=0.05:pic_th=0.99", "-an", "-f", "null", "-").stderr
    found = re.findall(r"black_end:([\d.]+)", log)
    if not found:
        raise SystemExit(f"{raw.name}: no black mark at the start")
    return float(found[-1])


def plan(log):
    """Segments (start, end, speed, freeze after) and cues (start, end, text) in the time of the finished video."""
    steps, parts, cues, now = [], [], [], 0.0
    for at, following in zip(log, log[1:]):
        if at["kind"] in ("title", "step", "outro"):
            steps.append({"text": at.get("text", ""), "parts": []})
        kind = {"title": "hold", "step": "act", "outro": "hold"}.get(at["kind"], at["kind"])
        length = (following["at"] - at["at"]) / 1000
        if length > 0:
            steps[-1]["parts"].append((at["at"] / 1000, length, kind))
    for step in steps:
        need = max(2.2, len(step["text"]) / 17) if step["text"] else 0
        short = {"hold": lambda s: s, "wait": lambda s: min(s / WAIT, LONGEST)}
        fixed = sum(short[k](s) for _, s, k in step["parts"] if k != "act")
        acting = sum(s for _, s, k in step["parts"] if k == "act")
        speed = min(ACT, max(SLOW, acting / max(need - fixed, 0.01))) if acting else ACT
        begin = now
        for start, length, kind in step["parts"]:
            new = length / speed if kind == "act" else short[kind](length)
            parts.append([start, start + length, new, 0.0])
            now += new
        rest = begin + need - now
        if rest > 0 and parts:
            parts[-1][3] = rest
            now += rest
        if step["text"]:
            cues += split(step["text"], begin, now - 0.06)
    return parts, cues, now


def wrap(text):
    """Two balanced lines, or one."""
    if len(text) <= LINE:
        return text
    spaces = [i for i, c in enumerate(text) if c == " "]
    cut = min(spaces, key=lambda i: abs(i - len(text) / 2))
    return text[:cut] + "\n" + text[cut + 1:]


def split(text, start, end):
    """A long caption becomes two cues, cut at a sentence or a comma near the middle."""
    if len(text) <= 2 * LINE:
        return [(start, end, wrap(text))]
    marks = [m.end() for m in re.finditer(r"[.:;,]\s", text)] or [i + 1 for i, c in enumerate(text) if c == " "]
    cut = min(marks, key=lambda i: abs(i - len(text) / 2))
    middle = start + (end - start) * cut / len(text)
    return [(start, middle - 0.04, wrap(text[:cut].strip())), (middle, end, wrap(text[cut:].strip()))]


def stamp(t, comma):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02}{comma}{ms % 1000:03}"


def edit(key):
    info = json.loads((OUT / f"{key}.json").read_text("utf8"))
    raw = OUT / f"{key}.raw.mp4"
    crop = f"crop={info['width']}:{info['height']}:{info['crop'][0]}:{info['crop'][1]}"
    offset = zero(raw, crop)
    parts, cues, total = plan(info["log"])
    terms, clock = [], []
    for start, end, new, freeze in parts:
        terms.append(f"{new / (end - start):.6f}*clip(T-{start:.3f},0,{end - start:.3f})")
        if freeze:
            clock.append(f"{freeze:.3f}*gte(T,{end:.3f})")
    # Timestamps move, frames do not: the fps filter then drops or repeats frames.
    graph = (f"{crop},trim=start={offset:.3f}:end={offset + parts[-1][1]:.3f},setpts=PTS-STARTPTS,"
             f"setpts='({'+'.join(terms + clock)})/TB',fps=60,tpad=stop_mode=clone:stop_duration=0.2,format=yuv420p")
    script = OUT / f"{key}.filter"
    script.write_text(graph, "utf8")
    video = OUT / "final" / f"{info['name']}-{info['lang']}.mp4"
    video.parent.mkdir(exist_ok=True)
    done = run("ffmpeg", "-v", "error", "-y", "-i", str(raw), "-/filter:v", str(script), "-an", "-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "25",
               "-b:v", "0", "-maxrate", "9M", "-bufsize", "18M", "-profile:v", "high", "-g", "120", "-movflags", "+faststart", str(video))
    if done.returncode:
        raise SystemExit(done.stderr[-2000:])
    video.with_suffix(".srt").write_text("".join(f"{i}\n{stamp(a, ',')} --> {stamp(b, ',')}\n{text}\n\n" for i, (a, b, text) in enumerate(cues, 1)), "utf8")
    video.with_suffix(".vtt").write_text("WEBVTT\n\n" + "".join(f"{stamp(a, '.')} --> {stamp(b, '.')}\n{text}\n\n" for a, b, text in cues), "utf8")
    poster = info.get("poster", max(0, total - 5.5))
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{poster:.2f}", "-i", str(video), "-frames:v", "1", "-q:v", "3", str(video.with_suffix(".jpg")))
    seconds = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)).stdout)
    if abs(seconds - total) > 0.6:
        raise SystemExit(f"{key}: {seconds:.1f} s, planned {total:.1f} s")
    print(f"{video.name}: {seconds:.1f} s, {video.stat().st_size / 1e6:.1f} MB, {len(cues)} captions")


if __name__ == "__main__":
    for key in sys.argv[1:] or sorted(p.name[:-8] for p in OUT.glob("*.raw.mp4")):
        edit(key)
