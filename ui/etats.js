// La personnalité visuelle de JARVIS : une fiche de réglages par état.

const ETATS = { // une grande boîte qui contient les 4 fiches
  repos: { // JARVIS attend
    texte: "En veille", // la phrase sous le cercle
    couleur: [64, 180, 255], // rouge, vert, bleu, de 0 à 255 : ici, bleu
    vitesse: 0.4, // rapidité : 0.2 = très calme, 3 = très rapide
    amplitude: 0.02, // déformation : 0 = rond parfait, 0.2 = très agité
    eclat: 0.35, // lumière autour : 0 = éteinte, 1 = maximum
  }, // fin de la fiche repos

  ecoute: { // JARVIS t'écoute
    texte: "hey leo", // la phrase sous le cercle
    couleur: [60, 230, 160], // beaucoup de vert : cercle vert
    vitesse: 0.9, // un peu plus rapide que le repos
    amplitude: 0.04, // ondule un peu plus
    eclat: 0.8, // lumière forte : il est attentif
  }, // fin de la fiche ecoute

  reflexion: { // JARVIS réfléchit
    texte: "doing my thing", // la phrase sous le cercle
    couleur: [170, 120, 255], // du bleu et du rouge : cercle violet
    vitesse: 2.5, // très rapide
    amplitude: 0.015, // presque rond : il est concentré
    eclat: 0.55, // lumière moyenne
  }, // fin de la fiche reflexion

  parole: { // JARVIS parle
    texte: "Je te réponds", // la phrase sous le cercle
    couleur: [255, 170, 60], // rouge au maximum et du vert : cercle orange
    vitesse: 1.8, // rapide
    amplitude: 0.09, // très ondulé, comme une voix
    eclat: 0.9, // lumière très forte
  }, // fin de la fiche parole
}; // fin de ETATS
