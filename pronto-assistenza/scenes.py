"""Scene complete, adattate al riquadro senza dipendenze aggiuntive a runtime."""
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

    def fit(self, name, width, height):
        source = self.source(name)
        width, height = max(1, width), max(1, height)
        if source.width() <= width and source.height() <= height:
            return source
        candidates = [v for v in self.variants.get(name, [])
                      if v["width"] <= width and v["height"] <= height]
        if candidates:
            variant = max(candidates, key=lambda v: v["width"])
            key = variant["file"]
            make = lambda: tk.PhotoImage(master=self.master, file=str(self.asset_dir / "scenes" / key))
        else:
            # Anche i riquadri molto piccoli conservano tutti i bordi dell'originale.
            factor = math.ceil(max(source.width() / width, source.height() / height))
            key = (name, factor)
            make = lambda: source.subsample(factor)
        if key not in self.cache:
            self.cache[key] = make()
        self.cache.move_to_end(key)
        while len(self.cache) > 8:
            self.cache.popitem(last=False)
        return self.cache[key]


class SceneCanvas(tk.Canvas):
    def __init__(self, parent, images, name, **kwargs):
        super().__init__(parent, bd=0, highlightthickness=0, **kwargs)
        self.images, self.name = images, name
        self.images.source(name)
        self.photo = None
        self.item = self.create_image(0, 0, anchor="center")
        self.bind("<Configure>", self.paint)

    def paint(self, _=None):
        width, height = self.winfo_width(), self.winfo_height()
        if width < 2 or height < 2:
            return
        self.photo = self.images.fit(self.name, width, height)
        self.itemconfigure(self.item, image=self.photo)
        self.coords(self.item, width // 2, height // 2)
