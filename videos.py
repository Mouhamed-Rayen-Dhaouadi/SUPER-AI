"""Les vidéos de JARVIS : chercher sur YouTube, lancer une vidéo, stop, suivante, volume."""

import ctypes  # fournie avec Python ; sert ici à appuyer sur une touche du clavier
import html  # fournie avec Python ; remet les titres au propre (« &amp; » devient « & »)
import json  # fournie avec Python ; lit la réponse de YouTube
import os  # fournie avec Python ; donne le dossier des réglages de Windows
import subprocess  # fournie avec Python ; sert à lancer un autre programme
import sys  # fournie avec Python ; donne le chemin de Python
import time  # fournie avec Python ; sert à attendre
import urllib.request  # envoie des demandes sur Internet
from pathlib import Path  # fournie avec Python ; sert à écrire des chemins
from urllib.error import HTTPError  # l'erreur qui arrive quand un site répond « non »
from urllib.parse import urlencode  # écrit une recherche dans une adresse (espaces, accents...)

import cle  # notre fichier cle.py : garde la clé YouTube
import fenetres  # notre fichier fenetres.py : ouvre et ferme les fenêtres
import volume  # notre fichier volume.py : règle le volume du PC

RECHERCHE = "https://www.googleapis.com/youtube/v3/search?"  # le service officiel de YouTube
SITE = "https://www.youtube.com/"  # le début de toutes les pages de YouTube

# Le profil Edge réservé à JARVIS : un Edge séparé, qui ne touche jamais à tes onglets.
# Garde un nom de dossier en lettres simples : Edge enlève les tirets quand il nomme ses fenêtres.
PROFIL = Path(os.environ["LOCALAPPDATA"], "JARVIS", "VideosJarvis")  # son dossier sur ton PC
SIGNE = f".{PROFIL.name}.default|"  # le signe de ses fenêtres, pour les reconnaître
OPTIONS = (  # les réglages de cet Edge
    f"--user-data-dir={PROFIL}",  # range tout dans ce dossier
    "--autoplay-policy=no-user-gesture-required",  # la vidéo démarre sans attendre un clic
    "--no-first-run",  # pas de page de bienvenue
    "--no-default-browser-check",  # pas de question sur le navigateur par défaut
    "--disable-sync",  # pas de question sur la synchronisation, qui bloquerait la fenêtre
    "--disable-features=msImplicitSignin",  # ne relie pas ton compte Microsoft tout seul
)  # fin des réglages

TOUCHES = {  # l'ordre que Gemini connaît : la touche du clavier
    "stop": 0xB3,  # la touche lecture/pause : la vidéo s'arrête, mais reste ouverte
    "continue": 0xB3,  # la même touche : la vidéo repart
    "mute_or_unmute": 0xAD,  # coupe le son, ou le remet
}  # fin des touches
VOLUMES = {"volume_up": 10, "volume_down": -10}  # l'ordre : de combien bouger le volume

suite = []  # les vidéos trouvées mais pas encore lancées, pour « next video »


def fiche(nom, description, precision):  # trois choses changent d'une action à l'autre
    """Fabrique la fiche d'une action, à envoyer à Gemini."""
    parametre, detail = precision  # le nom de l'information demandée, et sa description
    return {  # la même forme que la fiche de mains.py
        "type": "function",  # c'est une fonction que Gemini peut demander de lancer
        "name": nom,  # le nom de l'action
        "description": description,  # quand l'utiliser
        "parameters": {  # ce que Gemini doit préciser
            "type": "object",  # un groupe d'informations...
            "properties": {parametre: detail},  # ...qui en contient une seule
            "required": [parametre],  # elle est obligatoire
        },  # fin des précisions
    }  # fin de la fiche


MOTS = ("query", {"type": "string", "description": "What to look for on YouTube"})  # la recherche
NIVEAU = ("percent", {"type": "integer", "description": "From 0 to 100"})  # un volume précis
ORDRES = ["next_video", *TOUCHES, *VOLUMES]  # tous les ordres que Gemini peut donner
OUTILS = [  # les quatre fiches de ce fichier
    fiche("play_video", "Find a video or a song on YouTube and play it.", MOTS),  # lancer
    fiche("search_youtube", "Show YouTube results, so the user can choose.", MOTS),  # chercher
    fiche(  # commander
        "control_playback",  # le nom de l'action
        "Control what is playing. 'stop' pauses the video and keeps its window open. "  # quand
        "'continue' plays it again after a stop. "  # relancer
        "Use volume_up or volume_down only when the user gives no number.",  # sans nombre
        ("action", {"type": "string", "enum": ORDRES}),  # un ordre de la liste
    ),  # fin de cette fiche
    fiche(  # régler le volume sur un nombre
        "set_volume",  # le nom de l'action
        "Set the PC volume to an exact number, as in 'volume down to 15'.",  # quand l'utiliser
        NIVEAU,  # le nombre demandé
    ),  # fin de cette fiche
]  # fin des fiches


def montrer(page):  # page = la fin de l'adresse, ex. : watch?v=...
    """Ouvre une page de YouTube, puis ferme l'ancienne, pour ne pas entendre deux vidéos."""
    anciennes = fenetres.trouver(SIGNE)  # les fenêtres vidéo déjà ouvertes
    fenetres.ouvrir_edge(SITE + page, *OPTIONS)  # ouvre la nouvelle
    if not anciennes:  # il n'y en avait pas : c'est fini
        return  # on sort de la fonction
    fin = time.monotonic() + 5  # attend la nouvelle fenêtre 5 secondes au maximum
    while time.monotonic() < fin:  # tant qu'on a le temps
        if set(fenetres.trouver(SIGNE)) - set(anciennes):  # une nouvelle est arrivée
            fenetres.demander_fermeture(anciennes)  # on ferme les anciennes
            return  # c'est fini
        time.sleep(0.2)  # attend un peu avant de regarder encore


def trouver_videos(recherche, secret):  # secret = la clé YouTube
    """Demande des vidéos à YouTube ; renvoie une liste de (code, titre), parfois vide."""
    question = urlencode({  # la recherche, écrite comme YouTube le demande
        "part": "snippet",  # on veut le titre
        "type": "video",  # seulement des vidéos, pas des chaînes
        "maxResults": 10,  # dix : la première, puis les suivantes
        "q": recherche,  # les mots à chercher
    })  # fin de la question
    # La clé voyage dans l'en-tête, pas dans l'adresse : une adresse peut être notée quelque part.
    lettre = urllib.request.Request(RECHERCHE + question, headers={"x-goog-api-key": secret})
    with urllib.request.urlopen(lettre, timeout=10) as reponse:  # attend 10 s au maximum
        trouvees = json.load(reponse).get("items", [])  # la liste des vidéos
    return [  # pour chaque vidéo : son code, et son titre remis au propre
        (video["id"]["videoId"], html.unescape(video["snippet"]["title"])) for video in trouvees
    ]  # fin de la liste


def demander_cle():  # appelée quand il n'y a pas de clé YouTube dans le coffre
    """Ouvre la petite fenêtre pour coller la clé YouTube, sans l'attendre."""
    subprocess.Popen([sys.executable, cle.__file__, "youtube"])  # lance cle.py à part


def chercher(recherche):  # recherche = les mots choisis par Gemini
    """Montre les résultats de YouTube : c'est toi qui choisis. Aucune clé n'est nécessaire."""
    suite.clear()  # oublie les vidéos de la recherche d'avant
    montrer("results?" + urlencode({"search_query": recherche}))  # la page des résultats
    return f"The YouTube results for {recherche} are on the screen."  # raconte à Gemini


def suivante():  # appelée par jouer() et par commander()
    """Lance la prochaine vidéo de la liste « suite »."""
    if not suite:  # la liste est vide
        return "There is no next video. Ask the user what to play."  # on le signale
    code, titre = suite.pop(0)  # prend la première, et l'enlève de la liste
    montrer("watch?" + urlencode({"v": code}))  # ouvre la vidéo : elle démarre toute seule
    return f"Now playing: {titre}"  # raconte à Gemini


def jouer(recherche):  # recherche = les mots choisis par Gemini
    """Lance la première vidéo trouvée. En cas de problème, montre les résultats."""
    secret = cle.lire("youtube")  # prend la clé dans le coffre de Windows
    if not secret:  # il n'y en a pas
        demander_cle()  # on la demande
        return "Nothing is playing. The YouTube key is missing: paste it in the small window."
    try:  # « essaie » de chercher
        videos = trouver_videos(recherche, secret)  # dix vidéos au maximum
    except HTTPError as erreur:  # YouTube a répondu, mais par une erreur
        message = erreur.read()  # lit les détails
        if b"API_KEY_INVALID" in message:  # la clé est fausse ou n'existe plus
            cle.oublier("youtube")  # on l'efface, pour la redemander la prochaine fois
            return "Nothing is playing. YouTube refused the key. Ask again to paste a new one."
        raison = "YouTube refused the search"  # la raison la plus générale
        if b"quotaExceeded" in message:  # trop de recherches aujourd'hui
            raison = "The free searches of today are finished"  # plus précis
        elif b"SERVICE_DISABLED" in message:  # le service n'est pas activé dans le projet Google
            raison = "The YouTube Data API is not enabled in the Google project"  # plus précis
        return f"{raison}, so nothing is playing. {chercher(recherche)}"  # montre les résultats
    except OSError:  # aucune réponse du tout
        return "YouTube did not answer. Check the Internet connection."  # on le signale
    if not videos:  # la recherche n'a rien donné
        return f"No video was found for {recherche}."  # on le signale
    suite[:] = videos  # remplace l'ancienne liste par la nouvelle
    return suivante()  # lance la première


def commander(ordre):  # ordre = un mot de la liste ORDRES
    """Passe à la vidéo suivante, bouge le volume, ou appuie sur une touche : stop, muet..."""
    if ordre == "next_video":  # ce n'est pas une touche
        return suivante()  # on lance la prochaine vidéo de la liste
    if ordre in VOLUMES:  # monter ou baisser un peu
        return volume.bouger(VOLUMES[ordre])  # +10 ou -10
    if ordre not in TOUCHES:  # la sécurité : seulement les touches de la liste
        return f"{ordre} is not possible."  # on n'appuie sur rien
    ctypes.windll.user32.keybd_event(TOUCHES[ordre], 0, 0, 0)  # appuie sur la touche...
    ctypes.windll.user32.keybd_event(TOUCHES[ordre], 0, 2, 0)  # ...et la relâche (2 = relâcher)
    return f"Done: {ordre}."  # la touche a été envoyée


if __name__ == "__main__":  # seulement si on lance videos.py directement, pour le tester
    print(chercher("lofi music"))  # montre des résultats, sans utiliser la clé
