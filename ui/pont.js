// Le pont : un clic sur Parler, ou « Hey Jarvis », enchaîne écouter, réfléchir et répondre.

const boutonParler = document.getElementById("parler"); // trouve le bouton dans la page
const zoneReponse = document.getElementById("reponse"); // trouve la zone de la réponse écrite

async function converser() { // « async » = peut attendre sans bloquer la fenêtre
  speechSynthesis.cancel(); // JARVIS se tait, sinon il s'écouterait lui-même
  boutonParler.disabled = true; // bloque le bouton, pour ne pas écouter deux fois à la fois
  zoneReponse.textContent = ""; // efface la réponse précédente
  try { // « essaie » ce qui suit
    changerEtat("ecoute"); // cercle vert
    await pywebview.api.ecouter(); // appelle Python et attend que tu aies fini de parler
    changerEtat("reflexion"); // cercle violet
    const texte = await pywebview.api.transcrire(); // appelle Python et attend le texte
    if (texte) { // si tu as dit quelque chose
      statut.textContent = "« " + texte + " »"; // montre ce que JARVIS a compris
      const reponse = await pywebview.api.repondre(texte); // attend la réponse de Gemini
      zoneReponse.textContent = reponse; // l'écrit sous le cercle
      parler(reponse); // et la dit à voix haute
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

async function appeler() { // lancée par app.py quand tu dis « Hey Jarvis »
  await voixPretes; // utile juste après l'ouverture : attend que la voix de George soit prête
  // Vrai si JARVIS parle encore, ou s'il a fini depuis moins d'une seconde (« || » = ou).
  const ilParle = speechSynthesis.speaking || Date.now() - finVoix < 1000;
  const ditSonNom = zoneReponse.textContent.toLowerCase().includes("jarvis"); // « JARVIS » y est ?
  if (ilParle && ditSonNom) return; // sa propre voix l'a réveillé : on ne fait rien
  if (ilParle || boutonParler.disabled) { // il te parle, ou il t'écoute déjà : pas d'accueil
    boutonParler.click(); // clique à ta place : il se tait et t'écoute (sans effet s'il écoute)
    return; // c'est fini
  } // fin de si
  const accueil = await pywebview.api.accueillir(); // demande une phrase d'accueil à Python
  zoneReponse.textContent = accueil; // l'écrit sous le cercle
  parler(accueil, () => boutonParler.click()); // la dit ; ensuite, clique à ta place
} // fin de appeler
