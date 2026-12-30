PROGRAM feux
VAR_INPUT
    Pieton : BOOL;
END_VAR
VAR_OUTPUT
    Vert, Orange, Rouge, P_vert : BOOL;
END_VAR
VAR
    Etape, Ancienne : INT := 0;
    Demande : BOOL;
    T : TON;
    Front : R_TRIG;
END_VAR
    Front(CLK := Pieton);
    IF Front.Q THEN Demande := TRUE; END_IF;             (* memoriser l'appui *)

    (* 1. Transitions *)
    CASE Etape OF
        0: IF Demande AND T.Q THEN Etape := 1; END_IF;   (* vert, au moins 5 s *)
        1: IF T.Q THEN Etape := 2; END_IF;               (* orange *)
        2: IF T.Q THEN Etape := 3; END_IF;               (* rouge partout *)
        3: IF T.Q THEN Etape := 4; Demande := FALSE; END_IF;
        4: IF T.Q THEN Etape := 0; END_IF;               (* degagement *)
    END_CASE;

    (* 2. Une duree par etape ; le changement d'etape remet le temporisateur a zero *)
    IF Etape <> Ancienne THEN T(IN := FALSE, PT := T#1s); END_IF;
    Ancienne := Etape;
    CASE Etape OF
        0: T(IN := TRUE, PT := T#5s);
        1: T(IN := TRUE, PT := T#2s);
        2: T(IN := TRUE, PT := T#1s);
        3: T(IN := TRUE, PT := T#6s);
        4: T(IN := TRUE, PT := T#2s);
    END_CASE;

    (* 3. Actions : chaque sortie ecrite une seule fois *)
    Vert   := Etape = 0;
    Orange := Etape = 1;
    Rouge  := Etape >= 2;
    P_vert := Etape = 3;
END_PROGRAM
