"""Les mains de JARVIS : ouvrent une app ou un site, mais seulement ceux de ta liste."""

import os  # permet de parler à Windows, par exemple pour ouvrir une app

APPS = "shell:AppsFolder\\"  # le dossier des apps de Windows (« \\ » compte pour un seul « \ »)

# Pour ajouter un site : une nouvelle ligne, avec son nom et son adresse https.
# Pour ajouter une app : tape Get-StartApps dans PowerShell et recopie son « AppID ».
LISTE = {  # le nom que Gemini connaît : ce que Windows doit ouvrir
    "Visual Studio Code": APPS + "Microsoft.VisualStudioCode",  # ton éditeur de code
    "Word": APPS + "Microsoft.Office.WINWORD.EXE.15",  # tes rapports et tes lettres
    "File Explorer": APPS + "Microsoft.Windows.Explorer",  # l'Explorateur de fichiers
    "WhatsApp": APPS + "5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App",  # tes messages
    "Instagram": APPS + "Facebook.InstagramBeta_8xx8rvfyw5nnt!App",  # l'app Instagram
    "YouTube": "https://www.youtube.com",  # un site : il s'ouvre dans ton navigateur
    "GitHub": "https://github.com",  # un autre site, pour tes projets
}  # fin de la liste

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


def ouvrir(nom):  # nom = ce que Gemini demande d'ouvrir
    """Ouvre une app ou un site de la liste, puis raconte en anglais ce qui s'est passé."""
    if nom not in LISTE:  # la sécurité : Gemini demande, mais c'est ta liste qui décide
        return f"{nom} is not in the list, so it was not opened."  # on n'ouvre rien
    try:  # « essaie » d'ouvrir
        os.startfile(LISTE[nom])  # comme un double-clic dans Windows
    except OSError:  # Windows ne trouve pas l'app : elle a peut-être été désinstallée
        return f"{nom} could not be opened."  # on le signale
    return f"{nom} is opening."  # tout s'est bien passé


if __name__ == "__main__":  # seulement si on lance mains.py directement, pour le tester
    print(ouvrir("File Explorer"))  # ouvre l'Explorateur de fichiers et affiche le résultat
