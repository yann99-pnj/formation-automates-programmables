PROGRAM etoile_triangle
VAR_INPUT
    Marche : BOOL;
END_VAR
VAR_OUTPUT
    KM_ligne, KM_etoile, KM_triangle : BOOL;
END_VAR
VAR
    T_etoile, T_ouverture : TON;
END_VAR
    T_etoile(IN := Marche, PT := T#3s);                  (* le moteur prend de la vitesse *)
    T_ouverture(IN := T_etoile.Q, PT := T#100ms);        (* laisser l'arc s'eteindre *)
    KM_ligne    := Marche;
    KM_etoile   := Marche AND NOT T_etoile.Q AND NOT KM_triangle;
    KM_triangle := T_ouverture.Q AND NOT KM_etoile;      (* verrouillage mutuel *)
END_PROGRAM
