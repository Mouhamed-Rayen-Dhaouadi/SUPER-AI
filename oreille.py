"""Les oreilles de JARVIS : écoute le micro et transforme la voix en texte."""

import numpy as np  # calculs sur de longues listes de nombres (un son en est une)
import sounddevice as sd  # accès au micro ; « as sd » lui donne un surnom plus court
from faster_whisper import WhisperModel  # Whisper : transforme la voix en texte
from faster_whisper.vad import VadOptions, get_speech_timestamps  # détecteur de voix

import mains  # notre fichier mains.py : contient la liste des apps et des sites

FREQUENCE = 16000  # nombre de mesures du son par seconde, imposé par Whisper
LANGUE = None  # None = Whisper devine la langue ; sinon "fr" ou "en", plus rapide
ATTENTE = 5  # secondes maximum pour commencer à parler
DUREE_MAX = 15  # secondes maximum pour une phrase
SILENCE = 1.2  # secondes de silence qui veulent dire « j'ai fini de parler »

# Des exemples d'ordres pour Whisper : « Ouvre Word, Ouvre WhatsApp... », tirés de ta liste.
# Sans eux, il comprenait « Ouvre l'ordre » à la place de « Ouvre Word ».
INDICES = ", ".join(f"Ouvre {nom}" for nom in mains.LISTE)  # join = colle tout avec des virgules
INDICES += ", Lis mon cours, Résume mon rapport"  # += ajoute à la fin : pour les documents

modele = WhisperModel(  # charge Whisper une seule fois, au démarrage
    "base",  # la taille du modèle : assez petit pour ton PC
    device="cpu",  # calcule sur le processeur
    compute_type="int8",  # nombres simplifiés : plus rapide et moins de mémoire
    cpu_threads=8,  # utilise les 8 fils de calcul de ton processeur
)  # fin des réglages de Whisper

reglages_voix = VadOptions(  # les réglages du détecteur de voix
    min_speech_duration_ms=150,  # ignore les bruits très courts (millisecondes)
    min_silence_duration_ms=int(SILENCE * 1000),  # le silence qui termine une phrase
)  # fin des réglages du détecteur


def ecouter():  # appelée quand tu cliques sur Parler
    """Enregistre le micro et s'arrête tout seul quand tu te tais."""
    son = np.zeros(0, dtype="float32")  # le son enregistré, vide au départ
    # Allume le micro (channels=1 : un seul canal). « with » l'éteint toujours à la fin.
    with sd.InputStream(samplerate=FREQUENCE, channels=1, dtype="float32") as micro:
        while len(son) < DUREE_MAX * FREQUENCE:  # tant que ce n'est pas trop long...
            morceau, _ = micro.read(FREQUENCE // 4)  # ...lit un quart de seconde de son
            son = np.concatenate([son, morceau[:, 0]])  # ...et l'ajoute à la suite
            voix = get_speech_timestamps(son, reglages_voix)  # cherche les moments parlés
            if voix and voix[-1]["end"] < len(son):  # tu as parlé, puis tu t'es tu
                break  # la phrase est finie : on sort de la boucle
            if not voix and len(son) > ATTENTE * FREQUENCE:  # personne n'a parlé
                break  # on arrête d'attendre
    return son  # donne le son à celui qui a appelé la fonction


def transcrire(son):  # reçoit le son enregistré par ecouter()
    """Transforme un son en texte."""
    # Whisper renvoie les morceaux de phrase et des infos (langue, durée...).
    # vad_filter=True ignore les silences : sans voix, Whisper peut inventer des mots.
    # hotwords = les mots à guetter, préparés plus haut.
    morceaux, infos = modele.transcribe(son, language=LANGUE, vad_filter=True, hotwords=INDICES)
    texte = ""  # un texte vide au départ
    for morceau in morceaux:  # pour chaque morceau de phrase...
        texte += morceau.text  # ...on l'ajoute à la fin du texte
    return texte.strip()  # enlève les espaces au début et à la fin, puis renvoie


if __name__ == "__main__":  # seulement si on lance oreille.py directement, pour le tester
    print("Parle maintenant...")  # affiche un message dans le terminal
    son = ecouter()  # enregistre ta voix
    print("Je réfléchis...")  # prévient que Whisper travaille
    texte = transcrire(son)  # transforme le son en texte
    print("Tu as dit :", texte or "(rien entendu)")  # « or » = « ou sinon », si c'est vide
