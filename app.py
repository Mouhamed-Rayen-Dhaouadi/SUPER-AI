"""Point d'entrée de JARVIS : c'est le fichier à lancer. Il ouvre la fenêtre."""

import os  # fournie avec Python ; sert ici à arrêter JARVIS d'un coup
import signal  # fournie avec Python ; les ordres qu'on peut envoyer à un programme
import subprocess  # fournie avec Python ; sert à lancer un autre programme
import sys  # fournie avec Python ; sert à lire les options de la commande
import threading  # fournie avec Python ; sert à faire deux choses en même temps

import webview  # pywebview : affiche une page web dans une fenêtre de bureau

import accueil  # notre fichier accueil.py : les phrases d'accueil de JARVIS
import cerveau  # notre fichier cerveau.py : parle avec Gemini
import cle  # notre fichier cle.py : garde la clé Gemini
import oreille  # notre fichier oreille.py ; Whisper commence à se charger à ce moment
import scene  # notre fichier scene.py : la scène de la vidéo
import sonnette  # notre fichier sonnette.py : reçoit les appels du veilleur


class Pont:  # une classe regroupe des fonctions et garde des informations
    """Ce que la page a le droit de demander à Python, et rien d'autre."""

    def accueillir(self):  # appelée par pont.js, quand tu dis « Hey Jarvis »
        return accueil.choisir()  # renvoie une phrase d'accueil à la page

    def ecouter(self):  # appelée par pont.js ; « self » = cet objet lui-même
        # Écoute le micro et garde le son ; le « _ » du nom le cache à la page.
        self._son = oreille.ecouter()

    def transcrire(self):  # appelée par pont.js, juste après ecouter()
        return oreille.transcrire(self._son)  # renvoie le texte à la page

    def repondre(self, texte):  # appelée par pont.js, avec le texte de ta phrase
        if scene.demandee(texte):  # « something artistic » : Gemini n'est pas appelé
            return scene.lancer()  # ouvre VS Code et renvoie la phrase de JARVIS
        return cerveau.repondre(texte)  # renvoie la réponse de Gemini à la page


def attendre_appels(fenetre, appels):  # tourne à côté, pendant que la fenêtre est ouverte
    """À chaque coup de sonnette, montre la fenêtre. Pour « Hey Jarvis », écoute aussi."""
    fenetre.events.loaded.wait()  # attend que la page soit prête
    from System import Action  # un outil de Windows, disponible une fois la fenêtre ouverte

    def passer_devant():  # une petite fonction, utilisée plus bas
        # « native » = la vraie fenêtre de Windows, celle que pywebview a créée.
        fenetre.native.TopMost = True  # la passe devant les autres...
        fenetre.native.TopMost = False  # ...mais sans la bloquer devant

    while True:  # recommence toujours ; s'arrête avec JARVIS
        message = sonnette.attendre(appels)  # attend un coup de sonnette, et lit son message
        fenetre.restore()  # remet la fenêtre à l'écran, si elle était réduite
        # Invoke = la fenêtre le fait elle-même. Le faire d'ici pourrait figer JARVIS.
        fenetre.native.Invoke(Action(passer_devant))
        if message == sonnette.ECOUTE:  # c'est « Hey Jarvis » : il faut aussi écouter
            fenetre.evaluate_js("appeler()")  # lance la fonction appeler() de pont.js


def main():  # tout ce qu'il faut faire au lancement
    appels = sonnette.installer()  # installe la sonnette, pour entendre le veilleur
    if not appels:  # il y en a déjà une : JARVIS est déjà ouvert
        sonnette.sonner(sonnette.MONTRE)  # on lui demande de se montrer...
        return  # ...au lieu d'ouvrir une deuxième fenêtre
    if not cle.lire():  # pas de clé dans le coffre : c'est le premier lancement
        # Lance cle.py à part (sa petite fenêtre) et attend qu'il se ferme.
        subprocess.run([sys.executable, cle.__file__])
    fenetre = webview.create_window(  # prépare la fenêtre, sans l'afficher encore
        title="JARVIS",  # le texte dans la barre du haut
        url="ui/index.html",  # la page à afficher ; le chemin part du dossier de app.py
        js_api=Pont(),  # donne le pont à la page
        width=420,  # largeur en pixels (les points de l'écran)
        height=560,  # hauteur en pixels
        min_size=(320, 440),  # taille minimum : largeur, hauteur
        background_color="#050A14",  # bleu nuit, pour éviter un flash blanc au départ
    )  # fin des réglages de la fenêtre
    # Attend les appels à côté. daemon=True : s'arrête en même temps que la fenêtre.
    threading.Thread(target=attendre_appels, args=(fenetre, appels), daemon=True).start()
    # Affiche la fenêtre et attend qu'on la ferme.
    # Avec « python app.py --debug », les outils de développement s'ouvrent aussi.
    webview.start(debug="--debug" in sys.argv)
    # Fenêtre fermée : JARVIS s'envoie l'ordre « arrête-toi ». Tout s'arrête aussitôt, micro aussi.
    os.kill(os.getpid(), signal.SIGTERM)  # getpid = son propre numéro


if __name__ == "__main__":  # vrai seulement si on lance ce fichier directement
    main()  # démarre JARVIS
