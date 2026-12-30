PROGRAM double_bobine
VAR_INPUT  Auto, Capteur, Manuel, Bouton : BOOL; END_VAR
VAR_OUTPUT Pompe, Pompe2 : BOOL; END_VAR
    (* FAUX : la meme sortie ecrite deux fois. Seule la derniere ligne compte. *)
    Pompe := Auto AND Capteur;
    Pompe := Manuel AND Bouton;
    (* JUSTE : une seule ecriture, qui reunit toutes les raisons *)
    Pompe2 := (Auto AND Capteur) OR (Manuel AND Bouton);
END_PROGRAM
