"""Importa i personaggi generati e prepara dimensioni PNG per Tkinter."""
import json
from pathlib import Path
from PIL import Image

DEST = Path(__file__).resolve().parents[1] / 'assets' / 'characters'

def main():
    originals = DEST / 'originals'
    originals.mkdir(parents=True, exist_ok=True)
    prompts = json.loads((DEST / 'prompts.json').read_text(encoding='utf-8'))
    manifest = {}
    for spec in prompts['characters']:
        name = spec['id']
        original = originals / (name + '.png')
        if not original.exists():
            raise FileNotFoundError(f'Originale del personaggio mancante: {original}')
        with Image.open(original) as image:
            assert image.mode == 'RGBA' and image.getextrema()[3][0] == 0, name
            manifest[name] = []
            for size in [64, 80, 96, 112, 128, 144, 160, 192, 224, 256, 320, 384, 512]:
                variant = image.copy()
                variant.thumbnail((size, size), Image.Resampling.LANCZOS)
                filename = f'{name}-{size}.png'
                variant.save(DEST / filename)
                manifest[name].append(dict(file=filename, width=variant.width, height=variant.height))
    (DEST / 'index.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(f'Pronti {len(manifest)} personaggi trasparenti con varianti per il gioco.')

if __name__ == '__main__':
    main()
