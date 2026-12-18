"""Le volume du PC : le lire, et le régler sur un nombre précis, de 0 à 100."""

import ctypes  # fournie avec Python ; permet d'appeler les fonctions de Windows
from uuid import UUID  # fournie avec Python ; traduit les longs numéros d'identité de Windows

objets = ctypes.WinDLL("ole32")  # la partie de Windows qui gère les « objets »


def numero(texte):  # texte = un long numéro, écrit comme dans la documentation de Microsoft
    """Traduit un numéro d'identité dans le format de Windows."""
    return UUID(texte).bytes_le  # 16 octets


# Les numéros fixés par Microsoft : ils ne changent jamais.
LISTE = numero("BCDE0395-E52F-467C-8E3D-C4579291692E")  # la liste des sorties de son
LISTE_USAGE = numero("A95664D2-9614-4F35-A746-DE8DB63617E6")  # la façon de s'en servir
REGLAGE = numero("5CDF2C82-841E-4546-9722-0CF74078229A")  # le réglage du volume
TOUT = 23  # « n'importe quelle sorte d'objet », pour Windows

POINTEUR = ctypes.c_void_p  # un endroit de la mémoire
NOMBRE = ctypes.c_int  # un nombre entier
VIRGULE = ctypes.c_float  # un nombre à virgule


def appeler(objet, place, types, *valeurs):  # place = le rang de la fonction dans l'objet
    """Appelle une fonction d'un objet de Windows ; une erreur devient une OSError."""
    table = ctypes.cast(objet, ctypes.POINTER(ctypes.POINTER(POINTEUR)))[0]  # ses fonctions
    # HRESULT = le code de réussite de Windows ; Python signale tout seul les échecs.
    fonction = ctypes.WINFUNCTYPE(ctypes.HRESULT, POINTEUR, *types)(table[place])
    fonction(objet, *valeurs)  # lance la fonction


def rendre(objet):  # appelée quand on n'a plus besoin d'un objet
    """Rend un objet à Windows, pour libérer la mémoire."""
    table = ctypes.cast(objet, ctypes.POINTER(ctypes.POINTER(POINTEUR)))[0]  # ses fonctions
    ctypes.WINFUNCTYPE(ctypes.c_ulong, POINTEUR)(table[2])(objet)  # la n° 2 : « j'ai fini »


# changement = une fonction qui reçoit l'ancien volume ; entendre = vrai pour enlever le mode muet.
def regler(changement, entendre):
    """Change le volume et renvoie le nouveau, de 0 à 100."""
    objets.CoInitialize(None)  # prépare Windows à donner des objets
    liste, sortie, reglage = POINTEUR(), POINTEUR(), POINTEUR()  # trois objets, vides au départ
    try:  # « essaie » ; à la fin, on rendra les objets dans tous les cas
        creer = objets.CoCreateInstance  # la fonction qui crée un objet
        creer.restype = ctypes.HRESULT  # signale les échecs, comme dans appeler()
        creer(LISTE, None, TOUT, LISTE_USAGE, ctypes.byref(liste))  # la liste des sorties
        # N° 4 : la sortie utilisée en ce moment (haut-parleurs ou casque). 0, 1 = sortie, médias.
        appeler(liste, 4, (NOMBRE, NOMBRE, POINTEUR), 0, 1, ctypes.byref(sortie))
        # N° 3 : son réglage de volume.
        types = (ctypes.c_char_p, NOMBRE, POINTEUR, POINTEUR)  # ce que cette fonction attend
        appeler(sortie, 3, types, REGLAGE, TOUT, None, ctypes.byref(reglage))
        ancien = VIRGULE()  # recevra le volume actuel, entre 0 et 1
        appeler(reglage, 9, (POINTEUR,), ctypes.byref(ancien))  # n° 9 : lire le volume
        nouveau = changement(round(ancien.value * 100))  # calcule le nouveau volume
        nouveau = max(0, min(100, nouveau))  # jamais moins de 0, jamais plus de 100
        appeler(reglage, 7, (VIRGULE, POINTEUR), nouveau / 100, None)  # n° 7 : le régler
        if entendre and nouveau:  # tu veux entendre quelque chose
            appeler(reglage, 14, (NOMBRE, POINTEUR), 0, None)  # n° 14 : enlève le mode muet
        return nouveau  # donne le nouveau volume
    finally:  # dans tous les cas, même après une erreur
        for objet in (reglage, sortie, liste):  # du dernier au premier
            if objet:  # il a bien été créé
                rendre(objet)  # on le rend


def mettre(pourcentage):  # pourcentage = le nombre choisi par Gemini
    """Règle le volume sur un nombre précis."""
    try:  # « essaie » de régler
        obtenu = regler(lambda ancien: round(float(pourcentage)), True)  # règle
    except ValueError:  # ce n'est pas un nombre
        return f"{pourcentage} is not a volume. It must be a number from 0 to 100."  # le signale
    except OSError:  # aucun haut-parleur, ou Windows refuse
        return "The volume could not be changed."  # on le signale
    return f"The volume is now {obtenu} percent."  # raconte à Gemini


def bouger(ecart):  # ecart = +10 pour monter, -10 pour baisser
    """Monte ou baisse un peu le volume."""
    try:  # « essaie » de régler
        obtenu = regler(lambda ancien: ancien + ecart, ecart > 0)  # part du volume actuel
    except OSError:  # aucun haut-parleur, ou Windows refuse
        return "The volume could not be changed."  # on le signale
    return f"The volume is now {obtenu} percent."  # raconte à Gemini


if __name__ == "__main__":  # seulement si on lance volume.py directement, pour le tester
    print(bouger(0))  # bouge de 0 : affiche le volume sans le changer
