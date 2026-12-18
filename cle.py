"""Les clés de JARVIS : demandées une seule fois, puis rangées dans le coffre de Windows."""

import sys  # fournie avec Python ; lit le mot écrit après « python cle.py »

import keyring  # accès au coffre : le « Gestionnaire d'identification » de Windows


NOMS = {"gemini": "Gemini", "youtube": "YouTube"}  # le nom dans le coffre : le nom à afficher


def lire(nom="gemini"):  # appelée par app.py, cerveau.py et videos.py
    """Renvoie la clé rangée dans le coffre, ou None (= rien) si elle n'y est pas."""
    return keyring.get_password("JARVIS", nom)  # le nom de l'app, puis le nom de la clé


def oublier(nom="gemini"):  # appelée quand Google refuse une clé
    """Efface la clé du coffre."""
    keyring.delete_password("JARVIS", nom)  # les mêmes noms que dans lire()


def demander(nom="gemini"):  # appelée tout en bas de ce fichier
    """Ouvre une petite fenêtre pour coller la clé."""
    import tkinter  # petites fenêtres simples, fourni avec Python ; chargé seulement ici

    def enregistrer():  # appelée par un clic sur le bouton
        texte = champ.get().strip()  # lit la case et enlève les espaces autour
        if texte:  # si la case n'est pas vide
            keyring.set_password("JARVIS", nom, texte)  # range la clé dans le coffre
            fenetre.destroy()  # ferme la fenêtre

    fenetre = tkinter.Tk()  # crée la fenêtre
    fenetre.title("JARVIS")  # le texte dans la barre du haut
    fenetre.attributes("-topmost", True)  # la garde devant les autres fenêtres
    texte_titre = f"Colle ta clé {NOMS[nom]} avec Ctrl+V :"  # dit quelle clé il faut
    titre = tkinter.Label(fenetre, text=texte_titre)  # le texte, dans la fenêtre
    titre.pack(padx=30, pady=15)  # place le texte, avec de l'espace autour
    champ = tkinter.Entry(fenetre, width=45, show="•")  # la case ; des points cachent la clé
    champ.pack(padx=30)  # place la case sous le texte
    champ.focus_force()  # met le curseur dans la case
    bouton = tkinter.Button(fenetre, text="Enregistrer", command=enregistrer)  # le bouton
    bouton.pack(pady=15)  # place le bouton sous la case
    fenetre.mainloop()  # affiche la fenêtre et attend qu'elle se ferme


if __name__ == "__main__":  # seulement quand app.py ou videos.py lance cle.py
    # « python cle.py youtube » demande la clé YouTube ; sans rien après, la clé Gemini.
    demander("youtube" if "youtube" in sys.argv else "gemini")  # ouvre la petite fenêtre
