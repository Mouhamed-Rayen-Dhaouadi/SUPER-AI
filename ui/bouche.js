// La bouche de JARVIS : dit un texte à voix haute avec une voix de Windows.

const NOM_VOIX = "George"; // la voix à chercher : "George", "Hazel" ou "Susan"

speechSynthesis.getVoices(); // premier appel : Windows commence à charger les voix
let finVoix = 0; // l'heure où JARVIS a fini de parler, en millisecondes (0 = pas encore)

function parler(texte) { // texte = ce que JARVIS doit dire
  speechSynthesis.cancel(); // arrête la phrase en cours, s'il y en a une
  const phrase = new SpeechSynthesisUtterance(texte); // crée une « phrase à dire »
  phrase.lang = "en-GB"; // la langue : anglais de Grande-Bretagne
  // Parcourt les voix et garde la première dont le nom contient « George ».
  phrase.voice = speechSynthesis.getVoices().find((voix) => voix.name.includes(NOM_VOIX));
  phrase.rate = 1.1; // la vitesse : 1 = normale, 1.1 = un peu plus rapide
  phrase.onstart = () => changerEtat("parole"); // quand la voix commence : cercle orange
  phrase.onend = () => { // quand la voix finit
    changerEtat("repos"); // retour au cercle bleu
    finVoix = Date.now(); // retient l'heure de la fin
  }; // fin de onend
  speechSynthesis.speak(phrase); // lance la voix
} // fin de parler
