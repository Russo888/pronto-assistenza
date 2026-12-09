"""Logica del gioco indipendente dall'interfaccia; salvataggi locali atomici."""
import json
from pathlib import Path
from content import CASES

SAVE_VERSION = 2


def fresh_case():
    return {"step": 0, "intro": 0, "read": [], "mistakes": [], "hints": [], "history": []}


class Game:
    def __init__(self, path):
        self.path = Path(path)
        self.warning = ""
        self.save_error = ""
        self.preserve_original = False
        self.data = {
            "version": SAVE_VERSION,
            "active": 0,
            "sound": True,
            "cases": [fresh_case() for _ in CASES],
        }
        if self.path.exists():
            try:
                raw = json.loads(self.path.read_text(encoding="utf-8"))
                raw = self._migrate_legacy(raw)
                self._validate(raw)
                self.data = raw
            except (ValueError, KeyError, TypeError, OSError):
                self.warning = (
                    "Salvataggio non leggibile o di una versione incompatibile. "
                    "È stata aperta una nuova partita; il file precedente resta in una copia .invalid."
                )
                try:
                    backup = self.path.with_suffix(".invalid")
                    n = 1
                    while backup.exists():
                        backup = self.path.with_suffix(f".invalid-{n}")
                        n += 1
                    backup.write_bytes(self.path.read_bytes())
                except OSError:
                    self.warning = (
                        "Salvataggio non leggibile. Nuova partita in memoria; "
                        "impossibile salvare una copia del file precedente."
                    )
                    self.preserve_original = True
                    self.save_error = "PARTITA IN MEMORIA · Il file precedente non verrà sovrascritto."

    @staticmethod
    def _migrate_legacy(raw):
        """Migra in modo sicuro un salvataggio iniziale vuoto v1 (4 casi) al formato v2 (5 casi)."""
        if (
            isinstance(raw, dict)
            and raw.get("version") == 1
            and type(raw.get("sound")) is bool
            and raw.get("active") == 0
            and isinstance(raw.get("cases"), list)
            and len(raw["cases"]) == 4
            and all(
                isinstance(c, dict)
                and c.get("step") == 0
                and c.get("intro") == 0
                and c.get("read") == []
                and c.get("mistakes") == []
                and c.get("hints") == []
                and c.get("history") == []
                for c in raw["cases"]
            )
        ):
            return {
                "version": SAVE_VERSION,
                "active": 0,
                "sound": raw["sound"],
                "cases": [fresh_case() for _ in CASES],
            }
        return raw

    @staticmethod
    def _validate(raw):
        if not isinstance(raw, dict) or raw.get("version") != SAVE_VERSION or type(raw.get("active")) is not int:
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
            if not isinstance(state.get("read"), list) or any(
                not isinstance(i, str) or i not in ids for i in state["read"]
            ):
                raise ValueError("Prove non valide")
            for key in ["mistakes", "hints"]:
                if not isinstance(state.get(key), list) or any(
                    type(i) is not int or not 0 <= i < len(case["stages"]) for i in state[key]
                ):
                    raise ValueError(key)
            if not isinstance(state.get("history"), list) or any(not isinstance(x, str) for x in state["history"]):
                raise ValueError("Diario non valido")
        if any(
            s["step"] > 0 and raw["cases"][i - 1]["step"] < len(CASES[i - 1]["stages"])
            for i, s in enumerate(raw["cases"])
            if i > 0
        ):
            raise ValueError("Progressione non valida")
        a = raw["active"]
        if a and raw["cases"][a - 1]["step"] < len(CASES[a - 1]["stages"]):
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
        return index == 0 or self.data["cases"][index - 1]["step"] == len(CASES[index - 1]["stages"])

    def solved_count(self):
        return sum(s["step"] == len(c["stages"]) for c, s in zip(CASES, self.data["cases"]))

    def score(self, index=None):
        s = self.data["cases"][self.index if index is None else index]
        return max(0, 100 - 10 * len(set(s["mistakes"])) - 5 * len(set(s["hints"])))

    def average_score(self):
        solved = [self.score(i) for i, (c, s) in enumerate(zip(CASES, self.data["cases"])) if s["step"] == len(c["stages"])]
        return round(sum(solved) / len(solved)) if solved else 100

    def evidence_unlock_step(self, evidence_id, index=None):
        c = self.case if index is None else CASES[index]
        return c.get("unlocks", {}).get(evidence_id, 0)

    def available_evidence(self, index=None):
        idx = self.index if index is None else index
        c = CASES[idx]
        s = self.data["cases"][idx]
        if s["step"] >= len(c["stages"]):
            return list(c["evidence"])
        return [e for e in c["evidence"] if self.evidence_unlock_step(e[0], idx) <= s["step"]]

    def locked_evidence_count(self, index=None):
        idx = self.index if index is None else index
        return len(CASES[idx]["evidence"]) - len(self.available_evidence(idx))

    def select(self, index):
        if not 0 <= index < len(CASES) or not self.unlocked(index):
            return False
        self.data["active"] = index
        self.save()
        return True

    def skip_intro(self):
        self.state["intro"] = len(self.case["intro"])
        self.save()

    def read(self, evidence_id):
        available_ids = {e[0] for e in self.available_evidence()}
        if evidence_id not in available_ids:
            return False
        if evidence_id not in self.state["read"]:
            self.state["read"].append(evidence_id)
        self.save()
        return True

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
            return "blocked", "Completa prima la chiamata iniziale con il cliente."
        if self.missing():
            return "blocked", "Prima di decidere, consulta nel fascicolo le prove evidenziate come richieste."
        kind = s.get("kind", "choice")
        if kind == "choice":
            if type(value) is not int or not 0 <= value < len(s["choices"]):
                return "blocked", "Scegli una delle opzioni disponibili."
            c = s["choices"][value]
            correct, feedback = c["ok"], c["feedback"]
        elif kind == "code":
            if not isinstance(value, str):
                return "blocked", "Inserisci un codice valido."
            cleaned = value.replace("-", "").replace(" ", "").strip().upper()
            if not cleaned:
                return "blocked", "Inserisci il codice di recupero nel campo prima di verificare."
            correct = cleaned == s["answer"].upper()
            if correct:
                feedback = s["success"]
            else:
                feedback = s.get("wrong_codes", {}).get(cleaned, s["failure"])
        elif kind in ("multi", "inspect"):
            pool = s["options"] if kind == "multi" else s["items"]
            if not isinstance(value, list) or any(type(i) is not int or not 0 <= i < len(pool) for i in value):
                return "blocked", "Selezione non valida."
            if not value:
                msg = (
                    "Seleziona almeno un'azione prima di confermare il piano."
                    if kind == "multi"
                    else "Seleziona almeno un elemento sospetto prima di confermare l'analisi."
                )
                return "blocked", msg
            chosen = set(value)
            expected = set(s["answer"])
            correct = chosen == expected
            if correct:
                feedback = s["success"]
            elif chosen < expected:
                feedback = s.get("partial", s["failure"])
            else:
                feedback = s["failure"]
        elif kind == "timeline":
            if not isinstance(value, list) or len(value) != len(s["answer"]) or set(value) != set(s["answer"]):
                return "blocked", "Ordine della cronologia non valido."
            correct = value == s["answer"]
            if correct:
                feedback = s["success"]
            else:
                matches = sum(a == b for a, b in zip(value, s["answer"]))
                feedback = f"Eventi nella posizione esatta: {matches} su {len(s['answer'])}. {s['failure']}"
        else:
            return "blocked", "Tipologia di passaggio non riconosciuta."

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
        self.data = {
            "version": SAVE_VERSION,
            "active": 0,
            "sound": sound,
            "cases": [fresh_case() for _ in CASES],
        }
        self.save()

    def report(self):
        total_steps = sum(len(c["stages"]) for c in CASES)
        done_steps = sum(s["step"] for s in self.data["cases"])
        lines = [
            "PRONTO, ASSISTENZA? — INDAGINI DIGITALI A BORGOLUCE",
            "Rapporto della campagna · Simulazione didattica di cybersecurity",
            f"Incarichi completati: {self.solved_count()}/{len(CASES)} · Decisioni risolte: {done_steps}/{total_steps}",
            "",
        ]
        for i, (case, state) in enumerate(zip(CASES, self.data["cases"])):
            done = state["step"] == len(case["stages"])
            lines.extend([
                f"{i + 1:02d}. {case['title']} ({case['client']} — {case['location']})",
                f"Stato: {'risolto' if done else 'in corso / da iniziare'}",
                f"Decisioni completate: {state['step']}/{len(case['stages'])}",
                f"Punteggio {'finale' if done else 'provvisorio'}: {self.score(i)}/100",
                f"Passaggi con errori: {len(set(state['mistakes']))}; indizi richiesti: {len(set(state['hints']))}",
            ])
            lines.extend("  ✓ " + h for h in state["history"])
            if done:
                lines.append("Lezioni chiave:")
                lines.extend("  • " + x for x in case["lessons"])
            lines.append("")
        lines.append("Il punteggio descrive questa partita e non certifica competenze professionali.")
        return "\n".join(lines)
