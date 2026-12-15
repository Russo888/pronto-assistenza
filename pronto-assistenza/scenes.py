"""Sfondi proporzionali a pieno riquadro e anteprima dell'illustrazione completa."""
from collections import OrderedDict
import json
import math
import tkinter as tk


class SceneImages:
    def __init__(self, master, asset_dir):
        self.master = master
        self.asset_dir = asset_dir
        self.originals = {}
        self.cache = OrderedDict()
        manifest = asset_dir / "scenes" / "index.json"
        self.variants = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}

    def source(self, name):
        if name not in self.originals:
            file = self.asset_dir / "originals" / name
            if not file.exists():
                file = self.asset_dir / name
            self.originals[name] = tk.PhotoImage(master=self.master, file=str(file))
        return self.originals[name]

    def fit(self, name, width, height, *, cover=True):
        source = self.source(name)
        width, height = max(1, width), max(1, height)
        # Tk ingrandisce solo di fattori interi. Per un monitor ad alta densità
        # scegliamo la variante più vicina PRIMA dello zoom, per limitare il ritaglio.
        ratio = (max if cover else min)(width / source.width(), height / source.height())
        zoom = max(1, math.ceil(ratio))
        variants = self.variants.get(name, [])
        if cover:
            candidates = (v for v in variants if v["width"] * zoom >= width and v["height"] * zoom >= height)
            variant = min(candidates, key=lambda v: v["width"], default=None)
        else:
            candidates = (v for v in variants if v["width"] * zoom <= width and v["height"] * zoom <= height)
            variant = max(candidates, key=lambda v: v["width"], default=None)
            if source.width() * zoom <= width and source.height() * zoom <= height:
                variant = None
            elif ratio >= 1 and (not variant or variant["width"] * zoom < source.width()):
                return source

        sample = math.ceil(1 / ratio) if not cover and not variant and ratio < 1 else 1
        if not variant and zoom == sample == 1:
            return source
        key = (name, variant["file"] if variant else None, zoom, sample)
        if key not in self.cache:
            photo = source
            if variant:
                photo = tk.PhotoImage(master=self.master, file=str(self.asset_dir / "scenes" / variant["file"]))
            if zoom > 1:
                photo = photo.zoom(zoom)
            elif sample > 1:
                photo = photo.subsample(sample)
            self.cache[key] = photo
        self.cache.move_to_end(key)
        while len(self.cache) > 3:
            self.cache.popitem(last=False)
        return self.cache[key]


class SceneCanvas(tk.Canvas):
    def __init__(self, parent, images, name, *, cover=True, **kwargs):
        super().__init__(parent, bd=0, highlightthickness=0, **kwargs)
        self.images, self.name = images, name
        self.cover = cover
        self.images.source(name)
        self.photo = None
        self.item = self.create_image(0, 0, anchor="center")
        self.bind("<Configure>", self.paint)

    def paint(self, _=None):
        width, height = self.winfo_width(), self.winfo_height()
        if width < 2 or height < 2:
            return
        self.photo = self.images.fit(self.name, width, height, cover=self.cover)
        self.itemconfigure(self.item, image=self.photo)
        self.coords(self.item, width // 2, height // 2)
