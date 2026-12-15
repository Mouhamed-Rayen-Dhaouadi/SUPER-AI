"""Les yeux de JARVIS : lisent tes PDF et tes Word, mais seulement dans un dossier."""

import zipfile  # ouvre les fichiers zip ; un Word (.docx) en est un, en réalité
from pathlib import Path  # aide à écrire le chemin d'un fichier ou d'un dossier
from xml.etree import ElementTree  # lit le XML, le langage à balises que Word utilise

# Le seul dossier que JARVIS peut lire. Path.home() = ton dossier personnel dans Windows.
DOSSIER = Path.home() / "OneDrive" / "Desktop" / "Documents JARVIS"  # « / » assemble le chemin
TAILLE_MAX = 200_000  # nombre de lettres lues au maximum : environ 100 pages
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"  # début des balises Word


def fichiers():  # appelée à chaque question : un nouveau fichier est donc vu tout de suite
    """Donne les PDF et les Word du dossier : leur nom, et l'endroit où ils sont."""
    trouves = {}  # vide au départ ; on y range « nom : endroit »
    for chemin in sorted(DOSSIER.glob("*")):  # regarde tout ce qui est dans le dossier
        bon_type = chemin.suffix.lower() in (".pdf", ".docx")  # suffix = la fin du nom
        temporaire = chemin.name.startswith("~$")  # Word crée ces fichiers quand il est ouvert
        if bon_type and not temporaire:  # c'est un vrai document
            trouves[chemin.name] = chemin  # on le garde
    return trouves  # donne le résultat


def outil():  # une fonction, car la fiche change quand tu ajoutes un fichier
    """Prépare la fiche de l'action « lire » pour Gemini."""
    noms = list(fichiers()) or "none, the folder is empty"  # « or » = ou sinon, si c'est vide
    return {  # la fiche, comme OUTIL dans mains.py
        "type": "function",  # une fonction que Gemini peut demander de lancer
        "name": "read_document",  # le nom de l'action
        "description": (  # à quoi elle sert
            "Read a document, to summarize it or to answer questions about it. "  # lire
            "It must be in the folder 'Documents JARVIS' on the user's desktop. "  # où
            f"Files in this folder now: {noms}."  # les fichiers présents en ce moment
        ),  # fin de l'explication
        "parameters": {  # ce que Gemini doit préciser
            "type": "object",  # un groupe d'informations...
            "properties": {"name": {"type": "string"}},  # ...avec une seule chose : un nom
            "required": ["name"],  # ce nom est obligatoire
        },  # fin des précisions
    }  # fin de la fiche


def lire_pdf(chemin):  # chemin = l'endroit où est le fichier
    """Donne le texte d'un PDF."""
    from pypdf import PdfReader  # chargé ici et pas en haut : JARVIS démarre plus vite

    texte = ""  # vide au départ
    for page in PdfReader(chemin).pages:  # pour chaque page...
        texte += page.extract_text() + "\n"  # ...ajoute son texte, puis va à la ligne (\n)
        if len(texte) > TAILLE_MAX:  # on a déjà assez de texte
            break  # inutile de lire les pages suivantes
    return texte  # donne le texte


def lire_word(chemin):  # chemin = l'endroit où est le fichier
    """Donne le texte d'un document Word."""
    with zipfile.ZipFile(chemin) as boite:  # ouvre le zip ; « with » le referme à la fin
        racine = ElementTree.fromstring(boite.read("word/document.xml"))  # le texte est là
    texte = ""  # vide au départ
    for paragraphe in racine.iter(WORD + "p"):  # la balise « p » = un paragraphe
        for morceau in paragraphe.iter(WORD + "t"):  # la balise « t » = un morceau de texte
            texte += morceau.text or ""  # ajoute ce morceau, s'il n'est pas vide
        texte += "\n"  # fin du paragraphe : va à la ligne
    return texte  # donne le texte


def lire(nom):  # nom = le fichier que Gemini demande de lire
    """Donne à Gemini le texte d'un document, ou explique pourquoi c'est impossible."""
    chemin = fichiers().get(nom)  # la sécurité : on cherche seulement parmi les fichiers du dossier
    if not chemin:  # ce nom n'est pas dans le dossier
        return f"{nom} is not in the folder, so it was not read."  # on ne lit rien
    try:  # « essaie » de lire
        if chemin.suffix.lower() == ".pdf":  # c'est un PDF
            texte = lire_pdf(chemin)  # on utilise la fonction pour les PDF
        else:  # sinon, c'est un Word
            texte = lire_word(chemin)  # on utilise la fonction pour les Word
    except Exception:  # n'importe quel problème : fichier abîmé, mot de passe...
        return f"{nom} could not be read. It may be damaged, locked or protected."  # on le dit
    if not texte.strip():  # aucun texte : c'est sûrement un scan, donc des photos de pages
        return f"{nom} contains no text: it is probably a scan."  # on le dit aussi
    if len(texte) > TAILLE_MAX:  # le document est trop long
        texte = texte[:TAILLE_MAX]  # garde seulement le début
        texte += "\n[The document is too long: the rest was not read. Tell the user.]"  # prévient
    return texte  # donne le texte à Gemini


if __name__ == "__main__":  # seulement si on lance yeux.py directement, pour le tester
    print("JARVIS peut lire :", list(fichiers()) or "rien, le dossier est vide")  # la liste
