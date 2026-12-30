PROGRAM marche_arret
VAR_INPUT
    BP_marche : BOOL;            (* bouton poussoir, ouvert au repos *)
    BP_arret  : BOOL := TRUE;    (* contact ferme au repos : 1 = on n'appuie PAS *)
    Thermique : BOOL := TRUE;    (* 1 = moteur en bonne sante *)
END_VAR
VAR_OUTPUT
    KM1 : BOOL;                  (* contacteur du moteur *)
END_VAR
    (* auto-maintien : KM1 se retient lui-meme ; l'arret est en serie, donc prioritaire *)
    KM1 := (BP_marche OR KM1) AND BP_arret AND Thermique;
END_PROGRAM
