PROGRAM deux_pompes
(* Vider un puits avec deux pompes qui s'usent autant l'une que l'autre, et se secourent. *)
VAR_INPUT
    N_bas, N_haut, N_tres_haut : BOOL;   (* flotteurs *)
    P1_ok, P2_ok : BOOL := TRUE;         (* disjoncteurs *)
END_VAR
VAR_OUTPUT
    P1, P2, Alarme : BOOL;
END_VAR
VAR
    Besoin, Tour_P2, Renfort : BOOL;
    Fin : F_TRIG;
    T_renfort, T_flotteur : TON;
END_VAR
    IF N_haut THEN Besoin := TRUE; END_IF;
    IF NOT N_bas THEN Besoin := FALSE; END_IF;           (* a sec : l'arret gagne toujours *)
    T_renfort(IN := N_tres_haut, PT := T#2s);
    IF T_renfort.Q THEN Renfort := TRUE; END_IF;
    IF NOT Besoin THEN Renfort := FALSE; END_IF;
    Fin(CLK := Besoin);
    IF Fin.Q THEN Tour_P2 := NOT Tour_P2; END_IF;        (* l'autre commencera la prochaine fois *)
    P1 := Besoin AND P1_ok AND (NOT Tour_P2 OR Renfort OR NOT P2_ok);
    P2 := Besoin AND P2_ok AND (Tour_P2 OR Renfort OR NOT P1_ok);
    T_flotteur(IN := N_haut AND NOT N_bas, PT := T#1s);  (* impossible : un flotteur est coince *)
    Alarme := NOT P1_ok OR NOT P2_ok OR T_renfort.Q OR T_flotteur.Q;
END_PROGRAM
