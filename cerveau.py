"""Le cerveau de JARVIS : envoie ta phrase à Gemini et renvoie sa réponse."""

import json  # traduit nos données en JSON, le format de texte que Google comprend
import urllib.request  # envoie des demandes sur Internet
from collections import deque  # une liste qui oublie ses plus anciens éléments
from datetime import datetime  # donne la date et l'heure
from urllib.error import HTTPError  # l'erreur qui arrive quand un site répond « non »

import cle  # notre fichier cle.py : garde la clé Gemini

ADRESSE = "https://generativelanguage.googleapis.com/v1beta/interactions"  # où écrire à Gemini
MODELE = "gemini-3.5-flash-lite"  # le modèle : rapide, et gratuit pour tester

CONSIGNES = (  # les règles de JARVIS ; tu peux les changer (en anglais, car il parle anglais)
    "You are JARVIS, a friendly personal voice assistant. "  # qui il est
    "The user speaks French or English, but you always answer in English. "  # sa langue
    "Your answer is read aloud: one to three short sentences, no lists, no symbols. "  # son style
    "The question comes from speech recognition: if a word looks wrong, guess it. "  # les fautes
    "You cannot open apps, read files or check news and weather yet: say so if asked. "  # limites
)  # fin des règles

ERREURS = {  # le numéro d'erreur de Google : le message à afficher sous le cercle
    403: "accès refusé. Vérifie ton projet sur aistudio.google.com/projects.",  # interdit
    429: "limite gratuite atteinte. Attends une minute, ou reviens demain.",  # trop de demandes
    503: "Gemini est surchargé. Réessaie dans un instant.",  # trop de monde en même temps
}  # fin des messages

memoire = deque(maxlen=10)  # les 10 derniers échanges ; un échange = ta phrase + la réponse


def repondre(texte):  # texte = ta phrase, déjà transformée en texte par Whisper
    """Envoie la phrase à Gemini et renvoie sa réponse."""
    secret = cle.lire()  # prend la clé dans le coffre de Windows
    if not secret:  # si le coffre est vide...
        # ...on arrête ici (raise = signaler un problème) ; la page affichera ce message.
        raise RuntimeError("il manque la clé Gemini. Ferme et rouvre JARVIS pour la coller.")

    question = {"type": "user_input", "content": texte}  # ta phrase, au format de Google
    heure = datetime.now().strftime("%A %d %B %Y, %H:%M")  # ex. : Tuesday 15 December 2026, 14:30
    demande = {  # tout ce qu'on envoie à Gemini
        "model": MODELE,  # le modèle choisi plus haut
        "system_instruction": CONSIGNES + f"It is now {heure}.",  # les règles, puis l'heure
        "input": sum(memoire, []) + [question],  # les anciens échanges bout à bout, puis ta phrase
        "store": False,  # demande à Google de ne pas garder la conversation : JARVIS s'en charge
    }  # fin de la demande
    enveloppe = urllib.request.Request(  # prépare l'envoi, comme une lettre
        ADRESSE,  # l'adresse sur l'enveloppe
        data=json.dumps(demande).encode(),  # la lettre : la demande en JSON, puis en octets
        headers={  # les informations écrites sur l'enveloppe
            "Content-Type": "application/json",  # « la lettre est en JSON »
            "Api-Revision": "2026-05-20",  # la version des règles de Google qu'on utilise
            "x-goog-api-key": secret,  # la clé : elle prouve que la demande vient de toi
        },  # fin des informations
    )  # fin de l'enveloppe

    try:  # « essaie » d'envoyer
        with urllib.request.urlopen(enveloppe, timeout=20) as reponse:  # attend 20 s maximum
            etapes = json.load(reponse).get("steps", [])  # lit la réponse : une liste d'étapes
    except HTTPError as erreur:  # Google a répondu, mais par une erreur
        if b"API_KEY_INVALID" in erreur.read():  # la clé est fausse ou n'existe plus
            cle.oublier()  # on l'efface, pour que JARVIS la redemande à l'ouverture
            # ...et on prévient : la page affichera ce message.
            raise RuntimeError("clé Gemini refusée. Ferme et rouvre JARVIS pour la recoller.")
        # Autre erreur : on cherche son message, sinon on affiche juste son numéro.
        raise RuntimeError(ERREURS.get(erreur.code, f"Google répond par l'erreur {erreur.code}."))
    except OSError:  # aucune réponse du tout
        raise RuntimeError("Gemini ne répond pas. Vérifie ta connexion Internet.")  # prévient

    phrase = ""  # la réponse de JARVIS, vide au départ
    for etape in etapes:  # une étape peut être une réflexion ou une réponse
        if etape["type"] == "model_output":  # on garde seulement la réponse
            for morceau in etape.get("content", []):  # elle peut arriver en plusieurs morceaux
                phrase += morceau.get("text", "")  # ajoute le texte de ce morceau
    if not phrase:  # Gemini n'a rien dit
        return "Sorry, I have no answer."  # on s'excuse, et on ne retient pas cet échange
    memoire.append([question, *etapes])  # retient l'échange pour les prochaines questions
    return phrase.replace("*", "").strip()  # enlève les étoiles, que la voix lirait, puis renvoie


if __name__ == "__main__":  # seulement si on lance cerveau.py directement, pour le tester
    print("JARVIS :", repondre("Hello, who are you?"))  # pose une question et affiche la réponse
