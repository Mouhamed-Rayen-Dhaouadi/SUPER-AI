"""Point d'entrée de JARVIS : c'est le fichier à lancer. Il ouvre la fenêtre."""

import subprocess  # fournie avec Python ; sert à lancer un autre programme
import sys  # fournie avec Python ; sert à lire les options de la commande

import webview  # pywebview : affiche une page web dans une fenêtre de bureau

import cerveau  # notre fichier cerveau.py : parle avec Gemini
import cle  # notre fichier cle.py : garde la clé Gemini
import oreille  # notre fichier oreille.py ; Whisper se charge à ce moment


class Pont:  # une classe regroupe des fonctions et garde des informations
    """Ce que la page a le droit de demander à Python, et rien d'autre."""

    def ecouter(self):  # appelée par pont.js ; « self » = cet objet lui-même
        # Écoute le micro et garde le son ; le « _ » du nom le cache à la page.
        self._son = oreille.ecouter()

    def transcrire(self):  # appelée par pont.js, juste après ecouter()
        return oreille.transcrire(self._son)  # renvoie le texte à la page

    def repondre(self, texte):  # appelée par pont.js, avec le texte de ta phrase
        return cerveau.repondre(texte)  # renvoie la réponse de Gemini à la page


def main():  # tout ce qu'il faut faire au lancement
    if not cle.lire():  # pas de clé dans le coffre : c'est le premier lancement
        # Lance cle.py à part (sa petite fenêtre) et attend qu'il se ferme.
        subprocess.run([sys.executable, cle.__file__])
    webview.create_window(  # prépare la fenêtre, sans l'afficher encore
        title="JARVIS",  # le texte dans la barre du haut
        url="ui/index.html",  # la page à afficher ; le chemin part du dossier de app.py
        js_api=Pont(),  # donne le pont à la page
        width=420,  # largeur en pixels (les points de l'écran)
        height=560,  # hauteur en pixels
        min_size=(320, 440),  # taille minimum : largeur, hauteur
        background_color="#050A14",  # bleu nuit, pour éviter un flash blanc au départ
    )  # fin des réglages de la fenêtre
    # Affiche la fenêtre et attend qu'on la ferme.
    # Avec « python app.py --debug », les outils de développement s'ouvrent aussi.
    webview.start(debug="--debug" in sys.argv)


if __name__ == "__main__":  # vrai seulement si on lance ce fichier directement
    main()  # démarre JARVIS
