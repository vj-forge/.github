"""Makes the pictures of the VJ Forge page: profile/banner.webp and brand/logo.png.

  python brand/build.py C:/ps1-engine      (the folder of https://github.com/vj-forge/ps1-engine)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[1] / "ps1-engine"), str(HERE / "forge")]

from PIL import Image  # noqa: E402
from ps1engine import play  # noqa: E402
from ps1engine.video import ffmpeg  # noqa: E402
from scene import Badge, Forge  # noqa: E402


def banner(out):
    scene = Forge()
    scene.width, scene.height = 576, 192
    with tempfile.TemporaryDirectory() as t:
        for i, (_, picture) in enumerate(play(scene, only=[3 + n / 15 for n in range(45)])):
            Image.fromarray(picture).save("%s/%03d.png" % (t, i))
        subprocess.run([ffmpeg(), "-y", "-v", "error", "-framerate", "15", "-i", t + "/%03d.png", "-vf", "scale=1152:-1:flags=neighbor",
                        "-c:v", "libwebp_anim", "-lossless", "1", "-compression_level", "6", "-loop", "0", str(out)], check=True)


def logo(out):
    picture = next(p for _, p in play(Badge(), only=[0]))
    Image.fromarray(picture).resize((500, 500), Image.NEAREST).save(out)


if __name__ == "__main__":
    (HERE.parent / "profile").mkdir(exist_ok=True)
    banner(HERE.parent / "profile" / "banner.webp")
    logo(HERE / "logo.png")
