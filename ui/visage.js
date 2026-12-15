// Dessine le cercle hologramme et le fait passer en douceur d'un état à l'autre.

const canvas = document.getElementById("visage"); // la zone de dessin de la page
const ctx = canvas.getContext("2d"); // le « crayon » qui dessine dans cette zone
const statut = document.getElementById("statut"); // le texte sous le cercle

let cible = ETATS.repos; // la fiche vers laquelle on va (« let » = peut changer)
// Les réglages affichés en ce moment : une copie, pour ne pas modifier ETATS.
const actuel = { ...cible, couleur: [...cible.couleur] };
let phase = 0; // l'avancement de l'animation
let dernierTemps = performance.now(); // l'heure de l'image d'avant, en millisecondes

// --- Changer d'état -------------------------------------------------------

function changerEtat(nom) { // nom = "repos", "ecoute", "reflexion" ou "parole"
  cible = ETATS[nom]; // choisit la fiche ; le cercle s'en approchera peu à peu
  statut.textContent = cible.texte; // remplace tout le texte sous le cercle
} // fin de changerEtat

// --- Passer en douceur d'un état à l'autre --------------------------------

function approcher(a, b, part) { // avance de a vers b ; part va de 0 (rester) à 1 (arriver)
  return a + (b - a) * part; // exemple : de 0 vers 10 avec part = 0.1, on obtient 1
} // fin de approcher

function avancer(dt) { // dt = le temps passé depuis l'image d'avant, en secondes
  // La part du chemin à faire : le résultat est le même sur un PC lent ou rapide.
  const part = 1 - Math.exp(-5 * dt);
  for (const cle of ["vitesse", "amplitude", "eclat"]) { // pour chacun de ces 3 réglages...
    actuel[cle] = approcher(actuel[cle], cible[cle], part); // ...on s'approche de la cible
  } // fin de la boucle
  // Même chose pour le rouge, le vert et le bleu (map = « pour chaque valeur »).
  actuel.couleur = actuel.couleur.map((c, i) => approcher(c, cible.couleur[i], part));
  phase += dt * actuel.vitesse; // fait avancer l'animation, plus ou moins vite
} // fin de avancer

// --- Dessiner -------------------------------------------------------------

function couleur(opacite) { // opacite : 0 = invisible, 1 = bien visible
  const [r, v, b] = actuel.couleur.map(Math.round); // arrondit le rouge, le vert et le bleu
  return `rgba(${r}, ${v}, ${b}, ${opacite})`; // donne par exemple "rgba(64, 180, 255, 0.5)"
} // fin de couleur

function dessinerHalo(x, y, rayon) { // la lumière autour du cercle ; x et y = le centre
  // Un dégradé rond, qui va du centre vers l'extérieur.
  const halo = ctx.createRadialGradient(x, y, rayon * 0.2, x, y, rayon * 2);
  halo.addColorStop(0, couleur(0.6 * actuel.eclat)); // au centre : lumière plus ou moins forte
  halo.addColorStop(1, couleur(0)); // au bord : invisible
  ctx.fillStyle = halo; // prend ce dégradé comme peinture
  ctx.fillRect(x - rayon * 2, y - rayon * 2, rayon * 4, rayon * 4); // peint un carré autour
} // fin de dessinerHalo

function dessinerOnde(x, y, rayon, decalage, opacite) { // un cercle dont le bord ondule
  ctx.beginPath(); // commence un nouveau trait
  for (let i = 0; i <= 180; i++) { // place 181 points tout autour du cercle
    const angle = (i / 180) * Math.PI * 2; // la position du point (un tour = 2 × pi)
    const vague1 = Math.sin(angle * 3 + phase * 2 + decalage); // 3 bosses, dans un sens
    const vague2 = Math.sin(angle * 5 - phase * 3 + decalage * 2); // 5 bosses, dans l'autre
    const r = rayon * (1 + actuel.amplitude * (vague1 + vague2)); // distance au centre
    ctx.lineTo(x + Math.cos(angle) * r, y + Math.sin(angle) * r); // trait jusqu'au point
  } // fin de la boucle
  ctx.closePath(); // relie le dernier point au premier
  ctx.lineWidth = 2; // l'épaisseur du trait
  ctx.strokeStyle = couleur(opacite); // la couleur du trait
  ctx.stroke(); // dessine le trait
} // fin de dessinerOnde

// Un anneau coupé en segments, qui tourne autour du centre.
function dessinerAnneau(x, y, rayon, segments, sens, epaisseur) {
  const pas = (Math.PI * 2) / segments; // l'angle entre deux segments
  ctx.lineWidth = epaisseur; // l'épaisseur du trait
  ctx.strokeStyle = couleur(0.45); // la couleur, à moitié transparente
  for (let i = 0; i < segments; i++) { // pour chaque segment...
    const debut = i * pas + phase * sens; // ...son point de départ, qui tourne avec le temps
    ctx.beginPath(); // commence un nouveau trait
    ctx.arc(x, y, rayon, debut, debut + pas * 0.7); // 70 % de trait, 30 % de vide
    ctx.stroke(); // dessine le trait
  } // fin de la boucle
} // fin de dessinerAnneau

function dessiner() { // dessine une image complète
  const largeur = canvas.clientWidth; // la largeur de la zone de dessin
  const hauteur = canvas.clientHeight; // sa hauteur
  const x = largeur / 2; // le centre, en largeur
  const y = hauteur / 2; // le centre, en hauteur
  const rayon = Math.min(largeur, hauteur) * 0.24; // la taille du cercle, selon la place
  ctx.clearRect(0, 0, largeur, hauteur); // efface l'image d'avant
  dessinerHalo(x, y, rayon); // la lumière en premier, car elle est derrière
  for (let i = 0; i < 4; i++) { // 4 ondes, de plus en plus transparentes
    dessinerOnde(x, y, rayon, i * 0.8, 0.9 - i * 0.2); // chacune est un peu décalée
  } // fin de la boucle
  dessinerAnneau(x, y, rayon * 1.45, 3, 0.5, 3); // anneau intérieur : 3 longs segments
  dessinerAnneau(x, y, rayon * 1.65, 24, -0.25, 1.5); // anneau extérieur, dans l'autre sens
} // fin de dessiner

// --- Répéter environ 60 fois par seconde ----------------------------------

function ajusterTaille() { // appelée quand la fenêtre change de taille
  const densite = window.devicePixelRatio || 1; // le zoom de Windows (1.25 = 125 %)
  canvas.width = canvas.clientWidth * densite; // la vraie largeur du dessin, pour rester net
  canvas.height = canvas.clientHeight * densite; // la vraie hauteur
  ctx.setTransform(densite, 0, 0, densite, 0, 0); // agrandit le crayon pareil
} // fin de ajusterTaille

function image(temps) { // dessine une image ; temps = l'heure donnée par le navigateur
  // Les secondes depuis l'image d'avant, limitées à 0.1 pour éviter un saut brusque.
  const dt = Math.max(0, Math.min((temps - dernierTemps) / 1000, 0.1));
  dernierTemps = temps; // retient l'heure pour la prochaine fois
  avancer(dt); // met à jour les réglages
  dessiner(); // dessine l'image
  requestAnimationFrame(image); // demande au navigateur de recommencer
} // fin de image

// --- Démarrer -------------------------------------------------------------

new ResizeObserver(ajusterTaille).observe(canvas); // surveille la taille de la zone de dessin
changerEtat("repos"); // l'état de départ
requestAnimationFrame(image); // lance l'animation
