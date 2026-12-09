"""Logica del gioco indipendente dall'interfaccia; salvataggi locali atomici."""
import json
from pathlib import Path
from content import CASES


def fresh_case():
    return {"step": 0, "intro": 0, "read": [], "mistakes": [], "hints": [], "history": []}


class Game:
    def __init__(self, path):
        self.path = Path(path)
        self.warning = ""
        self.save_error = ""
        self.preserve_original = False
        self.data = {"version": 1, "active": 0, "sound": True,
                     "cases": [fresh_case() for _ in CASES]}
        if self.path.exists():
            try:
                raw = json.loads(self.path.read_text(encoding="utf-8"))
                self._validate(raw)
                self.data = raw
            except (ValueError, KeyError, TypeError, OSError):
                self.warning = "Salvataggio non leggibile. È stata aperta una nuova partita; il file precedente resta in una copia .invalid."
                try:
                    backup = self.path.with_suffix(".invalid")
                    n = 1
                    while backup.exists():
                        backup = self.path.with_suffix(f".invalid-{n}")
                        n += 1
                    backup.write_bytes(self.path.read_bytes())
                except OSError:
                    self.warning = "Salvataggio non leggibile. Nuova partita in memoria; impossibile salvare una copia del file precedente."
                    self.preserve_original = True
                    self.save_error = "PARTITA IN MEMORIA · Il file precedente non verrà sovrascritto."

    @staticmethod
    def _validate(raw):
        if not isinstance(raw, dict) or raw.get("version") != 1 or type(raw.get("active")) is not int:
            raise ValueError("Formato non valido")
        if not 0 <= raw["active"] < len(CASES) or type(raw.get("sound")) is not bool:
            raise ValueError("Stato non valido")
        if not isinstance(raw.get("cases"), list) or len(raw["cases"]) != len(CASES):
            raise ValueError("Casi non validi")
        for case, state in zip(CASES, raw["cases"]):
            if not isinstance(state, dict):
                raise ValueError("Caso non valido")
            for key, limit in [("step", len(case["stages"])), ("intro", len(case["intro"]))]:
                if type(state.get(key)) is not int or not 0 <= state[key] <= limit:
                    raise ValueError(key)
            ids = {e[0] for e in case["evidence"]}
            if not isinstance(state.get("read"), list) or any(not isinstance(i, str) or i not in ids for i in state["read"]):
                raise ValueError("Prove non valide")
            for key in ["mistakes", "hints"]:
                if not isinstance(state.get(key), list) or any(type(i) is not int or not 0 <= i < len(case["stages"]) for i in state[key]):
                    raise ValueError(key)
            if not isinstance(state.get("history"), list) or any(not isinstance(x, str) for x in state["history"]):
                raise ValueError("Diario non valido")
        if any(s["step"] > 0 and raw["cases"][i-1]["step"] < len(CASES[i-1]["stages"])
               for i, s in enumerate(raw["cases"]) if i > 0):
            raise ValueError("Progressione non valida")
        a = raw["active"]
        if a and raw["cases"][a-1]["step"] < len(CASES[a-1]["stages"]):
            raise ValueError("Caso bloccato")

    @property
    def index(self):
        return self.data["active"]

    @property
    def case(self):
        return CASES[self.index]

    @property
    def state(self):
        return self.data["cases"][self.index]

    @property
    def complete(self):
        return self.state["step"] >= len(self.case["stages"])

    @property
    def current(self):
        return None if self.complete else self.case["stages"][self.state["step"]]

    def unlocked(self, index):
        return index == 0 or self.data["cases"][index-1]["step"] == len(CASES[index-1]["stages"])

    def score(self, index=None):
        s = self.data["cases"][self.index if index is None else index]
        return max(0, 100 - 10 * len(set(s["mistakes"])) - 5 * len(set(s["hints"])))

    def select(self, index):
        if not 0 <= index < len(CASES) or not self.unlocked(index):
            return False
        self.data["active"] = index
        self.save()
        return True

    def read(self, evidence_id):
        if evidence_id not in {e[0] for e in self.case["evidence"]}:
            return
        if evidence_id not in self.state["read"]:
            self.state["read"].append(evidence_id)
        self.save()

    def missing(self):
        return [x for x in self.current["required"] if x not in self.state["read"]] if self.current else []

    def hint(self):
        if not self.current:
            return "Il caso è già risolto."
        step = self.state["step"]
        if step not in self.state["hints"]:
            self.state["hints"].append(step)
        self.save()
        return self.current["hint"]

    def answer(self, value):
        s = self.current
        if not s:
            return "complete", "Il caso è già risolto."
        if self.state["intro"] < len(self.case["intro"]):
            return "blocked", "Ascolta prima la chiamata."
        if self.missing():
            return "blocked", "Prima di decidere, apri le prove richieste indicate nel fascicolo."
        kind = s.get("kind", "choice")
        if kind == "choice":
            if type(value) is not int or not 0 <= value < len(s["choices"]):
                return "blocked", "Scegli una risposta disponibile."
            c = s["choices"][value]
            correct, feedback = c["ok"], c["feedback"]
        else:
            if kind == "code":
                correct = isinstance(value, str) and value.replace("-", "").replace(" ", "") == s["answer"]
            elif kind == "multi":
                correct = isinstance(value, list) and set(value) == set(s["answer"])
            else:
                correct = value == s["answer"]
            feedback = s["success"] if correct else s["failure"]
        step = self.state["step"]
        if correct:
            self.state["history"].append(s["title"] + " — " + feedback)
            self.state["step"] += 1
        elif step not in self.state["mistakes"]:
            self.state["mistakes"].append(step)
        self.save()
        return "correct" if correct else "wrong", feedback

    def save(self):
        if self.preserve_original:
            return False
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp = self.path.with_suffix(".tmp")
            temp.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
            temp.replace(self.path)
            self.save_error = ""
            return True
        except OSError:
            self.save_error = "SALVATAGGIO NON RIUSCITO · Progressi solo in memoria."
            self.warning = "Impossibile salvare su disco. La partita continua in memoria: controlla i permessi della cartella."
            return False

    def reset(self):
        sound = self.data["sound"]
        self.data = {"version": 1, "active": 0, "sound": sound, "cases": [fresh_case() for _ in CASES]}
        self.save()

    def report(self):
        lines = ["PRONTO, ASSISTENZA?", "Rapporto della campagna — simulazione didattica", ""]
        for i, (case, state) in enumerate(zip(CASES, self.data["cases"])):
            done = state["step"] == len(case["stages"])
            lines.extend([case["title"], f"Stato: {'risolto' if done else 'in corso / da iniziare'}",
                          f"Decisioni completate: {state['step']}/{len(case['stages'])}",
                          f"Punteggio {'finale' if done else 'provvisorio'}: {self.score(i)}/100",
                          f"Passaggi con errori: {len(set(state['mistakes']))}; indizi: {len(set(state['hints']))}"])
            lines.extend(state["history"])
            if done:
                lines.extend("• " + x for x in case["lessons"])
            lines.append("")
        lines.append("Il punteggio descrive questa partita, non certifica competenze professionali.")
        return "\n".join(lines)
