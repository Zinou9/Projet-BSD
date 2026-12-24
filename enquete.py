"""Enquête : à qui appartient la trace ? Puis déchiffrement du message (Vigenère).

Usage : python enquete.py [dossier_des_images]
Le dossier (par défaut : Empreinte) contient la trace (clé USB) et les empreintes (clé NOM).
"""
import glob
import os
import re
import sys
import unicodedata

import cv2
import numpy as np

from CryptoBox import vigenere_dechiffrer

SEUIL = 0.60
MESSAGE = """YTTOSMW TK BCOSUXKQ PX TWSUMY WFKIGFZ MBUXK.
KZ ZSWCODM OUSYZ CZTB MDK AGKHMU. RD XYEW
UYS MKEAI."""


def lire_image(chemin):
    """Lit une image en niveaux de gris, même si le chemin contient des accents
    (cv2.imread échoue sous Windows avec un 'é' dans le nom du fichier)."""
    try:
        donnees = np.fromfile(chemin, dtype=np.uint8)
    except OSError:
        return None
    return cv2.imdecode(donnees, cv2.IMREAD_GRAYSCALE)


def score(trace, empreinte):
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur = -1
    for angle in range(-60, 61, 3):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        meilleur = max(meilleur, res.max())
    return float(meilleur)


def nom_de(chemin):
    """Nom du suspect, avec ou sans préfixe « clé » :
    'clé USB.png' -> 'USB', 'Clé_MELEZE_1.png' -> 'MELEZE_1', 'MYRTILLE.png' -> 'MYRTILLE'."""
    nom = unicodedata.normalize("NFC", os.path.splitext(os.path.basename(chemin))[0])
    nom = re.sub(r"^cl[eé][\s_-]+", "", nom, flags=re.IGNORECASE)
    return nom.strip(" _-").upper()


def main():
    dossier = sys.argv[1] if len(sys.argv) > 1 else "Empreinte"
    fichiers = sorted(glob.glob(os.path.join(dossier, "*.png")))
    trace_f = [f for f in fichiers if nom_de(f) == "USB"]
    if not trace_f:
        sys.exit(f"Trace introuvable dans '{dossier}' (fichier contenant USB).")
    trace = lire_image(trace_f[0])
    if trace is None:
        sys.exit(f"Impossible de lire la trace : {trace_f[0]}")

    resultats, vus = [], set()
    for f in fichiers:
        nom = nom_de(f)
        if nom == "USB":
            continue
        with open(f, "rb") as fh:
            contenu = fh.read()
        if contenu in vus:          # même image déjà comparée (doublon)
            continue
        vus.add(contenu)
        img = lire_image(f)
        if img is not None:
            resultats.append((score(trace, img), nom))

    if not resultats:
        sys.exit("Aucune empreinte lue : vérifiez le dossier.")
    resultats.sort(reverse=True)
    print(f"{'Suspect':<12}{'Score':>8}")
    for s, nom in resultats:
        print(f"{nom:<12}{s:8.4f}" + ("   <-- COUPABLE" if s > SEUIL else ""))

    coupables = [nom for s, nom in resultats if s > SEUIL]
    if not coupables:
        print(f"\nAucun score > {SEUIL} : la trace n'appartient à personne.")
        print("Réponse : INCONNU")
        return
    cle = coupables[0]
    print(f"\nCoupable : {cle}")
    texte = vigenere_dechiffrer(MESSAGE, cle)
    print(texte)
    print("Code :", texte.rstrip(". \n").split()[-1])


if __name__ == "__main__":
    main()
