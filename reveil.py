"""Le réveil de JARVIS : il guette « Hey Jarvis » dans le micro, sur ton PC et sans Internet."""

import os  # fournie avec Python ; sert ici à régler une option de numpy
from collections import deque  # une liste qui oublie toute seule ses plus vieux éléments
from pathlib import Path  # fournie avec Python ; sert à écrire des chemins de fichiers
from queue import Queue  # une boîte : on y dépose des choses d'un côté, on les prend de l'autre

os.environ["OPENBLAS_NUM_THREADS"] = "1"  # à écrire avant numpy : il prend bien moins de mémoire

import numpy as np  # calculs sur de longues listes de nombres (un son en est une)
import onnxruntime  # fait tourner de petits modèles d'IA déjà entraînés
import sounddevice as sd  # accès au micro

SEUIL = 0.1  # la note demandée, de 0 à 1 : plus grand = plus strict, plus petit = plus facile
CALME = 0.0001  # volume du silence complet : en dessous, on ne calcule rien
FREQUENCE = 16000  # nombre de mesures du son par seconde
PAS = 1280  # on avance de 1280 mesures à chaque fois, soit 0,08 seconde
FENETRE = 12512  # une empreinte regarde les dernières 0,78 seconde de son
MODELES = Path(__file__).parent / "modeles"  # le dossier des trois petits modèles


def charger(nom):  # reçoit le nom d'un fichier du dossier « modeles »
    """Prépare un petit modèle d'IA."""
    options = onnxruntime.SessionOptions()  # les réglages du moteur
    options.intra_op_num_threads = 1  # un seul fil de calcul : léger pour ton PC
    options.enable_cpu_mem_arena = False  # ne garde pas de mémoire en réserve
    return onnxruntime.InferenceSession(MODELES / nom, options)  # charge le fichier


# Trois modèles qui travaillent à la suite. Ils viennent du projet openWakeWord (GitHub).
IMAGE = charger("melspectrogram.onnx")  # 1) dessine le son : le temps, et grave ou aigu
RESUME = charger("embedding_model.onnx")  # 2) modèle de Google : résume le dessin en 96 nombres
PHRASE = charger("hey_jarvis_v0.1.onnx")  # 3) dit si ces nombres ressemblent à « Hey Jarvis »


def empreinte(son):  # reçoit les dernières 0,78 seconde de son
    """Résume un petit morceau de son en 96 nombres : son empreinte."""
    image = IMAGE.run(None, {"input": (son * 32767)[None]})[0]  # dessine le son
    image = image.reshape(1, 76, 32, 1) / 10 + 2  # met le dessin au format attendu par Google
    return RESUME.run(None, {"input_1": image})[0].ravel()  # le résume en 96 nombres


def noter(suite):  # reçoit les 16 dernières empreintes, soit environ 2 secondes
    """Donne une note de 0 à 1 : 1 = c'est sûrement « Hey Jarvis »."""
    return PHRASE.run(None, {"x.1": np.array(suite)[None]})[0].item()  # item = un simple nombre


SILENCE = empreinte(np.zeros(FENETRE, "float32"))  # l'empreinte du silence, calculée une seule fois


def guetter(continuer=lambda: True):  # une fonction qui répond True tant qu'il faut écouter
    """Écoute jusqu'à « Hey Jarvis » et renvoie sa note. Renvoie 0 si on l'arrête avant."""
    son = np.zeros(FENETRE, "float32")  # les dernières 0,78 seconde de son
    suite = deque([SILENCE] * 16, maxlen=16)  # les 16 dernières empreintes ; du silence au départ
    boite = Queue()  # le micro y dépose le son, la boucle plus bas le prend
    micro = sd.InputStream(  # prépare le micro
        samplerate=FREQUENCE,  # 16000 mesures par seconde
        channels=1,  # un seul canal
        dtype="float32",  # des nombres à virgule
        blocksize=PAS,  # un morceau dure 0,08 seconde
        callback=lambda morceau, *_: boite.put(morceau[:, 0].copy()),  # dépose chaque morceau
    )  # fin des réglages du micro
    with micro:  # allume le micro, et l'éteint toujours à la fin
        while continuer():  # la question est reposée 12 fois par seconde
            morceau = boite.get(timeout=5)  # prend un morceau ; erreur si rien ne vient en 5 s
            son = np.concatenate([son[PAS:], morceau])  # oublie le plus vieux, ajoute le neuf
            if np.abs(son).max() < CALME:  # c'est le silence
                suite.append(SILENCE)  # son empreinte est déjà connue...
                continue  # ...donc rien à calculer : le PC se repose
            suite.append(empreinte(son))  # ajoute l'empreinte de maintenant
            note = noter(suite)  # est-ce que ça ressemble à « Hey Jarvis » ?
            if note >= SEUIL:  # oui, assez
                return note  # donne la note ; le micro s'éteint ici
    return 0  # « continuer » a répondu non ; le micro est déjà éteint


if __name__ == "__main__":  # seulement si on lance reveil.py directement, pour le tester
    print("Dis « Hey Jarvis » quand tu veux. Pour arrêter : Ctrl+C.")  # explique quoi faire
    while True:  # recommence sans fin
        print(f"Réveillé ! (note {guetter():.2f})")  # attend la phrase, puis affiche la note
        sd.sleep(1000)  # attend une seconde (1000 millisecondes) avant de guetter à nouveau
