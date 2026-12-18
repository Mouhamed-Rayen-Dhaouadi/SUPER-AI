"""Les fenêtres de Windows : les reconnaître, les ouvrir dans Edge, et les fermer."""

import ctypes  # fournie avec Python ; permet d'appeler les fonctions de Windows
import subprocess  # fournie avec Python ; sert à lancer un autre programme
import time  # fournie avec Python ; sert à attendre
import winreg  # fournie avec Python ; lit les réglages de Windows
from ctypes import wintypes  # les types de données de Windows : numéro de fenêtre, texte...
from pathlib import Path  # fournie avec Python ; sert à lire des chemins
from uuid import UUID  # fournie avec Python ; traduit les longs numéros d'identité de Windows

bureau = ctypes.WinDLL("user32")  # la partie de Windows qui gère les fenêtres
noyau = ctypes.WinDLL("kernel32")  # la partie qui gère les programmes
coquille = ctypes.WinDLL("shell32")  # la partie qui gère la barre des tâches
objets = ctypes.WinDLL("ole32")  # la partie qui gère les « objets » de Windows
noyau.OpenProcess.restype = wintypes.HANDLE  # cette fonction donne un grand numéro (64 bits)

FERMER = 0x0010  # le message « ferme-toi » : le même que la croix, l'app peut donc refuser
LIRE_LE_NOM = 0x1000  # le droit minimum : lire le nom d'un programme, rien d'autre
EDGE = r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe"  # où Windows note Edge
PROPRIETAIRE = 4  # demande la fenêtre « mère » d'une petite fenêtre

# Deux numéros fixés par Microsoft : la liste d'infos d'une fenêtre, et l'info « identité ».
LISTE_INFOS = UUID("886D8EEB-8CF2-4446-8D02-CDBA1DBDCF99").bytes_le
IDENTITE = UUID("9F4C2855-9F79-4B39-A8D0-E1D42DE1D5F3").bytes_le + (5).to_bytes(4, "little")


class Valeur(ctypes.Structure):  # la boîte où Windows range une information
    """Une information de Windows : son type, puis son contenu."""

    _fields_ = [  # ce que contient la boîte, dans l'ordre voulu par Windows
        ("type", ctypes.c_ushort),  # 31 = un texte
        ("vide", ctypes.c_ushort * 3),  # de la place réservée, inutile pour nous
        ("texte", ctypes.c_void_p),  # l'endroit de la mémoire où se trouve le texte
        ("suite", ctypes.c_void_p),  # encore de la place réservée
    ]  # fin de la boîte


def identite(fenetre):  # fenetre = le numéro d'une fenêtre
    """Donne l'identité d'une fenêtre dans la barre des tâches (vide si elle n'en a pas)."""
    infos = ctypes.c_void_p()  # recevra la liste d'infos de la fenêtre
    numero = wintypes.HWND(fenetre)  # le numéro, dans le format de Windows
    if coquille.SHGetPropertyStoreForWindow(numero, LISTE_INFOS, ctypes.byref(infos)):
        return ""  # un résultat différent de 0 = Windows refuse : pas d'identité
    table = ctypes.cast(infos, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0]  # ses fonctions
    lire = ctypes.WINFUNCTYPE(  # la fonction n° 5 de cette table : « lire une info »
        ctypes.c_long, ctypes.c_void_p, ctypes.c_char_p, ctypes.POINTER(Valeur)
    )(table[5])
    rendre = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(table[2])  # n° 2 : « j'ai fini »
    valeur = Valeur()  # une boîte vide
    lire(infos, IDENTITE, ctypes.byref(valeur))  # Windows remplit la boîte
    texte = ""  # l'identité, vide au départ
    if valeur.type == 31 and valeur.texte:  # la boîte contient bien un texte
        texte = ctypes.wstring_at(valeur.texte)  # on le recopie
    objets.PropVariantClear(ctypes.byref(valeur))  # vide la boîte, pour libérer la mémoire
    rendre(infos)  # rend la liste à Windows
    return texte  # ex. : MSEdge.www.youtube.com_/


def etiquette(fenetre):  # fenetre = le numéro d'une fenêtre
    """Décrit une fenêtre : |programme|genre|identité| (jamais son titre, qui est privé)."""
    numero = wintypes.DWORD()  # recevra le numéro du programme
    bureau.GetWindowThreadProcessId(wintypes.HWND(fenetre), ctypes.byref(numero))  # le demande
    chemin = ctypes.create_unicode_buffer(1000)  # de la place pour le chemin du programme
    taille = wintypes.DWORD(1000)  # la taille de cette place
    programme = wintypes.HANDLE(noyau.OpenProcess(LIRE_LE_NOM, False, numero))  # y accède
    noyau.QueryFullProcessImageNameW(programme, 0, chemin, ctypes.byref(taille))  # lit le chemin
    noyau.CloseHandle(programme)  # on n'a plus besoin de cet accès
    genre = ctypes.create_unicode_buffer(256)  # de la place pour le genre de la fenêtre
    bureau.GetClassNameW(wintypes.HWND(fenetre), genre, 256)  # lit le genre
    return f"|{Path(chemin.value).name}|{genre.value}|{identite(fenetre)}|".lower()  # minuscules


def trouver(signe):  # signe = un morceau d'étiquette, ex. : |winword.exe|
    """Donne les fenêtres ouvertes dont l'étiquette contient ce signe."""
    objets.CoInitialize(None)  # prépare Windows à donner les identités
    trouvees = []  # la liste des fenêtres, vide au départ

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)  # au format de Windows
    def regarder(fenetre, _):  # Windows l'appelle une fois par fenêtre
        visible = bureau.IsWindowVisible(wintypes.HWND(fenetre))  # on ignore les cachées
        mere = bureau.GetWindow(wintypes.HWND(fenetre), PROPRIETAIRE)  # et les petites fenêtres
        if visible and not mere and signe.lower() in etiquette(fenetre):  # c'est la bonne app
            trouvees.append(fenetre)  # on la garde
        return True  # « continue avec la fenêtre suivante »

    bureau.EnumWindows(regarder, 0)  # passe toutes les fenêtres en revue
    return trouvees  # la liste peut être vide


def ouvrir_edge(adresse, *options):  # options = des réglages en plus, s'il y en a
    """Ouvre une page dans sa propre fenêtre Edge, sans onglets."""
    edge = winreg.QueryValue(winreg.HKEY_LOCAL_MACHINE, EDGE)  # le chemin du programme
    subprocess.Popen([edge, *options, f"--app={adresse}"])  # --app = une fenêtre sans onglets


def demander_fermeture(cibles):  # cibles = une liste de fenêtres
    """Envoie à chaque fenêtre le même message que la croix."""
    for fenetre in cibles:  # une par une
        if bureau.IsWindowEnabled(wintypes.HWND(fenetre)):  # faux si une question l'attend déjà
            bureau.PostMessageW(wintypes.HWND(fenetre), FERMER, 0, 0)  # comme un clic sur la croix


def fermer(signe, patience=4):  # patience = le temps d'attente maximum, en secondes
    """Demande aux fenêtres de se fermer ; dit combien il y en avait, et combien il en reste."""
    cibles = trouver(signe)  # les fenêtres de cette app
    demander_fermeture(cibles)  # leur demande de se fermer
    fin = time.monotonic() + patience  # l'heure à laquelle on arrête d'attendre
    restantes = cibles  # au début, elles sont toutes là
    while restantes and time.monotonic() < fin:  # tant qu'il en reste et qu'on a le temps
        time.sleep(0.2)  # attend un peu
        ouvertes = trouver(signe)  # regarde de nouveau
        restantes = [fenetre for fenetre in cibles if fenetre in ouvertes]  # celles qui restent
    return len(cibles), len(restantes)  # ex. : (2, 0) = deux fenêtres, toutes fermées


if __name__ == "__main__":  # seulement si on lance fenetres.py directement, pour le tester
    for numero_fenetre in trouver("|"):  # le signe « | » est dans toutes les étiquettes
        print(etiquette(numero_fenetre))  # affiche les étiquettes, sans rien fermer
