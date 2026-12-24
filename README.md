# Projet-BSD - CryptoBox

Outil en Python (terminal) pour chiffrer et déchiffrer des messages, sans bibliothèque de cryptographie.

Binôme : BOUDA Mohamed - MATAR Matar

## Contenu

| Séance | Algorithmes |
|---|---|
| TP 1 | César (avec force brute), substitution, transposition par colonnes |
| TP 2 | Vigenère (chiffrer, déchiffrer) et casseur de Vigenère |
| TP 3 | RSA jouet (clés, chiffrer, déchiffrer, casse) et empreintes SHA-256 |

## Lancer l'outil

Il faut Python 3.10 ou plus. Rien à installer.

```
py -3.10 CryptoBox.py test
```

Doit afficher `Tous les tests sont OK.` (sous Linux/Mac : `python3`).

## Commandes

### César, substitution, transposition (TP 1)

```
py -3.10 CryptoBox.py cesar chiffrer BONJOUR -k 3
py -3.10 CryptoBox.py cesar brute ERQMRXU
py -3.10 CryptoBox.py substitution chiffrer ATTAQUE -k QWERTYUIOPASDFGHJKLZXCVBNM
py -3.10 CryptoBox.py transposition chiffrer RENDEZVOUSAMIDI -k PORTE
```

Pour déchiffrer, remplacer `chiffrer` par `dechiffrer`.

### Vigenère (TP 2)

```
py -3.10 CryptoBox.py vigenere chiffrer "ATTAQUE A L'AUBE" -k CLE
py -3.10 CryptoBox.py vigenere dechiffrer "CEXCBYG L P'CFFG" -k CLE
py -3.10 CryptoBox.py vigenere casser -L 9 -f texte.txt
py -3.10 CryptoBox.py vigenere brute -f texte.txt
```

- `casser` : retrouve la clé à partir de la longueur `-L`, puis affiche le début du texte déchiffré.
- `brute` : essaie les longueurs de clé 2 à 10. La bonne est la plus petite qui donne un texte lisible.
- `-f fichier.txt` : lit le texte chiffré dans un fichier.

### RSA jouet (TP 3)

```
py -3.10 CryptoBox.py rsa cles -p 5 -q 11 -e 3
py -3.10 CryptoBox.py rsa chiffrer BSD -n 55 -e 3
py -3.10 CryptoBox.py rsa dechiffrer "1 2 27" -n 55 -d 27
py -3.10 CryptoBox.py rsa casser "10165 7581 20602 111 20602 6534 20181 18475" -n 21311 -e 17
```

- `cles` : calcule n, phi et d à partir de p, q et e.
- `chiffrer` / `dechiffrer` : une lettre (A = 0 ... Z = 25) donne un nombre.
- `casser` : à partir de la clé publique (n, e) seulement, retrouve p et q, puis d, puis déchiffre.

### SHA-256 (TP 3)

```
py -3.10 CryptoBox.py sha texte abc
py -3.10 CryptoBox.py sha texte BSD
py -3.10 CryptoBox.py sha fichier a.txt
py -3.10 CryptoBox.py sha comparer a.txt b.txt
py -3.10 CryptoBox.py sha brute e4b0515c6c892bfdf42abde18cf2880906f9f748379163192033161798cc59df
```

- `texte` / `fichier` : affiche l'empreinte SHA-256.
- `comparer` : indique si deux fichiers sont identiques ou modifiés.
- `brute` : retrouve un mot de passe de 4 lettres majuscules à partir de son empreinte.

#### Tests SHA-256

Empreintes de référence (vérifiées par `py -3.10 CryptoBox.py test`) :

| Texte | Empreinte SHA-256 |
|---|---|
| `abc` | `ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad` |
| texte vide | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `BSD` | `49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93` |

Test de la comparaison de fichiers (PowerShell) :

```
echo "bonjour" > a.txt
echo "bonjour" > b.txt
echo "bonsoir" > c.txt
py -3.10 CryptoBox.py sha comparer a.txt b.txt
py -3.10 CryptoBox.py sha comparer a.txt c.txt
```

Résultat attendu : `IDENTIQUES` pour `a.txt` / `b.txt`, puis `DIFFERENTS (modifié)` pour `a.txt` / `c.txt`.

## Comment ça marche

### Vigenère

Chaque lettre du message est décalée comme dans César, mais le décalage change selon la lettre de la clé (A = 0, B = 1, ..., Z = 25). La clé est répétée.

- Le texte est mis en majuscules et les accents sont retirés.
- Espaces, chiffres et ponctuation sont recopiés tels quels.
- La clé n'avance que sur les lettres : sur un espace ou une virgule, on ne consomme pas de lettre de clé.
- Chiffrer : `C = (M + décalage) mod 26`. Déchiffrer : `M = (C - décalage) mod 26`.

Fonctions : `vigenere_chiffrer`, `vigenere_dechiffrer` (elles utilisent `vigenere(texte, cle, sens)` avec `sens = 1` ou `-1`).

### Casseur de Vigenère

La clé a une longueur L connue. Les lettres 1, 1+L, 1+2L... ont toutes été décalées par la même lettre de clé, donc chaque colonne est un simple César.

1. On garde seulement les lettres du texte chiffré.
2. On découpe en L colonnes (`lettres[j::L]`).
3. Dans chaque colonne, on cherche la lettre la plus fréquente : en français, c'est un E chiffré.
4. Décalage = (lettre trouvée - E) mod 26. La lettre de clé est la lettre de ce rang.
5. On assemble les L lettres : c'est la clé. On vérifie en déchiffrant.

Fonction : `vigenere_casser(texte, L)`. Le casseur marche sur tout texte français assez long (le calcul des fréquences est fiable seulement s'il y a assez de lettres par colonne).

Mode `brute` : si L est inconnue, on appelle le casseur pour L = 2 à 10 et on lit les débuts de texte.

### RSA jouet

- Clés : `n = p x q`, `phi = (p - 1) x (q - 1)`. On vérifie qu'aucun nombre de 2 à e ne divise à la fois e et phi. Puis on cherche `d` en essayant 1, 2, 3... jusqu'à `(e x d) mod phi = 1`.
- `puissance_mod(m, e, n)` : `r = 1`, puis on répète e fois `r = (r x m) mod n`. Pas de `pow(m, e, n)`.
- Chiffrer : `c = puissance_mod(m, e, n)`. Déchiffrer : `m = puissance_mod(c, d, n)`. Chaque lettre est chiffrée seule.
- Casse : on essaie les diviseurs 2, 3, 4... de n jusqu'à trouver p, puis `q = n / p`, puis phi et d. Cela marche ici parce que n est petit ; avec un vrai RSA (n de 2048 bits), c'est impossible en pratique.

Fonctions : `rsa_cles`, `puissance_mod`, `rsa_chiffrer_mot`, `rsa_dechiffrer_mot`, `rsa_casser`.

### SHA-256

On utilise `hashlib` (autorisé pour cette partie). Les fichiers sont lus par blocs. Deux fichiers sont identiques si leurs empreintes sont égales. Le mode `brute` calcule l'empreinte de AAAA, AAAB... ZZZZ (26^4 = 456 976 essais) et s'arrête quand elle correspond.

Fonctions : `sha256_texte`, `sha256_fichier`, `fichiers_identiques`, `sha256_brute`.

### Structure du code

- Utilitaires : `nettoyer`, `normaliser`, vérifications de clés.
- Un groupe de fonctions par algorithme.
- `tests()` : vérifie tous les exemples des énoncés.
- `main()` : interface en ligne de commande (`argparse`).

## Théorie

### RSA : clé publique, clé privée

RSA est un chiffrement **asymétrique** : on utilise deux clés différentes.

- **Clé publique (n, e)** : tout le monde peut la connaître. Elle sert à **chiffrer**.
- **Clé privée (n, d)** : elle reste secrète. Elle sert à **déchiffrer**.

On part de deux nombres premiers p et q. On calcule `n = p x q` et `phi = (p - 1) x (q - 1)`. On choisit e premier avec phi, puis d tel que `(e x d) mod phi = 1`. Chiffrer : `c = m^e mod n`. Déchiffrer : `m = c^d mod n`, car e et d sont inverses l'un de l'autre modulo phi.

Exemple du TP : p = 5, q = 11, e = 3 donnent n = 55, phi = 40 et d = 27. Le message 9 est chiffré en 14, et 14 est déchiffré en 9.

Avantage par rapport à César ou Vigenère : il n'y a pas de secret à échanger à l'avance. Quelqu'un peut chiffrer pour nous avec notre clé publique, et seul celui qui a d peut lire.

### Pourquoi RSA est sûr (et pourquoi notre version jouet ne l'est pas)

La sécurité repose sur un problème difficile : **factoriser n**. Connaître n et e ne suffit pas pour trouver d : il faut connaître phi, donc p et q. Multiplier deux grands premiers est facile, mais retrouver p et q à partir de n = p x q est extrêmement long quand n est grand. Avec un vrai RSA, n fait 2048 bits ou plus (environ 600 chiffres), et aucun ordinateur actuel ne le factorise en temps raisonnable.

Dans notre TP, n est minuscule (par exemple 21311 = 101 x 211). La commande `rsa casser` retrouve p en essayant les diviseurs 2, 3, 4... en une fraction de seconde, puis calcule phi et d. C'est exactement l'attaque du challenge « casse RSA ». De plus, chiffrer chaque lettre séparément donne seulement 26 valeurs possibles : on pourrait aussi tout chiffrer avec la clé publique et comparer. Notre RSA sert donc à comprendre le principe, pas à protéger un secret.

### SHA-256 : fonction de hachage

SHA-256 transforme n'importe quel texte ou fichier en une **empreinte** de 256 bits (64 caractères hexadécimaux), toujours de la même taille.

- **Déterministe** : le même texte donne toujours la même empreinte.
- **Sens unique** : à partir de l'empreinte, on ne peut pas retrouver le texte. Il n'existe pas de fonction inverse. La seule méthode est d'essayer des textes jusqu'à tomber sur la bonne empreinte, c'est ce que fait `sha brute` pour un mot de passe de 4 lettres (26^4 = 456 976 essais, quasi instantané). Pour un mot de passe long, ce nombre devient énorme.
- **Effet avalanche** : changer un tout petit détail du texte change complètement l'empreinte. Exemple avec notre outil :

| Texte | Empreinte SHA-256 |
|---|---|
| `BSD` | `49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93` |
| `BSE` | `a44616f05ef4f6545d49ed023eb3c9a3fc4638ddab9c070de94ff615805da786` |

Une seule lettre change (D devient E), et 140 bits sur 256 sont différents (environ la moitié). Il est donc impossible de deviner qu'un texte est « proche » d'un autre à partir des empreintes.

Utilité : vérifier l'**intégrité** d'un fichier (si un seul octet change, l'empreinte change : c'est la commande `sha comparer`) et stocker des mots de passe sans les garder en clair.

### Gestion des erreurs

Si un fichier n'existe pas, l'outil n'affiche pas de plantage mais un message clair :

```
py -3.10 CryptoBox.py sha fichier absent.txt
Erreur : [Errno 2] No such file or directory: 'absent.txt'
```

Les clés invalides (clé de substitution incomplète, e non valide pour phi, etc.) sont gérées de la même façon.

## Enquête : « L'interro a fuité » (Team 29)

### Lancer le programme

```
py -3.10 -m pip install opencv-python
py -3.10 enquete.py
```

Le dossier `Empreinte` contient la trace (`clé USB.png`) et les empreintes des suspects (`clé NOM.png`). `enquete.py` doit être à côté de `CryptoBox.py`.

### Méthode

1. Pour chaque suspect, on calcule le score de ressemblance avec la trace (fonction `score` de l'énoncé : on redimensionne, on fait tourner la trace de -60° à +60° par pas de 3°, puis `matchTemplate` compare le centre de la trace à l'empreinte ; on garde le meilleur score).
2. **Seuil : 0,60.** Au-dessus, l'empreinte est celle du coupable. En dessous, ce n'est pas elle.
3. Si un suspect dépasse 0,60, sa clé est la clé de Vigenère : le programme déchiffre le message avec notre module `vigenere_dechiffrer` et affiche le mot qui suit « LE CODE EST ».
4. Si personne ne dépasse 0,60, la réponse est `INCONNU`.

Les images en double sont ignorées. Le programme lit les images avec `numpy` et `cv2.imdecode`, car `cv2.imread` ne sait pas ouvrir un fichier dont le nom contient un accent (`clé`) sous Windows.

### Test du programme

Pour vérifier le cas « coupable trouvé », nous avons fabriqué une fausse trace (empreinte LILAS tournée de 24° et floutée) et un message chiffré avec la clé LILAS. Le programme donne à LILAS un score d'environ 0,96, les autres restent entre 0,20 et 0,32, et le message est bien déchiffré.

### Tableau des scores

Scores obtenus avec la trace de la team 29, pour les 49 empreintes comparées (du plus haut au plus bas) :

| Rang | Suspect | Score |
|---|---|---|
| 1 | MYRTILLE | 0,4643 |
| 2 | CANNELLE | 0,4262 |
| 3 | PECHER | 0,4254 |
| 4 | OLIVIER | 0,4114 |
| 5 | MENTHE | 0,4041 |
| 6 | NOISETTE | 0,3932 |
| 7 | AMANDE | 0,3901 |
| 8 | VANILLE | 0,3761 |
| 9 | ORANGER | 0,3658 |
| 10 | PLATANE | 0,3501 |
| 11 | LAVANDE | 0,3474 |
| 12 | COTON | 0,3465 |
| 13 | EBENE | 0,3419 |
| 14 | LILAS (nous) | 0,3416 |
| 15 | ANIS | 0,3334 |
| 16 | JASMIN | 0,3288 |
| 17 | MUSCADE | 0,3251 |
| 18 | TAMARIN | 0,3243 |
| 19 | PIMENT | 0,3095 |
| 20 | PIVOINE | 0,3093 |
| 21 | ERABLE | 0,3036 |
| 22 | ORCHIDEE | 0,3014 |
| 23 | SAPIN | 0,3014 |
| 24 | SEQUOIA | 0,2977 |
| 25 | POIVRIER | 0,2972 |
| 26 | CERISIER | 0,2953 |
| 27 | CHENE | 0,2927 |
| 28 | NOYER | 0,2925 |
| 29 | SAFRAN | 0,2924 |
| 30 | MIMOSA | 0,2879 |
| 31 | CITRON | 0,2840 |
| 32 | FUSAIN | 0,2818 |
| 33 | CORIANDRE | 0,2742 |
| 34 | FIGUIER | 0,2735 |
| 35 | MELEZE | 0,2721 |
| 36 | BOULEAU | 0,2710 |
| 37 | FRAMBOISE | 0,2706 |
| 38 | HETRE | 0,2704 |
| 39 | BASILIC | 0,2672 |
| 40 | CUMIN | 0,2671 |
| 41 | TILLEUL | 0,2632 |
| 42 | PEUPLIER | 0,2568 |
| 43 | TULIPE | 0,2551 |
| 44 | ACACIA | 0,2441 |
| 45 | BAMBOU | 0,2425 |
| 46 | ROMARIN | 0,2326 |
| 47 | CYPRES | 0,2242 |
| 48 | GINGEMBRE | 0,2237 |
| 49 | GLYCINE | 0,1719 |

Seuil utilisé : **0,60**. Aucun suspect ne le dépasse : le meilleur score est 0,4643 (MYRTILLE).

### Le piège rencontré

**Faux doigt.** Aucune des 49 empreintes ne dépasse 0,60 : le meilleur score est 0,46 (MYRTILLE), puis 0,43 (CANNELLE) et 0,43 (PECHER). Une vraie correspondance donne un score bien plus élevé (environ 0,96 dans notre test), donc ces valeurs sont des ressemblances partielles : la trace (une boucle tournée, floue et avec des trous) ressemble un peu à plusieurs empreintes à spirale, mais elle ne correspond à aucune.

Pour vérifier, nous avons aussi déchiffré le message avec les clés des 49 suspects : aucune ne donne un texte français se terminant par « LE CODE EST ». Ce résultat confirme que le coupable n'est pas dans la promo comparée. La réponse est donc `INCONNU`.

Les empreintes MYRTILLE et CANNELLE auraient pu passer pour un **faux jumeau** (très ressemblante mais avec un score plus bas que le vrai coupable). Mais sans score au-dessus du seuil, il n'y a pas de vrai coupable à départager.

### Bonus : empreinte annotée

*(À ajouter seulement si un coupable est trouvé : image de son empreinte avec un cadre indiquant où la trace a été prise.)*

## Captures d'écran

Ajouter ici les captures de : `test`, `vigenere casser`, `rsa dechiffrer`, `rsa casser`, `sha brute`.

## Limites

- Le casseur suppose un texte en français assez long.
- Le RSA jouet n'est pas sûr : n est petit et chaque lettre est chiffrée seule.
- `sha brute` ne teste que 4 lettres majuscules.
- Après déchiffrement d'une transposition, les `X` de remplissage restent à la fin.
