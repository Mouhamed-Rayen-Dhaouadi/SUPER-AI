# Fait démarrer le veilleur tout seul, à chaque ouverture de ta session Windows.
# Pour l'utiliser : tape & "C:\Dev\jarvis\demarrage.ps1" dans un terminal (une seule fois suffit).
# Pour l'annuler : Windows + R, tape shell:startup, puis supprime le raccourci JARVIS.

$ErrorActionPreference = "Stop"  # à la première erreur, on s'arrête au lieu de continuer
$projet = $PSScriptRoot  # le dossier de ce fichier, donc celui de JARVIS
$dossier = [Environment]::GetFolderPath("Startup")  # Windows ouvre tout ce qui est dans ce dossier
$outil = New-Object -ComObject WScript.Shell  # l'outil de Windows qui crée les raccourcis
$raccourci = $outil.CreateShortcut("$dossier\JARVIS.lnk")  # prépare un raccourci nommé JARVIS
$raccourci.TargetPath = "$projet\.venv\Scripts\pythonw.exe"  # ouvre Python, sans fenêtre noire
$raccourci.Arguments = """$projet\veilleur.py"""  # lui donne le veilleur à lancer, entre guillemets
$raccourci.WorkingDirectory = $projet  # le dossier où il travaille
$raccourci.Description = "Attend Hey Jarvis"  # le texte affiché quand la souris passe dessus
$raccourci.Save()  # enregistre le raccourci
Write-Host "C'est fait : JARVIS démarrera avec Windows."  # le dit dans le terminal
