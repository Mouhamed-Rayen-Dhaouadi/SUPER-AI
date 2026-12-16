"""Le veilleur : il attend « Hey Jarvis » toute la journée, puis il réveille JARVIS."""

import subprocess  # fournie avec Python ; sert à lancer un autre programme
import sys  # fournie avec Python ; donne le chemin de Python
import time  # fournie avec Python ; sert à attendre
import winsound  # fournie avec Python sur Windows ; sert à faire un bip
from pathlib import Path  # fournie avec Python ; sert à écrire des chemins de fichiers
from queue import Empty  # l'erreur « boîte vide » : le micro ne donne plus de son

import sounddevice as sd  # accès au micro

import reveil  # notre fichier reveil.py : reconnaît « Hey Jarvis »
import sonnette  # notre fichier sonnette.py : prévient JARVIS

JARVIS = Path(__file__).with_name("app.py")  # le programme à ouvrir, dans le même dossier


def appeler():  # lancée à chaque « Hey Jarvis »
    """Prévient JARVIS, et l'ouvre d'abord s'il est fermé."""
    if sonnette.sonner():  # JARVIS est ouvert : il a entendu...
        return  # ...donc c'est fini
    jarvis = subprocess.Popen([sys.executable, JARVIS])  # ouvre JARVIS, sans attendre sa fermeture
    winsound.Beep(440, 150)  # un bip grave = « je t'ai entendu, j'arrive »
    while not sonnette.sonner() and jarvis.poll() is None:  # sonne jusqu'à ce qu'il réponde...
        time.sleep(0.2)  # ...cinq fois par seconde ; si JARVIS s'est arrêté, on arrête aussi


def veiller():  # la boucle principale
    """Attend « Hey Jarvis », sans fin."""
    while True:  # recommence toujours
        try:  # « essaie » d'écouter
            note = reveil.guetter()  # attend la phrase
        except (Empty, sd.PortAudioError):  # micro débranché, ou PC qui sort de veille
            print("Le micro ne répond pas. Nouvel essai dans 5 secondes.")  # explique
            time.sleep(5)  # attend un peu
            sd._terminate()  # oublie les micros connus...
            sd._initialize()  # ...et refait la liste, comme au démarrage
            continue  # recommence au début de la boucle
        print(f"Réveillé ! (note {note:.2f})")  # visible seulement dans un terminal
        appeler()  # réveille JARVIS


if __name__ == "__main__":  # seulement si on lance ce fichier directement
    print("J'attends « Hey Jarvis ». Pour arrêter : Ctrl+C.")  # explique quoi faire
    try:  # « essaie » de veiller...
        veiller()  # ...sans fin
    except KeyboardInterrupt:  # ...jusqu'à ce que tu appuies sur Ctrl+C
        print("Le veilleur s'arrête.")  # dit au revoir
