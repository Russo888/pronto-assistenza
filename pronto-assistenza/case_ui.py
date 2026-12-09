"""Scena con personaggio e fumetto, risposte in basso senza scorrimento."""
import tkinter as tk
from content import CASES
from conversation import DialoguePanel

BG, PANEL, CARD = '#101E29', '#182C39', '#203A47'
INK, MUTED, TEAL, GOLD = '#F5F1E8', '#A9BEC7', '#71DCCD', '#FFBF69'
LOCATIONS = ['Casa di Rosa', 'Bottega di Carlo', 'Laboratorio · assistenza da remoto', 'Officina Forma · ufficio']


class CaseInterface:
    def build_case(self):
        c, state = self.game.case, self.game.state
        self.main.grid_rowconfigure(0, weight=1)
        self.main.grid_rowconfigure(1, weight=0)
        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_propagate(False)
        self.location = 'Laboratorio · intervento concluso' if self.game.complete else LOCATIONS[self.game.index]
        image = 'workshop.png' if self.game.complete else c['image']
        speaker, text, next_label, command = self.conversation_state()
        self.dialogue = DialoguePanel(self.main, self.character_images, speaker, text, next_label, command,
                                      scene_images=self.scene_images, scene_name=image)
        self.dialogue.grid(row=0, column=0, sticky='nsew')
        self.scene_canvas = self.dialogue.canvas

        work = tk.Frame(self.main, bg=PANEL)
        work.grid(row=1, column=0, sticky='ew', pady=(5,0))
        work.columnconfigure(0, weight=1)
        self.decision_controls = []
        self.work_footer = tk.Frame(work, bg=PANEL)
        self.work_footer.grid(row=1, column=0, sticky='ew', padx=16, pady=(0,8))
        body = tk.Frame(work, bg=PANEL, padx=16, pady=8)
        body.grid(row=0, column=0, sticky='ew')
        if self.result:
            self.build_result(body)
        elif state['intro'] < len(c['intro']):
            self.build_intro(body)
        elif self.game.complete:
            self.build_complete(body)
        else:
            if self.active_tab == 'action':
                self.build_action(body)
            elif self.active_tab == 'evidence':
                self.build_evidence(body)
            else:
                self.build_replay(body)

    def conversation_state(self):
        c, state = self.game.case, self.game.state
        if self.result:
            return 'MARTA · COLLEGA', self.result[1], None, None
        if state['intro'] < len(c['intro']):
            speaker, text = c['intro'][state['intro']]
            label = "Apri l'intervento" if state['intro'] == len(c['intro'])-1 else 'Continua la conversazione'
            return speaker, text, label, self.next_intro
        if self.game.complete:
            return c['intro'][0][0], c['outro'].split(':',1)[-1].strip(' «»'), None, None
        if self.active_tab == 'dialogue':
            speaker, text = c['intro'][self.replay_index]
            return speaker, text, 'Battuta successiva', self.next_replay
        if self.feedback:
            return 'MARTA · COLLEGA', self.feedback[1], 'Rileggi la domanda', self.clear_feedback
        return 'TU', self.game.current['question'], None, None

    def clear_feedback(self):
        self.remember_draft()
        self.feedback=None
        self.render()

    def build_intro(self, body):
        c = self.game.case
        self.label(body, f"{self.game.index+1:02d} / {c['title']}", 17, GOLD, True).pack(fill='x')
        self.paragraph(body, c['goal'], 11).pack_configure(pady=(4,0))
        self.label(self.work_footer, f"Conversazione {self.game.state['intro']+1} di {len(c['intro'])} · Prosegui dalla nuvoletta", 10, MUTED).pack(side='left')

    def next_intro(self):
        self.game.state['intro'] = min(len(self.game.case['intro']), self.game.state['intro']+1)
        self.game.save()
        self.render()

    def tab(self, key):
        self.remember_draft()
        self.active_tab = key
        self.render()

    def next_replay(self):
        self.replay_index = (self.replay_index + 1) % len(self.game.case['intro'])
        self.render()

    def build_replay(self, body):
        self.label(body, 'Rileggi una battuta', 15, GOLD, True).pack(fill='x', pady=(0,5))
        grid = self.answer_grid(body)
        for i, (speaker, _) in enumerate(self.game.case['intro']):
            self.place_answer(self.button(grid, f'{i+1}. {speaker}', lambda j=i: self.select_replay(j),
                              primary=i==self.replay_index, pady=5), i)
        self.button(self.work_footer, 'Torna alla decisione', lambda: self.tab('action'), primary=True, pady=6).pack(side='right')

    def select_replay(self, index):
        self.replay_index = index
        self.render()

    def remember_draft(self):
        key = (self.game.index, self.game.state['step'])
        if self.active_tab != 'action' or getattr(self, 'input_stage', None) != key:
            return
        kind = self.game.current.get('kind','choice') if self.game.current else ''
        if kind == 'code':
            self.drafts[key] = self.code.get()
        elif kind == 'multi':
            self.drafts[key] = [v.get() for v in self.checks]
        elif kind == 'timeline':
            self.drafts[key] = list(self.timeline)

    def tracked_button(self, parent, text, command, **kw):
        button = self.button(parent, text, command, **kw)
        self.decision_controls.append(button)
        return button

    def answer_grid(self, parent):
        grid = tk.Frame(parent, bg=PANEL)
        grid.pack(fill='x', pady=(5,0))
        for column in range(2):
            grid.columnconfigure(column, weight=1, uniform='answers')
        return grid

    def place_answer(self, control, index):
        control.grid(row=index//2, column=index%2, sticky='nsew', padx=(0,5) if index%2==0 else (5,0), pady=3)
        control.bind('<Configure>', lambda e,w=control: w.configure(wraplength=max(100,e.width-44)))

    def build_action(self, body):
        s = self.game.current
        key = (self.game.index, self.game.state['step'])
        draft = self.drafts.get(key)
        self.input_stage = None
        heading = tk.Frame(body,bg=PANEL)
        heading.pack(fill='x')
        self.label(heading, s['title'], 15, GOLD, True).pack(side='left')
        self.label(heading, f"PASSAGGIO {key[1]+1}/{len(self.game.case['stages'])} · {self.game.score()}/100",
                   9, TEAL, True).pack(side='right')
        missing = self.game.missing()
        if missing:
            self.label(body, 'Prima di rispondere, consulta queste prove:', 10, MUTED).pack(fill='x', pady=(3,0))
            grid = self.answer_grid(body)
            position = 0
            for evidence_id, title, _, _ in self.game.case['evidence']:
                if evidence_id in missing:
                    b = self.tracked_button(grid, 'Apri: '+title, lambda k=evidence_id: self.read_evidence(k), wrap=430, pady=8)
                    self.place_answer(b,position)
                    position += 1
        else:
            self.input_stage = key
            kind = s.get('kind','choice')
            if kind == 'choice':
                grid = self.answer_grid(body)
                for i, option in enumerate(s['choices']):
                    b = self.tracked_button(grid, option['label'], lambda j=i: self.submit(j), wrap=430, pady=8, padx=12)
                    self.place_answer(b,i)
            elif kind == 'code':
                self.code = tk.StringVar(value=draft or '')
                row=tk.Frame(body,bg=PANEL)
                row.pack(fill='x',pady=12)
                self.label(row, 'Codice fittizio di recupero', 11, MUTED).pack(side='left',padx=(0,16))
                entry = tk.Entry(row, textvariable=self.code, bg=BG, fg=INK, insertbackground=TEAL, width=14,
                                 font=('Consolas',22), bd=0, highlightthickness=2, highlightbackground=TEAL)
                entry.pack(side='left', fill='x', expand=True, ipady=5, padx=(0,16))
                entry.bind('<Return>', lambda e: self.submit(self.code.get()))
                self.decision_controls.append(entry)
                self.tracked_button(row,'Verifica il codice',lambda: self.submit(self.code.get()),primary=True).pack(side='right')
            elif kind == 'multi':
                self.checks = []
                grid = self.answer_grid(body)
                for i, text in enumerate(s['options']):
                    variable = tk.BooleanVar(value=draft[i] if draft else False)
                    self.checks.append(variable)
                    cb = tk.Checkbutton(grid, text=text, variable=variable, bg=CARD, fg=INK, selectcolor=BG,
                                        activebackground=CARD, activeforeground=TEAL, anchor='w', justify='left',
                                        wraplength=430, padx=8, pady=5, font=('Segoe UI',11), takefocus=True)
                    self.place_answer(cb,i)
                    self.decision_controls.append(cb)
                self.tracked_button(self.work_footer,'Conferma il piano',lambda:self.submit([i for i,v in enumerate(self.checks) if v.get()]),
                                    primary=True,pady=6).pack(side='right')
            elif kind == 'timeline':
                self.timeline = list(draft or s['initial'])
                self.timeline_selected = 0
                self.timeline_frame = self.answer_grid(body)
                self.timeline_buttons = []
                for i in range(len(self.timeline)):
                    b=self.tracked_button(self.timeline_frame,'',lambda j=i:self.select_event(j),wrap=430,pady=7,padx=10,size=11)
                    self.place_answer(b,i)
                    self.timeline_buttons.append(b)
                self.fill_timeline(0)
                row=tk.Frame(self.work_footer,bg=PANEL)
                row.pack(side='right')
                self.tracked_button(row,'Sposta su',lambda:self.move_event(-1),pady=6).pack(side='left',fill='x',expand=True,padx=(0,3))
                self.tracked_button(row,'Sposta giù',lambda:self.move_event(1),pady=6).pack(side='left',fill='x',expand=True)
                self.tracked_button(row,'Verifica la cronologia',lambda:self.submit(self.timeline),primary=True,pady=6).pack(side='right',padx=(8,0))
        self.button(self.work_footer,'Chiedi un indizio (−5)',self.hint,size=10,pady=6).pack(side='left')

    def select_event(self,index):
        self.fill_timeline(index)

    def fill_timeline(self, selection):
        self.timeline_selected=selection
        for i,(button,event) in enumerate(zip(self.timeline_buttons,self.timeline)):
            button.configure(text=f"{i+1}. {self.game.current['events'][event]}",
                             bg=TEAL if i==selection else CARD,fg=BG if i==selection else INK)

    def move_event(self, direction):
        i=self.timeline_selected
        j=i+direction
        if 0<=j<len(self.timeline):
            self.timeline[i],self.timeline[j]=self.timeline[j],self.timeline[i]
            self.fill_timeline(j)

    def read_evidence(self,key):
        self.remember_draft()
        self.game.read(key)
        self.selected_evidence=key
        self.active_tab='evidence'
        self.render()

    def build_evidence(self,body):
        body.configure(height=245)
        body.grid_propagate(False)
        body.columnconfigure(0, minsize=250)
        body.columnconfigure(1,weight=1)
        body.rowconfigure(0,weight=1)
        grid=tk.Frame(body,bg=PANEL)
        grid.grid(row=0,column=0,sticky='nsew',padx=(0,12))
        grid.columnconfigure(0,weight=1)
        for i,(key,title,tag,text) in enumerate(self.game.case['evidence']):
            b=self.button(grid,('✓ ' if key in self.game.state['read'] else '')+title,
                          lambda k=key:self.read_evidence(k),primary=key==self.selected_evidence,
                          wrap=220,size=10,padx=6,pady=5)
            b.grid(row=i,column=0,sticky='ew',pady=2)
            b.bind('<Configure>',lambda e,w=b:w.configure(wraplength=max(80,e.width-20)))
        paper=self.scroll_class(body,bg='#EDE8D9')
        paper.grid(row=0,column=1,sticky='nsew')
        text_body=tk.Frame(paper.inner,bg='#EDE8D9',padx=12,pady=10)
        text_body.pack(fill='x')
        if self.selected_evidence:
            _,title,tag,text=next(e for e in self.game.case['evidence'] if e[0]==self.selected_evidence)
            self.label(text_body,tag,9,'#356366',True).pack(fill='x')
            self.label(text_body,title,15,BG,True).pack(fill='x',pady=8)
            self.paragraph(text_body,text,11,BG)
        else:
            self.paragraph(text_body,'Seleziona una prova qui sopra per consultarla.',12,BG)
        self.button(self.work_footer,'Torna alla decisione',lambda:self.tab('action'),primary=True,pady=6).pack(side='right')

    def submit(self,value):
        self.remember_draft()
        key=(self.game.index,self.game.state['step'])
        title=self.game.current['title']
        status,message=self.game.answer(value)
        self.feedback=None
        if status=='correct':
            self.drafts.pop(key,None)
            self.sound('success')
            self.result=(title,message)
        else:
            if status=='wrong': self.sound('error')
            self.feedback=(status,message)
        self.render()

    def build_result(self,body):
        self.label(body,'✓ '+self.result[0],17,GOLD,True).pack(fill='x')
        self.paragraph(body,'Marta ti spiega il ragionamento nella nuvoletta. La lezione è stata aggiunta al taccuino.',11).pack_configure(pady=(4,0))
        self.label(self.work_footer,f'Qualità dell’intervento: {self.game.score()}/100',11,TEAL).pack(side='left')
        label='Apri il rapporto del caso' if self.game.complete else "Prosegui l'intervento"
        self.button(self.work_footer,label,self.continue_result,primary=True,pady=7).pack(side='right')

    def continue_result(self):
        self.result=None
        self.render()

    def hint(self):
        self.remember_draft()
        self.feedback=('hint',self.game.hint())
        self.render()

    def build_complete(self,body):
        c=self.game.case
        self.label(body,f'Intervento concluso · {self.game.score()}/100',17,GOLD,True).pack(fill='x')
        lessons=tk.Frame(body,bg=PANEL)
        lessons.pack(fill='x',pady=5)
        for i,lesson in enumerate(c['lessons']):
            lessons.columnconfigure(i,weight=1,uniform='lessons')
            label=self.label(lessons,'✓ '+lesson,11,wraplength=280)
            label.grid(row=0,column=i,sticky='new',padx=8)
            label.bind('<Configure>',lambda e,w=label:w.configure(wraplength=max(100,e.width-6)))
        if self.game.index==len(CASES)-1:
            self.label(self.work_footer,'Turno completato: quattro clienti aiutati.',11,TEAL).pack(side='left')
        self.button(self.work_footer,'Torna al laboratorio',self.go_hub,primary=True,pady=6).pack(side='right')
