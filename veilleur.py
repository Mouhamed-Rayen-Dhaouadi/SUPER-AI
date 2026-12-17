"""Le veilleur : il attend « Hey Jarvis » toute la journée, puis il réveille JARVIS."""

import subprocess  # fournie avec Python ; sert à lancer un autre programme
import sys  # fournie avec Python ; donne le chemin de Python
import threading  # fournie avec Python ; sert à faire deux choses en même temps
import time  # fournie avec Python ; sert à attendre
import winsound  # fournie avec Python sur Windows ; sert à faire un bip
from pathlib import Path  # fournie avec Python ; sert à écrire des chemins de fichiers
from queue import Empty  # l'erreur « boîte vide » : le micro ne donne plus de son

import sounddevice as sd  # accès au micro

import icone  # notre fichier icone.py : l'icône près de l'horloge
import reveil  # notre fichier reveil.py : reconnaît « Hey Jarvis »
import sonnette  # notre fichier sonnette.py : prévient JARVIS

JARVIS = Path(__file__).with_name("app.py")  # le programme à ouvrir, dans le même dossier
UNIQUE = r"\\.\pipe\jarvis-veilleur"  # un nom que seul le premier veilleur peut prendre
verrou = threading.Lock()  # un jeton : il faut l'avoir en main pour appeler JARVIS


def appeler(message):  # le message pour JARVIS : ECOUTE ou MONTRE, de sonnette.py
    """Prévient JARVIS, et l'ouvre d'abord s'il est fermé."""
    with verrou:  # un seul appel à la fois : un double-clic n'ouvre pas deux JARVIS
        if sonnette.sonner(message):  # JARVIS est ouvert : il a entendu...
            return  # ...donc c'est fini
        jarvis = subprocess.Popen([sys.executable, JARVIS])  # l'ouvre, sans attendre sa fermeture
        winsound.Beep(440, 150)  # un bip grave = « compris, j'arrive »
        while not sonnette.sonner(message) and jarvis.poll() is None:  # sonne jusqu'à sa réponse...
            time.sleep(0.2)  # ...cinq fois par seconde ; si JARVIS s'est arrêté, on arrête aussi


def ouvrir():  # lancée par le choix « Ouvrir » de l'icône
    appeler(sonnette.MONTRE)  # JARVIS se montre, sans allumer le micro


def veiller():  # la boucle principale
    """Attend « Hey Jarvis », sans fin."""
    while True:  # recommence toujours
        while not icone.micro.is_set():  # tu as coupé le micro avec l'icône...
            time.sleep(0.2)  # ...donc on n'écoute pas, et on regarde plus tard
        try:  # « essaie » d'écouter
            note = reveil.guetter(icone.micro.is_set)  # attend la phrase, si le micro est allumé
        except (Empty, sd.PortAudioError):  # micro débranché, ou PC qui sort de veille
            print("Le micro ne répond pas. Nouvel essai dans 5 secondes.")  # explique
            time.sleep(5)  # attend un peu
            sd._terminate()  # oublie les micros connus...
            sd._initialize()  # ...et refait la liste, comme au démarrage
            continue  # recommence au début de la boucle
        if note:  # la phrase est entendue (0 = tu viens de couper le micro)
            print(f"Réveillé ! (note {note:.2f})")  # visible seulement dans un terminal
            appeler(sonnette.ECOUTE)  # JARVIS se montre, et écoute ta question


def main():  # tout ce qu'il faut faire au lancement
    place = sonnette.installer(UNIQUE)  # prend le nom, et le garde jusqu'à la fin
    if not place:  # le nom est déjà pris : un veilleur tourne déjà
        print("Le veilleur est déjà lancé : regarde l'icône près de l'horloge.")  # explique
        return  # s'arrête ici : deux veilleurs répondraient tous les deux
    pastille = icone.installer(ouvrir)  # met l'icône près de l'horloge
    print("J'attends « Hey Jarvis ». Pour arrêter : l'icône, ou Ctrl+C.")  # explique quoi faire
    try:  # « essaie » de veiller...
        veiller()  # ...sans fin
    except KeyboardInterrupt:  # ...jusqu'à ce que tu appuies sur Ctrl+C
        print("Le veilleur s'arrête.")  # dit au revoir
    finally:  # « dans tous les cas », même après une erreur
        pastille.stop()  # retire l'icône


if __name__ == "__main__":  # seulement si on lance ce fichier directement
    main()  # démarre le veilleur
