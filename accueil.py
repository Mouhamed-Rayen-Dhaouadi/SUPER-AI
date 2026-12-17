"""L'accueil de JARVIS : la phrase classe qu'il dit après « Hey Jarvis »."""

import ctypes  # fournie avec Python ; permet de poser une question à Windows
import random  # fournie avec Python ; sert à tirer au hasard
import time  # fournie avec Python ; donne l'heure, en secondes
from datetime import datetime  # fournie avec Python ; donne l'heure, comme sur une horloge

NOM = "Leo"  # le nom que JARVIS te donne
PAUSE = 30 * 60  # 30 minutes, en secondes : après ce temps sans appel, il refait le long accueil

# Pour ajouter une phrase : une nouvelle ligne, entre guillemets, avec une virgule à la fin.
# N'écris pas « Jarvis » dedans : sa propre voix pourrait le réveiller.
FINALES = [  # la fin du long accueil, après l'heure et la batterie
    "All systems online. What are we building?",  # tout est allumé ; on construit quoi ?
    "Everything is in place. Your move.",  # tout est en place ; à toi de jouer
    "The world is quiet. Let us change that.",  # le monde est calme ; changeons ça
    "Every circuit is awake. Where do we begin?",  # chaque circuit est réveillé ; on commence où ?
    "I kept the lights on. The stage is yours.",  # j'ai gardé la lumière ; la scène est à toi
    "The board is set. Make the first move.",  # l'échiquier est prêt ; joue le premier coup
    "I am at full focus. Give me something difficult.",  # concentré ; donne-moi du difficile
    "The future is waiting. Shall we?",  # le futur attend ; on y va ?
]  # fin des finales

COURTES = [  # les phrases courtes, pour quand tu le rappelles vite
    "Online, and listening.",  # en ligne, et à l'écoute
    f"At your command, {NOM}.",  # à tes ordres
    "Ready when you are.",  # prêt quand tu veux
    "Standing by.",  # en attente de tes ordres
    "I am here. Go ahead.",  # je suis là ; vas-y
    "Say the word.",  # tu n'as qu'un mot à dire
    "Back in position.",  # de retour à mon poste
    f"I never left, {NOM}.",  # je ne suis jamais parti
    "Connected. What is next?",  # connecté ; et maintenant ?
    "You have my full attention.",  # tu as toute mon attention
]  # fin des phrases courtes


def melanger(phrases):  # comme un paquet de cartes
    """Donne les phrases une par une, au hasard, sans répéter avant d'avoir tout dit."""
    while True:  # le paquet est vide : on le mélange et on recommence, sans fin
        yield from random.sample(phrases, len(phrases))  # yield = donne une phrase, puis attend


finales = melanger(FINALES)  # le paquet des finales
courtes = melanger(COURTES)  # le paquet des phrases courtes
heure = 0  # l'heure de ton dernier « Hey Jarvis » ; 0 = jamais
phrase = ""  # la dernière phrase dite ; vide au départ


def salut(h):  # h = l'heure, de 0 à 23
    """Choisit le bonjour selon le moment de la journée."""
    if 5 <= h < 12:  # de 5 h à midi
        return "Good morning"  # bonjour (le matin)
    if 12 <= h < 18:  # de midi à 18 h
        return "Good afternoon"  # bonjour (l'après-midi)
    return "Good evening"  # bonsoir ; le soir et la nuit


def batterie():  # la vraie batterie du PC
    """Demande à Windows le niveau de la batterie, et en fait une phrase."""
    boite = ctypes.create_string_buffer(12)  # une boîte vide de 12 cases, que Windows remplit
    # Windows répond 0 si la question a échoué (kernel32 = le cœur de Windows).
    if not ctypes.windll.kernel32.GetSystemPowerStatus(boite):
        return ""  # pas de réponse : JARVIS n'en parle pas
    secteur = boite.raw[0] == 1  # case 0 : vaut 1 si le chargeur est branché
    niveau = boite.raw[2]  # case 2 : le niveau, de 0 à 100
    if niveau > 100:  # 255 = « inconnu », par exemple sur un PC sans batterie
        return ""  # rien à dire
    if niveau <= 20 and not secteur:  # presque vide, et pas branché
        return f"Power is down to {niveau} percent. Plug me in. "  # « branche-moi »
    return f"Power at {niveau} percent. "  # « batterie à ... pour cent »


def accueil_long():  # le grand accueil
    """Fabrique le long accueil : le bonjour, l'heure, la batterie, puis une finale."""
    maintenant = datetime.now()  # la date et l'heure de ton PC
    horloge = maintenant.strftime("%I:%M %p").lstrip("0")  # ex. : 9:42 PM (sans le 0 du début)
    debut = f"{salut(maintenant.hour)}, {NOM}. It is {horloge}. "  # ex. : Good evening, Leo...
    return debut + batterie() + next(finales)  # next = prend la finale suivante du paquet


def choisir():  # appelée à chaque « Hey Jarvis »
    """Choisit la phrase : le long accueil, ou une phrase courte si tu le rappelles vite."""
    global heure, phrase  # « global » = on change les valeurs du fichier, plus haut
    absence = time.time() - heure  # le temps depuis ton dernier appel, en secondes
    heure = time.time()  # retient l'heure de cet appel
    phrase = accueil_long() if absence > PAUSE else next(courtes)  # longue ou courte
    return phrase  # la donne à celui qui a appelé la fonction


def rappel():  # appelée par cerveau.py, à chaque question
    """Répète l'accueil à Gemini : il comprendra si tu lui en parles."""
    if not phrase:  # pas d'accueil : tu as cliqué sur Parler
        return ""  # rien à répéter
    # En anglais, comme ses règles : « tu viens d'accueillir l'utilisateur avec cette phrase ».
    return f' You just greeted the user with: "{phrase}"'


if __name__ == "__main__":  # seulement si on lance accueil.py directement, pour le tester
    for _ in range(5):  # cinq fois de suite...
        print(choisir())  # ...affiche une phrase ; la première est le long accueil
