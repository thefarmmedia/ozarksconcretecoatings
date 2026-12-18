"""Non-generative crop for OCC's known square Facebook export. Fail closed on other layouts."""
from pathlib import Path
import shutil
import subprocess
from PIL import Image


def matches_brand(path):
    with Image.open(path) as im:
        if im.width != im.height or im.width < 900 or im.getexif().get(274, 1) != 1:
            return False
        rgb = im.convert("RGB")
        def pixel(x, y):
            return rgb.getpixel((round(x * im.width / 1280), round(y * im.height / 1280)))
        for y in (1138, 1237):
            red, green, blue = pixel(1196, y)
            if red < 120 or red - max(green, blue) < 85:
                return False
        return (all(max(pixel(x, y)) < 85 for x, y in
                    [(1196,1163),(1195,1222),(917,1175),(1140,1205)])
                and min(pixel(900,1175)) > 155 and min(pixel(1110,1237)) > 175)


def stage_crops(files, destination, base):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not files or not all(map(matches_brand, files)):
        return False
    destination = Path(destination)
    destination.mkdir(exist_ok=True, parents=True)
    for index, source in enumerate(files, 1):
        with Image.open(source) as im:
            width = im.width
        height = 2 * int(width * 1104 / 1280 / 2)
        stem = destination / f"{base}-{index:02}"
        for suffix, options in [
            (".jpg", ["-q:v","1","-pix_fmt","yuvj444p"]),
            (".webp", ["-c:v","libwebp","-quality","90"]),
        ]:
            target = stem.with_suffix(suffix)
            if target.exists():
                raise FileExistsError(target)
            subprocess.run([ffmpeg,"-nostdin","-loglevel","error","-n","-i",str(source),
                            "-vf",f"crop={width}:{height}:0:0","-frames:v","1",
                            *options,str(target)], check=True,timeout=45)
            with Image.open(target) as image:
                image.load()
                if image.size != (width, height):
                    raise ValueError("Unexpected crop dimensions")
    return True
