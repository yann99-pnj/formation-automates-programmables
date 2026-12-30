PROGRAM four
(* Regulation PI d'un four, avec modulation de largeur sur 2 s pour un relais statique. *)
VAR_INPUT
    Marche, Porte_fermee : BOOL;
    Mesure : REAL;                       (* degres *)
END_VAR
VAR_OUTPUT
    Chauffe, Defaut : BOOL;
    Puissance : REAL;                    (* 0 a 100 % *)
END_VAR
VAR
    Consigne : REAL := 200.0;
    Rampe : REAL;
    Integrale, Ecart, Brute : REAL;
    Kp : REAL := 4.0;
    Ti : REAL := 60.0;                   (* secondes *)
    Tcalc : TON;
    Phase : INT;
END_VAR
    IF Mesure > 250.0 OR Mesure < 0.0 THEN Defaut := TRUE; END_IF;
    IF NOT Marche THEN Rampe := Mesure; Integrale := 0.0; Puissance := 0.0; Defaut := FALSE; END_IF;

    Tcalc(IN := NOT Tcalc.Q, PT := T#1s);                (* base de temps : une seconde *)
    IF Tcalc.Q AND Marche AND NOT Defaut THEN
        Rampe := MIN(Consigne, Rampe + 1.0);             (* un degre par seconde *)
        Ecart := Rampe - Mesure;
        Brute := Kp * Ecart + Integrale;
        Puissance := MAX(0.0, MIN(100.0, Brute));
        IF Brute = Puissance OR Ecart * Brute < 0.0 THEN  (* anti-emballement *)
            Integrale := Integrale + Kp * Ecart / Ti;
        END_IF;
    END_IF;

    Phase := (Phase + 1) MOD 200;                        (* 200 cycles de 10 ms : 2 s *)
    Chauffe := Marche AND Porte_fermee AND NOT Defaut AND Phase < Puissance * 2.0;
END_PROGRAM
