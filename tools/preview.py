"""Create responsive previews for inline installation photos, preserving full sources for lightboxes."""
from pathlib import Path
from PIL import Image, ImageOps
import re, os
os.chdir(Path(__file__).resolve().parents[1])
cache = {}
def preview(match):
    tag = match[0]
    source = re.search(r'\bsrc="/?([^"/]+\.(?:jpg|webp))"', tag, re.I)
    if not source or 'srcset=' in tag or 'loading="lazy"' not in tag:
        return tag
    name = source[1]
    if name not in cache:
        image = ImageOps.exif_transpose(Image.open(name))
        width = image.width
        if width < 690 or Path(name).stat().st_size < 72000:
            return tag
        image.thumbnail((560, 760), Image.Resampling.LANCZOS)
        target = Path('project-images') / (Path(name).stem + '-small.webp')
        image.save(target, quality=85, method=4)
        cache[name] = f'/{target.as_posix()} {image.width}w, /{name} {width}w'
    size = '(max-width: 720px) 48vw, 300px' if page.stem == 'colors' else '(max-width: 720px) 95vw, (max-width: 1200px) 50vw, 460px'
    return tag.replace('<img ', f'<img srcset="{cache[name]}" sizes="{size}" ', 1)


for page in sorted(Path('.').glob('*.html')):
    if page.stem.startswith(('index', 'project-', 'color-')):
        continue
    old = page.read_text(encoding='utf8')
    new = re.sub(r'<img\s[^>]+>', preview, old)
    if old != new:
        page.write_text(new, encoding='utf8', newline='\n')
print(len(cache), 'responsive photos')
