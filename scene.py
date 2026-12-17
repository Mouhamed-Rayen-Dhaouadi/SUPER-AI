"""La scène de la vidéo : « Can you do something artistic for me? » ouvre VS Code."""

import re  # fournie avec Python ; cherche un motif dans un texte
import subprocess  # fournie avec Python ; sert à lancer un autre programme
import sys  # fournie avec Python ; donne le chemin de Python
from pathlib import Path  # fournie avec Python ; sert à écrire des chemins

LANCEUR = Path("C:/Dev/bankai/scene/lancer.py")  # le programme qui ouvre VS Code et écrit le code
REPONSE = "With pleasure, Leo. Watch this."  # ce que JARVIS dit ; change-le si tu veux

# Les phrases qui lancent la scène : « artistic », ou « something », puis « art » peu après.
# \w*istic accepte aussi un mot mal entendu. \b = le bord d'un mot : « start » ne compte pas.
MOTIF = re.compile(r"\bartistic\b|\bsomething\b.{0,20}\b(art|\w*istic)\b")


def demandee(texte):  # texte = ta phrase, transformée en texte par Whisper
    """Dit si ta phrase demande la scène (et si la scène existe sur ce PC)."""
    return bool(MOTIF.search(texte.lower())) and LANCEUR.exists()  # vrai ou faux


def lancer():  # appelée par app.py
    """Ouvre la scène à côté, et donne tout de suite la phrase à dire."""
    subprocess.Popen([sys.executable, LANCEUR])  # sans attendre : VS Code s'ouvre pendant la voix
    return REPONSE  # la page la dira à voix haute


if __name__ == "__main__":  # seulement si on lance scene.py directement, pour le tester
    print(demandee("Can you do something artistic for me?"))  # doit afficher True
    print(demandee("When does the meeting start?"))  # doit afficher False
