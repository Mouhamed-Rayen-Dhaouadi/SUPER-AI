"""La sonnette de JARVIS : le veilleur sonne, et JARVIS l'entend s'il est ouvert."""

# Fournis avec Python pour relier deux programmes : Listener attend un appel, Client appelle.
from multiprocessing.connection import Client, Listener

ADRESSE = r"\\.\pipe\jarvis"  # le nom de la sonnette ; tout reste dans Windows, sans Internet


def installer():  # appelée par app.py, à l'ouverture de JARVIS
    """Installe la sonnette. Renvoie None si un autre JARVIS est déjà ouvert."""
    try:  # « essaie » de l'installer
        return Listener(ADRESSE)  # Windows n'accepte qu'une seule sonnette de ce nom
    except PermissionError:  # le nom est déjà pris
        return None  # pas de deuxième sonnette


def sonner():  # appelée par veilleur.py, quand tu dis « Hey Jarvis »
    """Sonne chez JARVIS. Renvoie True s'il est ouvert, False s'il est fermé."""
    try:  # « essaie » de sonner
        Client(ADRESSE).close()  # sonne et raccroche aussitôt : aucun message n'est envoyé
    except FileNotFoundError:  # pas de sonnette
        return False  # JARVIS est fermé
    except OSError:  # la sonnette existe, mais JARVIS ne répond pas (il charge, ou il se ferme)
        pass  # « pass » = ne fait rien : il est quand même ouvert
    return True  # JARVIS est ouvert
