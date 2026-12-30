"""Un petit automate en Python : il lit un programme en texte structuré (IEC 61131-3) et l'exécute cycle par cycle.
Il accepte IF, CASE, les affectations, et les blocs TON, TOF, CTU, R_TRIG, F_TRIG, SR et RS. Il sert à apprendre et à tester,
pas à commander une machine."""
import re

class TON:                                              # retard à l'enclenchement
    def __init__(s): s.Q, s.ET = False, 0
    def __call__(s, IN, PT):
        s.ET = min(s.ET + Automate.cycle, PT) if IN else 0
        s.Q = IN and s.ET >= PT
class TOF:                                              # retard au déclenchement
    def __init__(s): s.Q, s.ET = False, 0
    def __call__(s, IN, PT):
        if IN: s.Q, s.ET = True, 0
        elif s.Q:
            s.ET = min(s.ET + Automate.cycle, PT); s.Q = s.ET < PT
class R_TRIG:                                           # front montant : vrai un seul cycle
    def __init__(s): s.Q = s.m = False
    def __call__(s, CLK): s.Q, s.m = bool(CLK) and not s.m, bool(CLK)
class F_TRIG:
    def __init__(s): s.Q, s.m = False, False
    def __call__(s, CLK): s.Q, s.m = not CLK and s.m, bool(CLK)
class CTU:                                              # compteur
    def __init__(s): s.Q, s.CV, s.m = False, 0, False
    def __call__(s, CU, R, PV):
        if R: s.CV = 0
        elif CU and not s.m: s.CV += 1
        s.m = bool(CU); s.Q = s.CV >= PV
class SR:                                               # la mise à 1 gagne
    def __init__(s): s.Q1 = False
    def __call__(s, S1, R): s.Q1 = bool(S1 or (not R and s.Q1))
class RS:                                               # la remise à 0 gagne
    def __init__(s): s.Q1 = False
    def __call__(s, S, R1): s.Q1 = bool(not R1 and (S or s.Q1))
BLOCS = {c.__name__: c for c in (TON, TOF, R_TRIG, F_TRIG, CTU, SR, RS)}

def duree(m):
    return str(round(float(m[1]) * {"ms": 1, "s": 1000, "m": 60000}[m[2]]))

def expression(e):
    e = re.sub(r"T#([\d.]+)(ms|s|m)\b", duree, e)
    e = re.sub(r"(?<![:<>=])=(?!=)", "==", e).replace("<>", "!=").replace(":=", "=")
    return re.sub(r"\b(AND|OR|NOT|MOD|TRUE|FALSE)\b", lambda m: {"MOD": "%", "TRUE": "True", "FALSE": "False"}.get(m[1], m[1].lower()), e)

class Automate:
    cycle = 10                                          # durée d'un cycle, en ms
    def __init__(self, fichier):
        src = re.sub(r"\(\*.*?\*\)|//[^\n]*", "", open(fichier, encoding="utf-8").read(), flags=re.S)
        self.v = {"ABS": abs, "MIN": min, "MAX": max}
        for bloc in re.findall(r"\bVAR(?:_INPUT|_OUTPUT)?\b(.*?)END_VAR", src, re.S):
            for noms, typ, init in re.findall(r"([\w, \n]+?):\s*(\w+)\s*(?::=\s*([^;]+))?;", bloc):
                for n in noms.replace("\n", " ").split(","):
                    self.v[n.strip()] = BLOCS[typ]() if typ in BLOCS else eval(expression(init)) if init else {"BOOL": False, "REAL": 0.0}.get(typ, 0)
        corps = re.sub(r".*END_VAR", "", src, flags=re.S).replace("END_PROGRAM", "")
        self.code = compile(self.traduire(corps), fichier, "exec")
        self.t = 0

    def traduire(self, corps):
        jetons = re.findall(r"IF\b.*?\bTHEN\b|ELSIF\b.*?\bTHEN\b|ELSE\b|END_IF\s*;|CASE\b.*?\bOF\b|END_CASE\s*;|\b\d+\s*:(?!=)|[^;\s][^;]*;", corps, re.S)
        out, n, cas = ["pass"], 0, []
        for j in (x.strip() for x in jetons):
            if j.startswith("IF"): out.append(" " * n + f"if {self.ligne(j[2:-4])}:"); n += 1; out.append(" " * n + "pass")
            elif j.startswith("ELSIF"): out.append(" " * (n - 1) + f"elif {self.ligne(j[5:-4])}:"); out.append(" " * n + "pass")
            elif j == "ELSE": out.append(" " * (n - 1) + "else:"); out.append(" " * n + "pass")
            elif j.startswith("END_IF"): n -= 1
            elif j.startswith("CASE"): out.append(" " * n + f"_c{len(cas)} = {self.ligne(j[4:-2])}"); cas.append(True); out.append(" " * n + "if False:"); n += 1; out.append(" " * n + "pass")
            elif re.fullmatch(r"\d+\s*:", j): out.append(" " * (n - 1) + f"elif _c{len(cas) - 1} == {j[:-1]}:"); out.append(" " * n + "pass")
            elif j.startswith("END_CASE"): n -= 1; cas.pop()
            else: out.append(" " * n + self.ligne(j[:-1]))
        return "\n".join(out)

    def ligne(self, e):
        return " ".join(expression(e).split())

    def tour(self, **entrees):
        """Un cycle : lire les entrées, exécuter tout le programme, écrire les sorties."""
        assert all(k in self.v for k in entrees), entrees
        self.v.update(entrees)
        exec(self.code, self.v)
        self.t += self.cycle

    def __getitem__(self, nom): return self.v[nom]

def chronogramme(titre, lignes, pas):
    """lignes : {nom: [0/1 à chaque échantillon]}"""
    print(titre)
    for n, l in lignes.items():
        print(f"  {n:14s} " + "".join("█" if x else "·" for x in l))
    long = max(len(l) for l in lignes.values())
    print("  " + " " * 15 + "".join(f"{k * pas:<10g}" for k in range(0, long, 10)) + " s")
