PROGRAM comptage
VAR_INPUT
    Cellule, Raz : BOOL;
END_VAR
VAR_OUTPUT
    Carton_plein : BOOL;
    Naif : INT;
END_VAR
VAR
    Front : R_TRIG;
    Compteur : CTU;
END_VAR
    IF Cellule THEN Naif := Naif + 1; END_IF;            (* FAUX : compte des cycles, pas des pieces *)
    Front(CLK := Cellule);
    Compteur(CU := Front.Q, R := Raz, PV := 6);
    Carton_plein := Compteur.Q;
END_PROGRAM
