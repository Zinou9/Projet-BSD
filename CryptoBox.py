#!/usr/bin/env python3
"""CryptoBox - brique 1 : César, substitution, transposition par colonnes.

Convention : lettres majuscules A-Z uniquement, sans espaces ni accents.
Aucune bibliothèque de cryptographie n'est utilisée.
"""
import argparse
import string

ALPHABET = string.ascii_uppercase


# ---------- Utilitaires ----------
def nettoyer(texte):
    """Met en majuscules, retire accents (cas courants), espaces et ponctuation."""
    accents = {"É": "E", "È": "E", "Ê": "E", "Ë": "E", "À": "A", "Â": "A",
               "Ä": "A", "Î": "I", "Ï": "I", "Ô": "O", "Ö": "O", "Ù": "U",
               "Û": "U", "Ü": "U", "Ç": "C", "Œ": "OE", "Æ": "AE"}
    texte = texte.upper()
    texte = "".join(accents.get(c, c) for c in texte)
    return "".join(c for c in texte if c in ALPHABET)


def verifier_cle_substitution(cle):
    cle = cle.upper()
    if len(cle) != 26 or set(cle) != set(ALPHABET):
        raise ValueError("La clé de substitution doit contenir les 26 lettres "
                         "de l'alphabet, chacune une seule fois.")
    return cle


def verifier_motcle(motcle):
    motcle = nettoyer(motcle)
    if not motcle:
        raise ValueError("Le mot-clé doit contenir au moins une lettre.")
    return motcle


# ---------- César ----------
def cesar_chiffrer(message, k):
    return "".join(ALPHABET[(ALPHABET.index(c) + k) % 26] for c in nettoyer(message))


def cesar_dechiffrer(message, k):
    return cesar_chiffrer(message, -k)


def cesar_force_brute(message):
    """Retourne la liste des 25 candidats [(k, texte), ...]."""
    return [(k, cesar_dechiffrer(message, k)) for k in range(1, 26)]


# ---------- Substitution ----------
def substitution_chiffrer(message, cle):
    cle = verifier_cle_substitution(cle)
    return "".join(cle[ALPHABET.index(c)] for c in nettoyer(message))


def substitution_dechiffrer(message, cle):
    cle = verifier_cle_substitution(cle)
    return "".join(ALPHABET[cle.index(c)] for c in nettoyer(message))


# ---------- Transposition par colonnes ----------
def _ordre_colonnes(motcle):
    """Indices des colonnes dans l'ordre alphabétique (à égalité : de gauche à droite)."""
    return sorted(range(len(motcle)), key=lambda i: (motcle[i], i))


def transposition_chiffrer(message, motcle):
    motcle = verifier_motcle(motcle)
    msg = nettoyer(message)
    n = len(motcle)
    if len(msg) % n:
        msg += "X" * (n - len(msg) % n)
    return "".join(msg[col::n] for col in _ordre_colonnes(motcle))


def transposition_dechiffrer(message, motcle):
    motcle = verifier_motcle(motcle)
    msg = nettoyer(message)
    n = len(motcle)
    if len(msg) % n:
        raise ValueError(f"Longueur du message ({len(msg)}) non multiple de "
                         f"la taille du mot-clé ({n}).")
    lignes = len(msg) // n
    colonnes = {}
    for rang, col in enumerate(_ordre_colonnes(motcle)):
        colonnes[col] = msg[rang * lignes:(rang + 1) * lignes]
    return "".join(colonnes[c][r] for r in range(lignes) for c in range(n))


# ---------- Vigenère ----------
ACCENTS = {"É": "E", "È": "E", "Ê": "E", "Ë": "E", "À": "A", "Â": "A",
           "Ä": "A", "Î": "I", "Ï": "I", "Ô": "O", "Ö": "O", "Ù": "U",
           "Û": "U", "Ü": "U", "Ç": "C"}


def normaliser(texte):
    """Majuscules, accents retirés ; espaces, chiffres et ponctuation conservés."""
    return "".join(ACCENTS.get(c, c) for c in texte.upper())


def vigenere(texte, cle, sens):
    """sens=1 : chiffre, sens=-1 : déchiffre. La clé n'avance que sur les lettres."""
    cle = nettoyer(cle)
    if not cle:
        raise ValueError("La clé doit contenir au moins une lettre.")
    res, i = [], 0
    for c in normaliser(texte):
        if c in ALPHABET:
            decalage = ALPHABET.index(cle[i % len(cle)])
            res.append(ALPHABET[(ALPHABET.index(c) + sens * decalage) % 26])
            i += 1
        else:
            res.append(c)
    return "".join(res)


def vigenere_chiffrer(texte, cle):
    return vigenere(texte, cle, 1)


def vigenere_dechiffrer(texte, cle):
    return vigenere(texte, cle, -1)


def lettre_la_plus_frequente(colonne):
    comptes = {}
    for c in colonne:
        comptes[c] = comptes.get(c, 0) + 1
    return max(sorted(comptes), key=lambda c: comptes[c])


def vigenere_casser(texte, L):
    """Retrouve la clé de longueur L : lettre la plus fréquente de chaque colonne = E."""
    lettres = nettoyer(texte)
    cle = ""
    for j in range(L):
        colonne = lettres[j::L]
        freq = lettre_la_plus_frequente(colonne)
        decalage = (ALPHABET.index(freq) - ALPHABET.index("E")) % 26
        cle += ALPHABET[decalage]
    return cle


# ---------- RSA jouet ----------
def puissance_mod(m, e, n):
    """m^e mod n, calculé à la main : r = 1 puis r = (r * m) mod n, e fois."""
    r = 1
    for _ in range(e):
        r = (r * m) % n
    return r


def rsa_cles(p, q, e):
    """Retourne (n, phi, d) à partir de p, q et e."""
    n = p * q
    phi = (p - 1) * (q - 1)
    if n <= 25:
        raise ValueError("Il faut n > 25.")
    for i in range(2, e + 1):
        if e % i == 0 and phi % i == 0:
            raise ValueError(f"e = {e} n'est pas valide : {i} divise e et phi.")
    d = 1
    while (e * d) % phi != 1:
        d += 1
        if d > phi:
            raise ValueError("Aucun d trouvé : e n'est pas inversible modulo phi.")
    return n, phi, d


def rsa_chiffrer_mot(mot, e, n):
    """Chaque lettre (A=0..Z=25) est chiffrée seule. Retourne une liste de nombres."""
    return [puissance_mod(ALPHABET.index(c), e, n) for c in nettoyer(mot)]


def rsa_dechiffrer_mot(nombres, d, n):
    """Retourne le mot obtenu en déchiffrant chaque nombre."""
    return "".join(ALPHABET[puissance_mod(c, d, n)] for c in nombres)


def rsa_casser(n, e):
    """Casse RSA jouet : cherche p (plus petit diviseur de n), puis q, phi, d."""
    p = 2
    while p * p <= n and n % p != 0:
        p += 1
    if n % p != 0:
        raise ValueError("n est premier : impossible de le factoriser.")
    q = n // p
    _, phi, d = rsa_cles(p, q, e)
    return p, q, phi, d


# ---------- Empreintes SHA-256 (hashlib autorisé) ----------
import hashlib


def sha256_texte(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def sha256_fichier(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(65536), b""):
            h.update(bloc)
    return h.hexdigest()


def fichiers_identiques(chemin1, chemin2):
    return sha256_fichier(chemin1) == sha256_fichier(chemin2)


def sha256_brute(empreinte, longueur=4):
    """Teste AAAA, AAAB, ... ZZZZ ; retourne le mot de même empreinte (ou None)."""
    empreinte = empreinte.strip().lower()
    mot = [0] * longueur
    while True:
        candidat = "".join(ALPHABET[i] for i in mot)
        if sha256_texte(candidat) == empreinte:
            return candidat
        i = longueur - 1
        while i >= 0 and mot[i] == 25:
            mot[i] = 0
            i -= 1
        if i < 0:
            return None
        mot[i] += 1


# ---------- Tests ----------
def tests():
    assert cesar_chiffrer("BONJOUR", 3) == "ERQMRXU"
    assert cesar_dechiffrer("ERQMRXU", 3) == "BONJOUR"
    assert (3, "BONJOUR") in cesar_force_brute("ERQMRXU")
    cle = "QWERTYUIOPASDFGHJKLZXCVBNM"
    assert substitution_chiffrer("ATTAQUE", cle) == "QZZQJXT"
    assert substitution_dechiffrer("QZZQJXT", cle) == "ATTAQUE"
    assert transposition_chiffrer("RENDEZVOUSAMIDI", "PORTE") == "ESIEVMRZANOIDUD"
    assert transposition_dechiffrer("ESIEVMRZANOIDUD", "PORTE") == "RENDEZVOUSAMIDI"
    # Mot-clé à lettres répétées + remplissage par X
    m = transposition_chiffrer("BONJOUR", "ABBA")
    assert transposition_dechiffrer(m, "ABBA") == "BONJOURX"
    # Vigenère
    assert vigenere_chiffrer("ATTAQUE A L'AUBE", "CLE") == "CEXCBYG L P'CFFG"
    assert vigenere_chiffrer("LA CLE, 14H", "TP") == "EP VAX, 14W"
    assert vigenere_dechiffrer("CEXCBYG L P'CFFG", "CLE") == "ATTAQUE A L'AUBE"
    assert vigenere_dechiffrer("EP VAX, 14W", "TP") == "LA CLE, 14H"
    # RSA
    assert rsa_cles(5, 11, 3) == (55, 40, 27)
    assert puissance_mod(9, 3, 55) == 14 and puissance_mod(14, 27, 55) == 9
    assert rsa_chiffrer_mot("BSD", 3, 55) == [1, 2, 27]
    assert rsa_cles(61, 53, 17)[0::2] == (3233, 2753)
    assert puissance_mod(65, 17, 3233) == 2790
    assert rsa_dechiffrer_mot([1, 2, 27], 27, 55) == "BSD"
    # SHA-256
    assert sha256_texte("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert sha256_texte("") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    assert sha256_texte("BSD") == "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93"
    print("Tous les tests sont OK.")


# ---------- Interface terminal ----------
def main():
    p = argparse.ArgumentParser(description="CryptoBox")
    sub = p.add_subparsers(dest="algo")

    c = sub.add_parser("cesar", help="chiffrement de César")
    c.add_argument("action", choices=["chiffrer", "dechiffrer", "brute"])
    c.add_argument("message")
    c.add_argument("-k", "--cle", type=int, help="décalage (0-25)")

    s = sub.add_parser("substitution", help="substitution monoalphabétique")
    s.add_argument("action", choices=["chiffrer", "dechiffrer"])
    s.add_argument("message")
    s.add_argument("-k", "--cle", required=True, help="alphabet de 26 lettres")

    t = sub.add_parser("transposition", help="transposition par colonnes")
    t.add_argument("action", choices=["chiffrer", "dechiffrer"])
    t.add_argument("message")
    t.add_argument("-k", "--cle", required=True, help="mot-clé")

    v = sub.add_parser("vigenere", help="Vigenère : chiffrer, déchiffrer, casser")
    v.add_argument("action", choices=["chiffrer", "dechiffrer", "casser", "brute"])
    v.add_argument("message", nargs="?", help="texte (ou utiliser -f)")
    v.add_argument("-k", "--cle", help="clé (chiffrer/dechiffrer)")
    v.add_argument("-L", "--longueur", type=int, help="longueur de la clé (casser)")
    v.add_argument("-f", "--fichier", help="lire le texte dans un fichier")

    r = sub.add_parser("rsa", help="RSA jouet")
    r.add_argument("action", choices=["cles", "chiffrer", "dechiffrer", "casser"])
    r.add_argument("message", nargs="?", help="mot (chiffrer) ou nombres entre guillemets")
    r.add_argument("-p", type=int)
    r.add_argument("-q", type=int)
    r.add_argument("-e", type=int)
    r.add_argument("-d", type=int)
    r.add_argument("-n", type=int)

    h = sub.add_parser("sha", help="empreintes SHA-256")
    h.add_argument("action", choices=["texte", "fichier", "comparer", "brute"])
    h.add_argument("arg1", help="texte, fichier ou empreinte")
    h.add_argument("arg2", nargs="?", help="second fichier (comparer)")

    sub.add_parser("test", help="lance les tests")
    a = p.parse_args()

    try:
        if a.algo == "cesar":
            if a.action == "brute":
                for k, txt in cesar_force_brute(a.message):
                    print(f"k={k:2d} : {txt}")
            else:
                if a.cle is None:
                    p.error("-k est requis pour chiffrer/dechiffrer")
                f = cesar_chiffrer if a.action == "chiffrer" else cesar_dechiffrer
                print(f(a.message, a.cle))
        elif a.algo == "substitution":
            f = substitution_chiffrer if a.action == "chiffrer" else substitution_dechiffrer
            print(f(a.message, a.cle))
        elif a.algo == "transposition":
            f = transposition_chiffrer if a.action == "chiffrer" else transposition_dechiffrer
            print(f(a.message, a.cle))
        elif a.algo == "vigenere":
            if a.fichier:
                with open(a.fichier, encoding="utf-8") as fh:
                    texte = fh.read()
            elif a.message:
                texte = a.message
            else:
                p.error("donnez un message ou -f fichier")
            if a.action in ("chiffrer", "dechiffrer"):
                if not a.cle:
                    p.error("-k est requis")
                f = vigenere_chiffrer if a.action == "chiffrer" else vigenere_dechiffrer
                print(f(texte, a.cle))
            elif a.action == "casser":
                if not a.longueur:
                    p.error("-L est requis")
                cle = vigenere_casser(texte, a.longueur)
                print("Clé trouvée :", cle)
                print(vigenere_dechiffrer(texte, cle)[:300])
            else:  # brute : L = 2 à 10
                for L in range(2, 11):
                    cle = vigenere_casser(texte, L)
                    apercu = vigenere_dechiffrer(texte, cle)[:60].replace("\n", " ")
                    print(f"L={L:2d} clé={cle:<10} {apercu}")
        elif a.algo == "rsa":
            if a.action == "cles":
                if None in (a.p, a.q, a.e):
                    p.error("-p, -q et -e sont requis")
                n, phi, d = rsa_cles(a.p, a.q, a.e)
                print(f"n = {n}, phi = {phi}, d = {d}")
            elif a.action == "chiffrer":
                if None in (a.n, a.e) or not a.message:
                    p.error("un mot, -n et -e sont requis")
                print(" ".join(map(str, rsa_chiffrer_mot(a.message, a.e, a.n))))
            elif a.action == "dechiffrer":
                if None in (a.n, a.d) or not a.message:
                    p.error("des nombres, -n et -d sont requis")
                print(rsa_dechiffrer_mot([int(x) for x in a.message.split()], a.d, a.n))
            else:
                if None in (a.n, a.e) or not a.message:
                    p.error("des nombres, -n et -e sont requis")
                pp, qq, phi, d = rsa_casser(a.n, a.e)
                print(f"p = {pp}, q = {qq}, phi = {phi}, d = {d}")
                print(rsa_dechiffrer_mot([int(x) for x in a.message.split()], d, a.n))
        elif a.algo == "sha":
            if a.action == "texte":
                print(sha256_texte(a.arg1))
            elif a.action == "fichier":
                print(sha256_fichier(a.arg1))
            elif a.action == "comparer":
                if not a.arg2:
                    p.error("deux fichiers sont requis")
                print("IDENTIQUES" if fichiers_identiques(a.arg1, a.arg2) else "DIFFERENTS (modifié)")
            else:
                mot = sha256_brute(a.arg1)
                print("Mot de passe trouvé :", mot if mot else "aucun (4 lettres majuscules)")
        elif a.algo == "test":
            tests()
        else:
            p.print_help()
    except ValueError as e:
        p.exit(1, f"Erreur : {e}\n")


if __name__ == "__main__":
    main()
