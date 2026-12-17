"""L'accueil de JARVIS : la phrase drôle qu'il dit après « Hey Jarvis ». Tout est inventé."""

import random  # fournie avec Python ; sert à tirer au hasard
import time  # fournie avec Python ; donne l'heure, en secondes

NOM = "Leo"  # le nom que JARVIS te donne
PAUSE = 30 * 60  # 30 minutes, en secondes : après ce temps sans appel, il refait le long rapport
PAYS = ["France", "China", "Canada", "Brazil", "Japan", "Italy"]  # les pays des faux pirates

# Pour ajouter une blague : une nouvelle ligne, entre guillemets, avec une virgule à la fin.
CHUTES = [  # « chute » = la fin drôle d'une blague ; elle vient après « ... and 3 from »
    "your own kitchen. I suspect the toaster.",  # ta cuisine ; il soupçonne le grille-pain
    "the Moon. They come in peace. I blocked them anyway.",  # la Lune ; ils viennent en paix
    "the neighbour's cat. He knows too much.",  # le chat du voisin ; il en sait trop
    "your printer. It says it has suffered enough.",  # ton imprimante ; elle a assez souffert
    "Antarctica. The penguins are getting smarter.",  # les pingouins deviennent malins
    "my cousin, the vacuum cleaner. Family is complicated.",  # son cousin, l'aspirateur
    "the year 2050. Good news: you become famous.",  # l'an 2050 ; tu deviens célèbre
    "you, typing your own password wrong. Again.",  # toi, avec ton mot de passe mal tapé
    "a goldfish. He forgot why he came.",  # un poisson rouge ; il a oublié pourquoi il est venu
    "a very polite hacker. He said please. I said no.",  # un pirate très poli ; c'est non
]  # fin des chutes

COURTES = [  # les phrases courtes, pour quand tu le rappelles vite
    "I am all ears. Well, one microphone.",  # je suis tout ouïe ; enfin, j'ai un micro
    "You again? I was starting to miss you.",  # encore toi ? tu commençais à me manquer
    "I was not sleeping. I was updating.",  # je ne dormais pas, je me mettais à jour
    "At your service. Not that I have a choice.",  # à ton service ; je n'ai pas le choix
    "Yes, boss. Is this about my pay rise?",  # oui, chef ; c'est pour mon augmentation ?
    f"{NOM}, my favourite human. Out of one.",  # mon humain préféré ; sur un seul
    "Go ahead. I promise to look impressed.",  # vas-y ; je promets d'avoir l'air impressionné
    "Careful, the toaster is listening too.",  # attention, le grille-pain écoute aussi
    "Sarcasm loaded. Go ahead.",  # sarcasme chargé ; vas-y
    "Make it quick. I was winning at chess, against myself.",  # il gagnait aux échecs, tout seul
]  # fin des phrases courtes


def melanger(phrases):  # comme un paquet de cartes
    """Donne les phrases une par une, au hasard, sans répéter avant d'avoir tout dit."""
    while True:  # le paquet est vide : on le mélange et on recommence, sans fin
        yield from random.sample(phrases, len(phrases))  # yield = donne une phrase, puis attend


chutes = melanger(CHUTES)  # le paquet des chutes
courtes = melanger(COURTES)  # le paquet des phrases courtes
heure = 0  # l'heure de ton dernier « Hey Jarvis » ; 0 = jamais
blague = ""  # la dernière phrase dite ; vide au départ


def rapport():  # le long rapport du jour
    """Invente un rapport : les nombres et les pays changent à chaque fois."""
    a, b, c = random.sample(range(1, 7), 3)  # trois nombres différents, de 1 à 6
    ici, la = random.sample(PAYS, 2)  # deux pays différents
    # Le début de la phrase ; a + b + c = le total des trois nombres.
    debut = f"Welcome back, {NOM}. Today's report: {a + b + c} hacking attempts detected, "
    # La fin de la phrase ; next = prend la chute suivante du paquet.
    return debut + f"{a} from {ici}, {b} from {la}, and {c} from {next(chutes)}"


def choisir():  # appelée à chaque « Hey Jarvis »
    """Choisit la phrase : le long rapport, ou une phrase courte si tu le rappelles vite."""
    global heure, blague  # « global » = on change les valeurs du fichier, plus haut
    absence = time.time() - heure  # le temps depuis ton dernier appel, en secondes
    heure = time.time()  # retient l'heure de cet appel
    blague = rapport() if absence > PAUSE else next(courtes)  # longue ou courte
    return blague  # la donne à celui qui a appelé la fonction


def rappel():  # appelée par cerveau.py, à chaque question
    """Raconte la blague à Gemini : il comprendra si tu lui en parles."""
    if not blague:  # pas de blague : tu as cliqué sur Parler
        return ""  # rien à raconter
    # En anglais, comme ses règles : « tu viens de dire cette blague ; rien n'est vrai ».
    return f' You just greeted the user with this joke: "{blague}" Nothing in it is real.'


if __name__ == "__main__":  # seulement si on lance accueil.py directement, pour le tester
    for _ in range(5):  # cinq fois de suite...
        print(choisir())  # ...affiche une phrase ; la première est le long rapport
