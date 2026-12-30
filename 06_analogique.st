PROGRAM niveau_cuve
VAR_INPUT
    Brut : INT;                  (* carte 4-20 mA : 0 a 27648 pour 4 a 20 mA *)
END_VAR
VAR_OUTPUT
    Niveau : REAL;               (* 0 a 3 metres *)
    Alarme_haute, Defaut : BOOL;
END_VAR
VAR
    T_defaut : TON;
END_VAR
    T_defaut(IN := Brut < -1000 OR Brut > 29000, PT := T#200ms);   (* moins de 3,4 mA : fil coupe *)
    Defaut := T_defaut.Q;
    IF NOT Defaut THEN
        Niveau := MAX(0.0, MIN(3.0, Brut * 3.0 / 27648.0));
    END_IF;
    (* hysteresis : 2,70 m pour declencher, 2,60 m pour relacher *)
    IF Niveau > 2.70 OR Defaut THEN Alarme_haute := TRUE;
    ELSIF Niveau < 2.60 THEN Alarme_haute := FALSE;
    END_IF;
END_PROGRAM
