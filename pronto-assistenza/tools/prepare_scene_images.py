"""Prepara copie complete a varie dimensioni. Pillow serve solo allo sviluppo."""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "assets" / "scenes"
WIDTHS = list(range(256, 1025, 64)) + [1152, 1280, 1440, 1600]


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for source in sorted((ROOT / "assets" / "originals").glob("*.png")):
        variants = []
        with Image.open(source) as image:
            for width in WIDTHS:
                if width >= image.width:
                    continue
                height = round(image.height * width / image.width)
                filename = f"{source.stem}-{width}.png"
                image.resize((width, height), Image.Resampling.LANCZOS).save(DEST / filename)
                variants.append({"file": filename, "width": width, "height": height})
        manifest[source.name] = variants
    (DEST / "index.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Preparate {sum(map(len, manifest.values()))} immagini complete per {len(manifest)} scene.")


if __name__ == "__main__":
    main()
