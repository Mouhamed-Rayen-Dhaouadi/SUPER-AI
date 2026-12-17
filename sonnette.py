"""La sonnette de JARVIS : le veilleur sonne, et JARVIS l'entend s'il est ouvert."""

# Fournis avec Python pour relier deux programmes : Listener attend un appel, Client appelle.
from multiprocessing.connection import Client, Listener

ADRESSE = r"\\.\pipe\jarvis"  # le nom de la sonnette ; tout reste dans Windows, sans Internet
# Les deux messages possibles. Le b devant = en octets, la forme qui voyage entre programmes.
ECOUTE = b"ecoute"  # « montre-toi, et écoute ma question »
MONTRE = b"montre"  # « montre-toi », c'est tout : le micro reste éteint


def installer(adresse=ADRESSE):  # appelée à l'ouverture de JARVIS, et à celle du veilleur
    """Installe une sonnette. Renvoie None si ce nom est déjà pris : le programme tourne déjà."""
    try:  # « essaie » de l'installer
        return Listener(adresse)  # Windows n'accepte qu'une seule sonnette de ce nom
    except PermissionError:  # le nom est déjà pris
        return None  # pas de deuxième sonnette


def sonner(message):  # ECOUTE ou MONTRE
    """Sonne chez JARVIS et laisse un message. Renvoie False si JARVIS est fermé."""
    try:  # « essaie » de sonner
        with Client(ADRESSE) as appel:  # sonne, et raccroche tout seul à la fin
            appel.send_bytes(message)  # laisse le message
    except FileNotFoundError:  # pas de sonnette
        return False  # JARVIS est fermé
    except OSError:  # la sonnette existe, mais JARVIS ne répond pas (il charge, ou il se ferme)
        pass  # « pass » = ne fait rien : il est quand même ouvert
    return True  # JARVIS est ouvert


def attendre(appels):  # appelée par app.py, avec la sonnette installée
    """Attend que quelqu'un sonne, puis renvoie son message."""
    with appels.accept() as appel:  # quelqu'un sonne ; on raccroche tout seul à la fin
        try:  # « essaie »...
            return appel.recv_bytes()  # ...de lire son message
        except EOFError:  # il a raccroché sans laisser de message
            return MONTRE  # on se montre, sans allumer le micro
