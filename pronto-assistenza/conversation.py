"""Personaggi e nuvolette leggibili, con pagine di testo al posto dello scroll."""
from collections import OrderedDict
import json
import tkinter as tk
from tkinter import font as tkfont
from scenes import SceneCanvas

BG = '#182C39'
INK = '#182C39'
PAPER = '#FFF5E3'
TEAL = '#71DCCD'


def character_id(speaker):
    name = speaker.split('·')[0].strip().lower()
    return 'tecnico' if name == 'tu' else name


class CharacterImages:
    def __init__(self, master, directory):
        self.master, self.directory = master, directory
        self.variants = json.loads((directory / 'index.json').read_text(encoding='utf-8'))
        self.cache = OrderedDict()

    def fit(self, speaker, width, height):
        key = character_id(speaker)
        candidates = [v for v in self.variants[key] if v['width'] <= width and v['height'] <= height]
        variant = max(candidates, key=lambda v: v['height']) if candidates else self.variants[key][0]
        filename = variant['file']
        if filename not in self.cache:
            self.cache[filename] = tk.PhotoImage(master=self.master, file=str(self.directory / filename))
        self.cache.move_to_end(filename)
        while len(self.cache) > 18:
            self.cache.popitem(last=False)
        return self.cache[filename]


class DialoguePanel(tk.Frame):
    def __init__(self, parent, images, speaker, text, next_label=None, command=None,
                 scene_images=None, scene_name='workshop.png'):
        super().__init__(parent, bg=BG)
        self.images, self.speaker, self.text = images, speaker, text
        self.next_label, self.command = next_label, command
        self.page = 0
        self.pages = []
        self.photo = None
        self.font = tkfont.Font(self, family='Segoe UI', size=12)
        self.canvas = SceneCanvas(self, scene_images, scene_name, bg='#101E29', width=1, height=1)
        self.canvas.pack(fill='both', expand=True)
        self.controls = controls = tk.Frame(self.canvas, bg=PAPER)
        self.counter = tk.Label(controls, bg=PAPER, fg='#546B6C', font=('Segoe UI', 9))
        self.counter.pack(side='left')
        self.back = tk.Button(controls, text='‹', command=self.previous, bg='#203A47', fg='white',
                              bd=0, padx=10, pady=5, takefocus=True)
        self.next = tk.Button(controls, command=self.advance, bg=TEAL, fg=INK, bd=0,
                              padx=10, pady=5, font=('Segoe UI', 10, 'bold'), takefocus=True,
                              wraplength=230, cursor='hand2')
        self.canvas.bind('<Configure>', self.paint)

    def lines(self, width):
        result = []
        for paragraph in self.text.split('\n'):
            line = ''
            for word in paragraph.split():
                candidate = (line + ' ' + word).strip()
                if line and self.font.measure(candidate) > width:
                    result.append(line)
                    line = word
                else:
                    line = candidate
            result.append(line)
        return result

    def paint(self, _=None):
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        if w < 60 or h < 70:
            return
        SceneCanvas.paint(self.canvas)
        self.canvas.delete('conversation')
        scene_left, scene_top, scene_right, scene_bottom = self.canvas.bbox(self.canvas.item)
        scene_width = scene_right - scene_left
        scene_height = scene_bottom - scene_top
        portrait_size = min(512, int(scene_width * .43), int(scene_height * .88))
        self.photo = self.images.fit(self.speaker, portrait_size, portrait_size)
        self.portrait_item = self.canvas.create_image(scene_left + 4, scene_bottom,
            image=self.photo, anchor='sw', tags='conversation')
        left = max(12, scene_left + int(scene_width * .31))
        right = min(w - 18, max(left + 350, scene_left + int(scene_width * .94)))
        top = max(10, scene_top + 14)
        maximum_height = min(240, max(150, int(scene_height * .60)), h-top-12)
        text_width = max(60, right - left - 40)
        line_height = self.font.metrics('linespace')
        lines = self.lines(text_width)
        needs_controls = bool(self.command) or 60 + len(lines)*line_height > maximum_height
        reserved = 100 if needs_controls else 60
        lines_per_page = max(1, int((maximum_height-reserved)//line_height))
        self.pages = ['\n'.join(lines[i:i + lines_per_page]) for i in range(0, len(lines), lines_per_page)] or ['']
        self.page = min(self.page, len(self.pages)-1)
        bubble_height = min(maximum_height, max(95, reserved + min(lines_per_page,len(lines))*line_height))
        bottom = top + bubble_height
        radius = 38
        points = [left+radius,top, right-radius,top, right,top, right,top+radius,
                  right,bottom-radius, right,bottom, right-radius,bottom, left+radius,bottom,
                  left,bottom, left,bottom-radius, left,top+radius, left,top]
        self.bubble_item = self.canvas.create_polygon(points, smooth=True, splinesteps=12,
            fill=PAPER, outline=INK, width=3, tags='conversation')
        tail_y = min(bottom-38, top+70)
        self.canvas.create_polygon(left+2,tail_y, left-26,tail_y+35, left+2,tail_y+23,
                                   fill=PAPER, outline=INK, width=3, tags='conversation')
        self.canvas.create_line(left+2,tail_y+2,left+2,tail_y+21,fill=PAPER,width=5, tags='conversation')
        display_name = 'TU · TECNICO' if self.speaker == 'TU' else self.speaker.split('·')[0].strip()
        self.name_item = self.canvas.create_text(left+20, top+14, anchor='nw', text=display_name,
            font=('Segoe UI',11,'bold'), fill='#27675F', width=text_width, tags='conversation')
        self.text_item = self.canvas.create_text(left+20, top+41, anchor='nw', text=self.pages[self.page],
            font=self.font, fill=INK, width=text_width, tags='conversation')
        self.counter.configure(text=f'{self.page+1}/{len(self.pages)}' if len(self.pages)>1 else '')
        self.back.pack_forget()
        self.next.pack_forget()
        if self.page:
            self.back.pack(side='left', padx=5)
        if self.page < len(self.pages)-1:
            self.next.configure(text='Continua il testo ›')
            self.next.pack(side='right')
        elif self.command:
            self.next.configure(text=self.next_label)
            self.next.pack(side='right')
        self.controls_y = bottom-42 if needs_controls else bottom-12
        if needs_controls:
            self.canvas.create_window(left+20, self.controls_y, anchor='nw', window=self.controls,
                                      width=max(1, right-left-40), height=32, tags='conversation')

    def advance(self):
        if self.page < len(self.pages)-1:
            self.page += 1
            self.paint()
        elif self.command:
            self.command()

    def previous(self):
        self.page = max(0, self.page-1)
        self.paint()
