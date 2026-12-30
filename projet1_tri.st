PROGRAM tri_convoyeur
(* Un convoyeur amene des pieces. Les grandes sont poussees par un verin, les petites continuent. *)
VAR_INPUT
    Marche, Arret_ok : BOOL;             (* Arret_ok : 1 = arret d'urgence non enfonce *)
    C_entree, C_grand, C_poste : BOOL;   (* cellules : entree, hauteur, devant le verin *)
    V_rentre, V_sorti : BOOL;            (* fins de course du verin *)
END_VAR
VAR_OUTPUT
    Tapis, Verin, Voyant_defaut : BOOL;
    N_grandes, N_petites : INT;
END_VAR
VAR
    Etape : INT := 0;
    Grande : BOOL;
    T_etape : TON;
    Ancienne : INT;
END_VAR
    CASE Etape OF
        0: IF Marche AND V_rentre THEN Etape := 10; END_IF;
        10: IF C_entree THEN Grande := FALSE; Etape := 20; END_IF;         (* attendre une piece *)
        20: IF C_grand THEN Grande := TRUE; END_IF;                        (* memoriser la taille *)
            IF C_poste THEN
                IF Grande THEN Etape := 30; ELSE N_petites := N_petites + 1; Etape := 50; END_IF;
            ELSIF T_etape.Q THEN Etape := 90;
            END_IF;
        30: IF V_sorti THEN N_grandes := N_grandes + 1; Etape := 40;       (* tapis arrete, on pousse *)
            ELSIF T_etape.Q THEN Etape := 90;
            END_IF;
        40: IF V_rentre THEN Etape := 10;
            ELSIF T_etape.Q THEN Etape := 90;
            END_IF;
        50: IF NOT C_poste THEN Etape := 10; END_IF;                       (* la petite s'en va *)
        90: IF NOT Marche THEN Etape := 0; END_IF;                         (* defaut : rearmer par l'interrupteur *)
    END_CASE;
    IF NOT Arret_ok THEN Etape := 90; END_IF;

    IF Etape <> Ancienne THEN T_etape(IN := FALSE, PT := T#4s); END_IF;
    Ancienne := Etape;
    T_etape(IN := Etape = 20 OR Etape = 30 OR Etape = 40, PT := T#4s);     (* chien de garde d'etape *)

    Tapis := Etape = 10 OR Etape = 20 OR Etape = 50;
    Verin := Etape = 30;
    Voyant_defaut := Etape = 90;
END_PROGRAM
