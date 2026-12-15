"""La clé de JARVIS : demandée une seule fois, puis rangée dans le coffre de Windows."""

import keyring  # accès au coffre : le « Gestionnaire d'identification » de Windows


def lire():  # appelée par app.py et cerveau.py
    """Renvoie la clé rangée dans le coffre, ou None (= rien) si elle n'y est pas."""
    return keyring.get_password("JARVIS", "gemini")  # le nom de l'app, puis le nom de la clé


def oublier():  # appelée par cerveau.py quand Google refuse la clé
    """Efface la clé du coffre."""
    keyring.delete_password("JARVIS", "gemini")  # les mêmes noms que dans lire()


def demander():  # appelée tout en bas de ce fichier
    """Ouvre une petite fenêtre pour coller la clé."""
    import tkinter  # petites fenêtres simples, fourni avec Python ; chargé seulement ici

    def enregistrer():  # appelée par un clic sur le bouton
        texte = champ.get().strip()  # lit la case et enlève les espaces autour
        if texte:  # si la case n'est pas vide
            keyring.set_password("JARVIS", "gemini", texte)  # range la clé dans le coffre
            fenetre.destroy()  # ferme la fenêtre

    fenetre = tkinter.Tk()  # crée la fenêtre
    fenetre.title("JARVIS")  # le texte dans la barre du haut
    fenetre.attributes("-topmost", True)  # la garde devant les autres fenêtres
    titre = tkinter.Label(fenetre, text="Colle ta clé Gemini avec Ctrl+V :")  # le texte
    titre.pack(padx=30, pady=15)  # place le texte, avec de l'espace autour
    champ = tkinter.Entry(fenetre, width=45, show="•")  # la case ; des points cachent la clé
    champ.pack(padx=30)  # place la case sous le texte
    champ.focus_force()  # met le curseur dans la case
    bouton = tkinter.Button(fenetre, text="Enregistrer", command=enregistrer)  # le bouton
    bouton.pack(pady=15)  # place le bouton sous la case
    fenetre.mainloop()  # affiche la fenêtre et attend qu'elle se ferme


if __name__ == "__main__":  # seulement quand cle.py est lancé comme un programme (par app.py)
    demander()  # ouvre la petite fenêtre
