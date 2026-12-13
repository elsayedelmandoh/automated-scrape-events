"""Record the scraper's real output as a short silent demo video.

    python scripts/make_demo_video.py

It runs `python -m scraper.cli`, captures what it prints, and renders those lines into
a terminal window frame by frame, piped straight into ffmpeg. Nothing in the video is
typed by hand: the text is the run's own stdout.
"""
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs/demo/events-demo.mp4")
TRANSCRIPT = os.path.join(ROOT, "docs/demo/events-demo-transcript.txt")
W, H, FPS = 1280, 720, 24
BG = (18, 24, 32)
BAR = (30, 38, 48)
FG = (226, 232, 240)
DIM = (148, 163, 184)
ACCENT = (94, 234, 212)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def run_cli():
    env = dict(os.environ, PYTHONUNBUFFERED="1")
    p = subprocess.run([sys.executable, "-m", "scraper.cli"], cwd=ROOT,
                       capture_output=True, text=True, env=env, timeout=300)
    text = p.stdout + (("\n" + p.stderr) if p.stderr.strip() else "")
    return text.rstrip("\n")


def frame(lines, visible, title):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 34], fill=BAR)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([14 + i * 22, 12, 26 + i * 22, 24], fill=col)
    f_title = ImageFont.truetype(FONT, 15)
    d.text((W / 2 - d.textlength(title, font=f_title) / 2, 10), title, font=f_title, fill=DIM)
    f = ImageFont.truetype(FONT, 17)
    fb = ImageFont.truetype(FONT_BOLD, 17)
    y = 58
    for line in lines[:visible]:
        colour = FG
        font = f
        if line.startswith("scraping") or line.startswith("checking"):
            colour, font = ACCENT, fb
        elif line.startswith("  "):
            colour = DIM
        d.text((26, y), line, font=font, fill=colour)
        y += 24
    return img


def main():
    text = run_cli()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(TRANSCRIPT, "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    lines = text.splitlines()
    if not shutil.which("ffmpeg"):
        print("ffmpeg not found")
        return 1
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", OUT]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    title = "python -m scraper.cli"
    # reveal one line every two frames, then hold the finished output for two seconds
    for visible in range(1, len(lines) + 1):
        img = frame(lines, visible, title)
        for _ in range(6):
            proc.stdin.write(img.tobytes())
    final = frame(lines, len(lines), title)
    for _ in range(FPS * 3):
        proc.stdin.write(final.tobytes())
    proc.stdin.close()
    proc.wait()
    print(f"wrote {OUT} ({os.path.getsize(OUT) / 1024:.0f} KB, {len(lines)} lines, "
          f"{(len(lines) * 2 + FPS * 2) / FPS:.1f}s)")
    print(f"wrote {TRANSCRIPT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
