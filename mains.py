"""Les mains de JARVIS : ouvrent et ferment, mais seulement ce qui est dans ta liste."""

import os  # permet de parler à Windows, par exemple pour ouvrir une app
import subprocess  # fournie avec Python ; sert à lancer un autre programme
import winreg  # fournie avec Python ; lit les réglages de Windows

import fenetres  # notre fichier fenetres.py : reconnaît et ferme les fenêtres

APPS = "shell:AppsFolder\\"  # le dossier des apps de Windows (« \\ » compte pour un seul « \ »)
EDGE = r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe"  # où Windows note Edge

# Pour ajouter un site : une nouvelle ligne, avec son nom et son adresse https.
# Pour ajouter une app : tape Get-StartApps dans PowerShell et recopie son « AppID ».
LISTE = {  # le nom que Gemini connaît : ce que Windows doit ouvrir
    "Visual Studio Code": APPS + "Microsoft.VisualStudioCode",  # ton éditeur de code
    "Word": APPS + "Microsoft.Office.WINWORD.EXE.15",  # tes rapports et tes lettres
    "File Explorer": APPS + "Microsoft.Windows.Explorer",  # l'Explorateur de fichiers
    "WhatsApp": APPS + "5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App",  # tes messages
    "Instagram": APPS + "Facebook.InstagramBeta_8xx8rvfyw5nnt!App",  # l'app Instagram
    "YouTube": "https://www.youtube.com",  # un site : il s'ouvre dans sa propre fenêtre
    "GitHub": "https://github.com",  # un autre site, pour tes projets
}  # fin de la liste

# Pour fermer une app, il faut reconnaître sa fenêtre. Pour trouver le signe d'une nouvelle app :
# ouvre-la, puis lance python fenetres.py. Un site n'a besoin de rien : son adresse suffit.
SIGNES = {  # le nom de l'app : le signe de sa fenêtre
    "Visual Studio Code": "|code.exe|",  # le nom de son programme
    "Word": "|winword.exe|",  # pareil
    "File Explorer": "|explorer.exe|cabinetwclass|",  # les dossiers, pas la barre des tâches
    "WhatsApp": "|whatsapp.root.exe|",  # le nom de son programme
    "Instagram": "|facebook.instagrambeta_",  # elle utilise Edge : on regarde son identité
}  # fin des signes

OUTIL = {  # la fiche de l'action : on l'envoie à Gemini pour qu'il sache qu'elle existe
    "type": "function",  # c'est une fonction que Gemini peut demander de lancer
    "name": "open_app_or_website",  # le nom de l'action
    # Quand l'utiliser : seulement si tu demandes d'ouvrir quelque chose de la liste.
    "description": "Open an app or a website. Use it only when the user asks to open one.",
    "parameters": {  # ce que Gemini doit préciser
        "type": "object",  # un groupe d'informations...
        "properties": {  # ...qui contient une seule chose :
            "name": {"type": "string", "enum": list(LISTE)},  # un nom, à choisir dans ta liste
        },  # fin du contenu
        "required": ["name"],  # ce nom est obligatoire
    },  # fin des précisions
}  # fin de la fiche


OUTIL_FERMER = {  # la fiche de la deuxième action : fermer
    "type": "function",  # c'est une fonction que Gemini peut demander de lancer
    "name": "close_app_or_website",  # le nom de l'action
    # Quand l'utiliser : seulement si tu demandes de fermer quelque chose de la liste.
    "description": "Close an app or a website. Use it only when the user asks to close one.",
    "parameters": OUTIL["parameters"],  # les mêmes précisions : un nom de ta liste
}  # fin de la fiche


def ouvrir_site(adresse):  # adresse = l'adresse https du site
    """Ouvre un site dans sa propre fenêtre Edge, pour pouvoir le fermer sans tes onglets."""
    try:  # « essaie » de trouver Edge
        edge = winreg.QueryValue(winreg.HKEY_LOCAL_MACHINE, EDGE)  # le chemin du programme
        subprocess.Popen([edge, f"--app={adresse}"])  # --app = une fenêtre sans onglets
    except OSError:  # Edge est introuvable
        os.startfile(adresse)  # alors on l'ouvre comme avant, dans ton navigateur


def ouvrir(nom):  # nom = ce que Gemini demande d'ouvrir
    """Ouvre une app ou un site de la liste, puis raconte en anglais ce qui s'est passé."""
    if nom not in LISTE:  # la sécurité : Gemini demande, mais c'est ta liste qui décide
        return f"{nom} is not in the list, so it was not opened."  # on n'ouvre rien
    try:  # « essaie » d'ouvrir
        if LISTE[nom].startswith("https://"):  # c'est un site
            ouvrir_site(LISTE[nom])  # dans sa propre fenêtre
        else:  # c'est une app
            os.startfile(LISTE[nom])  # comme un double-clic dans Windows
    except OSError:  # Windows ne trouve pas l'app : elle a peut-être été désinstallée
        return f"{nom} could not be opened."  # on le signale
    return f"{nom} is opening."  # tout s'est bien passé


def fermer(nom):  # nom = ce que Gemini demande de fermer
    """Ferme une app ou un site de la liste, puis raconte en anglais ce qui s'est passé."""
    if nom not in LISTE:  # la même sécurité que pour ouvrir
        return f"{nom} is not in the list, so it was not closed."  # on ne ferme rien
    site = LISTE[nom].startswith("https://")  # vrai pour un site, faux pour une app
    # Edge donne à la fenêtre d'un site une identité qui commence par MSEdge, puis son adresse.
    domaine = LISTE[nom].removeprefix("https://").split("/")[0]  # ex. : www.youtube.com
    signe = f"|msedge.{domaine}_" if site else SIGNES.get(nom)  # le signe de sa fenêtre
    if not signe:  # tu as ajouté une app dans LISTE, mais pas dans SIGNES
        return f"I do not know how to close {nom} yet."  # on le signale
    avant, apres = fenetres.fermer(signe)  # combien de fenêtres avant, et combien après
    if not avant and site:  # le site est peut-être dans un onglet, mais on n'y touche pas
        return f"{nom} has no window of its own. If it is in a browser tab, close it yourself."
    if not avant:  # aucune fenêtre trouvée
        return f"{nom} is not open."  # il n'y avait rien à fermer
    if apres:  # l'app n'a pas voulu se fermer : elle pose sans doute une question
        return f"{nom} is still open. It may be asking the user whether to save."  # à toi
    return f"{nom} is closed."  # tout s'est bien passé


if __name__ == "__main__":  # seulement si on lance mains.py directement, pour le tester
    print(ouvrir("File Explorer"))  # ouvre l'Explorateur de fichiers et affiche le résultat
