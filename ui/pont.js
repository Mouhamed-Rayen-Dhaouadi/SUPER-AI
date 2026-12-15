// Le pont : un clic sur Parler enchaîne écouter, réfléchir et répondre.

const boutonParler = document.getElementById("parler"); // trouve le bouton dans la page

async function converser() { // « async » = peut attendre sans bloquer la fenêtre
  speechSynthesis.cancel(); // JARVIS se tait, sinon il s'écouterait lui-même
  boutonParler.disabled = true; // bloque le bouton, pour ne pas écouter deux fois à la fois
  try { // « essaie » ce qui suit
    changerEtat("ecoute"); // cercle vert
    await pywebview.api.ecouter(); // appelle Python et attend que tu aies fini de parler
    changerEtat("reflexion"); // cercle violet
    const texte = await pywebview.api.transcrire(); // appelle Python et attend le texte
    if (texte) { // si tu as dit quelque chose
      statut.textContent = "« " + texte + " »"; // montre ce que JARVIS a compris
      parler(await pywebview.api.repondre(texte)); // attend la réponse de Gemini, puis la dit
    } else { // sinon (silence)
      parler("Sorry, I did not hear you."); // JARVIS s'excuse
    } // fin de si
  } catch (erreur) { // « si ça casse » (par exemple : pas d'Internet)
    changerEtat("repos"); // retour au cercle bleu
    statut.textContent = "Erreur : " + erreur.message; // affiche le problème sous le cercle
  } finally { // « dans tous les cas », à la fin
    boutonParler.disabled = false; // débloque le bouton
  } // fin de try
} // fin de converser

boutonParler.addEventListener("click", converser); // à chaque clic, lance converser
