"""Modbus TCP octet par octet : un faux automate répond, un superviseur lit et écrit."""
import socket, struct, threading

registres = [1500, 0, 273, 0, 0, 0, 0, 0]                # niveau en mm, défaut, température en dixièmes, ...

def recevoir(s, n):                                      # TCP peut livrer en plusieurs morceaux
    d = b""
    while len(d) < n:
        m = s.recv(n - len(d))
        if not m: raise ConnectionError
        d += m
    return d

def automate(srv):
    c, _ = srv.accept()
    try:
        while True:
            tid, proto, lon, unite = struct.unpack(">HHHB", recevoir(c, 7))
            pdu = recevoir(c, lon - 1); fct = pdu[0]
            adr, val = struct.unpack(">HH", pdu[1:5])
            if fct == 3 and adr + val <= len(registres):             # lire des registres
                rep = struct.pack(f">BB{val}H", 3, 2 * val, *registres[adr:adr + val])
            elif fct == 6 and adr < len(registres):                  # écrire un registre
                registres[adr] = val; rep = pdu
            else:
                rep = bytes([fct | 0x80, 2])                         # exception 2 : adresse interdite
            c.sendall(struct.pack(">HHHB", tid, 0, len(rep) + 1, unite) + rep)
    except ConnectionError:
        pass

srv = socket.create_server(("127.0.0.1", 0))
threading.Thread(target=automate, args=(srv,), daemon=True).start()
s = socket.create_connection(srv.getsockname()); tid = 0

def demander(fct, a, b):
    global tid; tid += 1
    q = struct.pack(">HHHBBHH", tid, 0, 6, 1, fct, a, b)
    s.sendall(q)
    lon = struct.unpack(">H", (tete := recevoir(s, 7))[4:6])[0]
    r = recevoir(s, lon - 1)
    print("  question", q.hex(" ")); print("  réponse ", (tete + r).hex(" "))
    return r

print("lire 3 registres à partir de l'adresse 0"); r = demander(3, 0, 3)
n, d, t = struct.unpack(">3H", r[2:])
print(f"  → niveau {n / 1000} m, défaut {d}, température {t / 10} °C")
print("écrire 2000 à l'adresse 3"); demander(6, 3, 2000); print("  → dans l'automate :", registres[3])
print("lire hors de la table"); r = demander(3, 100, 1); print("  → exception numéro", r[1])
s.close()
