"""Burn the Wondoodle watermark (Play Buddy + "wondoodle") into a video.

The mark sits in the top-left corner, clear of the Reels/Shorts buttons on
the right and the caption area at the bottom. Output is upscaled to
1080 wide so the watermark stays crisp.

    python scripts/wondoodle_watermark.py input.mp4 output.mp4 [--opacity 0.85]
"""
import argparse
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wondoodle_logo as L  # noqa: E402


def watermark_png(path, k=1.0, opacity=0.85):
    """Transparent PNG of the mark; k scales it (1.0 = sized for a 1080-wide frame)."""
    icon = L.buddy(int(118 * k))
    font = ImageFont.truetype(L.BLACK, int(44 * k))
    tb = font.getbbox("wondoodle")
    w = int(icon.width + 6 * k + (tb[2] - tb[0]) + 40 * k)
    h = int(icon.height + 20 * k)
    mark = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mark.alpha_composite(icon, (0, (h - icon.height) // 2))
    d = ImageDraw.Draw(mark)
    tx = icon.width + int(2 * k) - tb[0]
    ty = (h - (tb[3] - tb[1])) // 2 - tb[1]
    d.text((tx, ty), "wondoodle", font=font, fill=(255, 255, 255))
    # soft dark shadow so it reads on bright sky and dark scenes alike
    a = mark.split()[3]
    sh = Image.new("RGBA", mark.size, (10, 5, 25, 0))
    sh.putalpha(a.point(lambda p: int(p * 0.55)).filter(ImageFilter.GaussianBlur(5 * k)))
    out = Image.new("RGBA", (w + int(8 * k), h + int(8 * k)), (0, 0, 0, 0))
    out.alpha_composite(sh, (int(3 * k), int(4 * k)))
    out.alpha_composite(mark)
    out.putalpha(out.split()[3].point(lambda p: int(p * opacity)))
    out.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--opacity", type=float, default=0.85)
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--margin", type=int, default=34)
    args = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        png = os.path.join(tmp, "wm.png")
        vw, vh = map(int, subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height", "-of", "csv=p=0", args.input],
            capture_output=True, text=True, check=True).stdout.split(",")[:2])
        # size the mark by the frame's short side so 16:9 gets the same look as 9:16
        k = min(args.width, args.width * vh / vw) / 1080
        watermark_png(png, k, args.opacity)
        m = int(args.margin * k)
        top = int(m * (2.2 if vh > vw else 1.0))
        fc = (f"[0:v]scale={args.width}:-2:flags=lanczos,setsar=1[v];"
              f"[v][1:v]overlay={m}:{top}:format=auto,format=yuv420p[out]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", args.input, "-i", png,
                        "-filter_complex", fc, "-map", "[out]", "-map", "0:a?",
                        "-c:v", "libx264", "-crf", "18", "-preset", "slow",
                        "-c:a", "copy", "-movflags", "+faststart", args.output], check=True)


if __name__ == "__main__":
    main()
