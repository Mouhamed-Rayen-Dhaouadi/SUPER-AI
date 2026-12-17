"""L'icône près de l'horloge : ouvrir JARVIS, couper le micro, ou quitter."""

import os  # fournie avec Python ; sert ici à arrêter le veilleur d'un coup
import signal  # fournie avec Python ; les ordres qu'on peut envoyer à un programme
import threading  # fournie avec Python ; sert à faire deux choses en même temps

from PIL import Image, ImageDraw  # Pillow : dessine des images
from pystray import Icon, Menu, MenuItem  # pystray : met une icône près de l'horloge

BLEU = (64, 180, 255)  # le bleu du visage de JARVIS : rouge, vert, bleu, de 0 à 255
GRIS = (140, 140, 140)  # la couleur de l'icône quand le micro est coupé
ROUGE = (255, 70, 70)  # la couleur de la barre quand le micro est coupé

micro = threading.Event()  # un interrupteur ; veilleur.py le regarde avant d'écouter
micro.set()  # set = allumé ; clear = coupé


def dessiner(allume):  # True = le micro est allumé
    """Dessine un anneau et un point, comme le visage de JARVIS."""
    couleur = BLEU if allume else GRIS  # bleu si le micro est allumé, gris sinon
    image = Image.new("RGBA", (256, 256))  # une image transparente de 256 pixels de côté
    crayon = ImageDraw.Draw(image)  # l'outil qui dessine dessus
    # Les quatre nombres d'un rond : gauche, haut, droite, bas.
    crayon.ellipse((16, 16, 240, 240), outline=couleur, width=32)  # l'anneau
    crayon.ellipse((84, 84, 172, 172), fill=couleur)  # le point au milieu
    if not allume:  # le micro est coupé
        crayon.line((36, 220, 220, 36), fill=ROUGE, width=36)  # une barre rouge en travers
    return image  # Windows la réduira à la taille de l'icône


def titre():  # le petit texte affiché quand la souris passe sur l'icône
    # « A if condition else B » veut dire : A si la condition est vraie, sinon B.
    return "JARVIS attend « Hey Jarvis »" if micro.is_set() else "JARVIS : micro coupé"


def texte_micro(choix):  # le texte du 2e choix ; pystray le redemande après chaque clic
    # Le menu dit ce que le clic va faire, pas ce qui se passe maintenant.
    return "Couper le micro" if micro.is_set() else "Rallumer le micro"


def basculer(icone):  # lancée par le 2e choix ; pystray lui donne l'icône
    """Coupe le micro s'il est allumé, le rallume s'il est coupé."""
    if micro.is_set():  # il est allumé
        micro.clear()  # on le coupe
    else:  # il est coupé
        micro.set()  # on le rallume
    icone.icon = dessiner(micro.is_set())  # change le dessin
    icone.title = titre()  # change le petit texte


def quitter(icone):  # lancée par le 3e choix
    """Arrête le veilleur. Si JARVIS est ouvert, sa fenêtre reste ouverte."""
    icone.visible = False  # retire l'icône, sinon elle resterait affichée pour rien
    os.kill(os.getpid(), signal.SIGTERM)  # le veilleur s'envoie l'ordre « arrête-toi »


def installer(ouvrir):  # reçoit la fonction qui ouvre JARVIS
    """Met l'icône près de l'horloge, avec son menu."""

    def ouvrir_a_cote():  # lancée par le 1er choix, ou par un simple clic sur l'icône
        threading.Thread(target=ouvrir, daemon=True).start()  # à côté : le menu reste libre

    menu = Menu(  # les trois choix, de haut en bas
        MenuItem("Ouvrir JARVIS", ouvrir_a_cote, default=True),  # default = le simple clic
        MenuItem(texte_micro, basculer),  # son texte change avec le micro
        MenuItem("Quitter", quitter),  # arrête le veilleur
    )  # fin du menu
    icone = Icon("JARVIS", dessiner(True), titre(), menu)  # son nom, son dessin, son texte...
    icone.run_detached()  # l'affiche et la fait vivre à côté ; le programme continue
    return icone  # la donne à veilleur.py, qui la retirera à la fin
