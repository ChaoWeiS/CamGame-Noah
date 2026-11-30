// "How to play" in pictures: a row of cards, each Noah showing a move and two or
// three words — for kids who won't read a paragraph. Shown during the countdown.
//   showHowTo(game, ['pump', 'tilt', 'twist'])  → returns { remove() }

// Each card is Noah, our guide, acting the move out: a strip of 12 pre-rendered frames
// (assets/mascot/noah_<move>.webp, made in Blender from his rigged model — see
// tools/mascot/) stepped through by CSS, so it costs nothing to play, even on a TV.
const CARDS = {
  // skiing
  pump: { label: 'Pump = faster', secs: 0.9 },
  tilt: { label: 'Tilt to turn', secs: 2.2 },
  twist: { label: 'Twist = sharp turn', secs: 1.6 },
  // flying
  flap: { label: 'Flap down = up', secs: 0.8 },
  glide: { label: 'Arms out = glide', secs: 2.4 },
  dive: { label: 'Arms down = drop', secs: 1.6 },
};
const BASE = new URL('../assets/mascot/', import.meta.url).href;

export function showHowTo(game, ids) {
  const el = document.createElement('div');
  el.className = 'howto';
  el.innerHTML = ids.map((id) => `<div class="hcard"><div class="noah" style="background-image:url(${BASE}noah_${id}.webp);animation-duration:${CARDS[id].secs}s"></div><b>${CARDS[id].label}</b></div>`).join('');
  game.canvas.parentElement.appendChild(el);
  const place = () => {
    const c = game.canvas, cr = c.getBoundingClientRect(), pr = c.parentElement.getBoundingClientRect();
    Object.assign(el.style, { left: `${cr.left - pr.left + cr.width / 2}px`, top: `${cr.top - pr.top + cr.height * 0.62}px`, fontSize: `${cr.height / 34}px` });
  };
  place();
  const t = setInterval(place, 300);
  return { remove() { clearInterval(t); el.remove(); } };
}
