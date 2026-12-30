"""Essais des programmes du cours face à des machines simulées. Usage : python essais.py marche"""
import sys
from mini_api import Automate, chronogramme

def jouer(a, duree, entrees, noms, pas):
    """entrees(t) donne les entrées à l'instant t (secondes). Relève les signaux tous les `pas` secondes."""
    r = {n: [] for n in noms}
    for k in range(int(duree * 1000 / a.cycle)):
        t = k * a.cycle / 1000
        e = entrees(t); a.tour(**e)
        if k % round(pas * 1000 / a.cycle) == 0:
            for n in noms: r[n].append(bool(a[n]))
    return r

def marche():
    a = Automate("01_marche_arret.st")
    e = lambda t: dict(BP_marche=0.5 <= t < 0.8 or 3 <= t < 3.3 or 5 <= t < 5.6, BP_arret=not (2 <= t < 2.3 or 5 <= t < 5.6), Thermique=t < 4.2 or t > 4.6)
    chronogramme("départ, arrêt, départ, défaut thermique, puis les deux boutons ensemble", jouer(a, 6.4, e, ["BP_marche", "BP_arret", "Thermique", "KM1"], 0.1), 0.1)

def cycle():
    a = Automate("02_cycle.st")
    a.tour(Auto=True, Capteur=True, Manuel=False, Bouton=False)
    print(f"mode auto, capteur actif : Pompe = {a['Pompe']} (faux !), Pompe2 = {a['Pompe2']}")

def etoile():
    a = Automate("03_etoile_triangle.st")
    r = jouer(a, 5, lambda t: dict(Marche=0.5 <= t < 4.5), ["Marche", "KM_ligne", "KM_etoile", "KM_triangle"], 0.05)
    chronogramme("démarrage étoile-triangle", {k: v[::2] for k, v in r.items()}, 0.1)
    print("  étoile et triangle fermés ensemble :", sum(x and y for x, y in zip(r["KM_etoile"], r["KM_triangle"])), "fois")

def comptage():
    a = Automate("04_comptage.st")
    for k in range(700): a.tour(Cellule=(k % 100) < 30, Raz=False)
    print(f"7 pièces passées : compteur naïf {a['Naif']}, compteur sur front {a['Compteur'].CV}, carton plein (6) : {a['Carton_plein']}")

def feux():
    a = Automate("05_feux.st")
    chronogramme("un piéton appuie à 2 s", jouer(a, 24, lambda t: dict(Pieton=2 <= t < 2.2), ["Pieton", "Vert", "Orange", "Rouge", "P_vert"], 0.4), 0.4)

def niveau():
    a = Automate("06_analogique.st")
    for texte, mA in (("12 mA", 12), ("18,3 mA", 18.3), ("18,6 mA", 18.6), ("18,1 mA (hystérésis)", 18.1), ("17,5 mA", 17.5), ("fil coupé, 0 mA", 0)):
        for _ in range(40): a.tour(Brut=round((mA - 4) / 16 * 27648))
        print(f"{texte:22s} niveau {a['Niveau']:.2f} m   alarme {a['Alarme_haute']!s:5}   défaut {a['Defaut']}")

def tri():
    a = Automate("projet1_tri.st")
    pieces = [[-0.3 - 0.9 * i, g] for i, g in enumerate((1, 0, 0, 1, 1, 0))]       # position (m), grande ?
    v = 0.0; journal = []; avant = None; bloque = False
    for k in range(9000):
        t = k / 100
        bloque = t > 34
        for p in pieces:
            if a["Tapis"] and p[0] < 2: p[0] += 0.002                              # 0,2 m/s
        if not (bloque and a["Verin"] and v > 0.5): v = max(0, min(1, v + (0.02 if a["Verin"] else -0.02)))
        for p in pieces:
            if v > 0.9 and abs(p[0] - 0.8) < 0.05: p[0] = 9                        # poussée dans le bac
        voit = lambda x: any(abs(p[0] - x) < 0.04 for p in pieces)
        a.tour(Marche=True, Arret_ok=True, C_entree=voit(0.1), C_grand=any(p[1] and abs(p[0] - 0.4) < 0.04 for p in pieces), C_poste=voit(0.8), V_rentre=v <= 0, V_sorti=v >= 1)
        if a["Etape"] != avant:
            avant = a["Etape"]; journal.append(f"{t:.1f}s:{avant}")
        if avant == 90: break
        if t > 33 and all(p[0] > 1 for p in pieces): pieces.append([0, 1])        # une dernière grande, vérin bloqué
    print("étapes :", " ".join(journal[:16]), "...")
    print(f"grandes {a['N_grandes']}, petites {a['N_petites']} (attendu 3 et 3)")
    print(f"vérin bloqué ensuite : {journal[-2]} puis {journal[-1]}, défaut {a['Voyant_defaut']}, vérin coupé {not a['Verin']}")

def pompes():
    a = Automate("projet2_pompes.st")
    n, dem, heures, avant = 0.5, [0, 0], [0.0, 0.0], [False, False]
    for k in range(int(3600 * 100)):
        t = k / 100
        pluie = 3.2 if 1500 < t < 1800 else 1.0                                    # orage
        n += 0.01 * (0.006 * pluie - 0.012 * a["P1"] - 0.012 * a["P2"])
        a.tour(N_bas=n > 0.3, N_haut=n > 1.5, N_tres_haut=n > 2.0, P1_ok=not 2600 < t < 3200, P2_ok=True)
        for i, p in enumerate(("P1", "P2")):
            dem[i] += a[p] and not avant[i]; avant[i] = a[p]; heures[i] += a[p] / 100
        if k in (149999, 180000, 259999, 319999, 359999):
            print(f"t={t / 60:4.0f} min  niveau {n:.2f} m  P1 {a['P1']!s:5} P2 {a['P2']!s:5} alarme {a['Alarme']!s:5} démarrages {dem}, marche {heures[0] / 60:.0f} et {heures[1] / 60:.0f} min")

def four():
    a = Automate("projet3_four.st")
    T, chaud, pire = 25.0, 25.0, 0
    for k in range(90000):                                                         # 15 minutes
        t = k / 100
        porte = not 480 < t < 500
        chaud += 0.01 * ((25 + 330 * a["Chauffe"] - chaud) / 80)                   # résistance puis four
        T += 0.01 * ((chaud - T) / 12 - (0 if porte else (T - 25) / 60))
        a.tour(Marche=t > 1, Porte_fermee=porte, Mesure=T)
        if t > 200: pire = max(pire, T)
        if k % 6000 == 5999 or k == 50000: print(f"t={t + .01:4.0f} s  four {T:5.1f} °C  consigne en rampe {a['Rampe']:5.1f}  puissance {a['Puissance']:5.1f} %")
    print(f"maximum atteint : {pire:.1f} °C")
    a.tour(Mesure=260.0); a.tour(Mesure=190.0)
    print("après une mesure à 260 °C, puis 190 : défaut", a["Defaut"], ", chauffe", a["Chauffe"])

if __name__ == "__main__":
    for n in sys.argv[1:] or ["marche", "cycle", "etoile", "comptage", "feux", "niveau", "tri", "pompes", "four"]:
        globals()[n]()
