// "How to play" in pictures: a row of cards, each Noah showing a move and two or
// three words — for kids who won't read a paragraph. Shown during the countdown.
//   showHowTo(game, ['pump', 'tilt', 'twist'])  → returns { remove() }

// Each card is Noah, our guide, acting the move out: a strip of 12 pre-rendered frames
// (assets/mascot/noah_<move>.webp, made in Blender from his rigged model — see
// tools/mascot/) stepped through by CSS, so it costs nothing to play, even on a TV.
// Arrows drawn over Noah to show which way to move (in his frame's 250×256 box: head at
// the top, hands at shoulder height ≈ y 84 when his arms are out, feet at the bottom)
const arrow = (d) => `<path d="${d}" stroke="#f2b544" stroke-width="9" fill="none" stroke-linecap="round" marker-end="url(#ah)"/>`;
const DEFS = '<defs><marker id="ah" markerWidth="4" markerHeight="4" refX="2" refY="2" orient="auto"><path d="M0,0 L4,2 L0,4 z" fill="#f2b544"/></marker></defs>';
const CARDS = {
  // skiing
  pump: { label: 'Pump = faster', secs: 0.9, arrows: arrow('M18,110 L18,68') + arrow('M18,128 L18,170') + arrow('M232,110 L232,68') + arrow('M232,128 L232,170') },
  tilt: { label: 'Tilt to turn', secs: 2.2, arrows: arrow('M14,150 Q10,110 30,92') + arrow('M220,92 Q240,110 236,150') },
  twist: { label: 'Twist = sharp turn', secs: 1.6, arrows: arrow('M34,178 Q125,222 216,178') },
  // flying
  flap: { label: 'Flap down = up', secs: 0.8, arrows: arrow('M232,245 L232,170') },
  glide: { label: 'Arms out = glide', secs: 2.4, arrows: arrow('M178,196 Q214,210 236,246') },
  dive: { label: 'Arms down = drop', secs: 1.6, arrows: arrow('M222,112 L222,222') },
  // racing to the ark
  run: { label: 'Run on the spot', secs: 0.6, arrows: arrow('M40,240 L40,196') + arrow('M210,196 L210,240') },
  lean: { label: 'Lean to dodge', secs: 2.0, arrows: arrow('M100,250 L22,250') + arrow('M150,250 L228,250') },
  jump: { label: 'Jump the logs', secs: 1.1, arrows: arrow('M228,220 L228,120') },
  duck: { label: 'Duck the branches', secs: 1.6, arrows: arrow('M226,24 L226,130') },
  // fruit feast
  catch: { label: 'Catch the fruit', secs: 1.4, arrows: arrow('M64,150 L36,80') + arrow('M186,150 L214,80') },
  eat: { label: 'Bring it to your mouth', secs: 1.6, arrows: arrow('M222,190 Q228,104 172,62') },
  squat: { label: 'Squat to pick up', secs: 1.8, arrows: arrow('M226,48 L226,170') },
  // ark kitchen
  reach: { label: 'Reach an ingredient', secs: 1.8, arrows: arrow('M150,134 L236,134') },
  grab: { label: 'Make a fist', secs: 1.0, arrows: '<text x="226" y="70" font-size="54" text-anchor="middle" class="pulse">✊</text>' },
  carry: { label: 'Bring it to the pot', secs: 1.8, arrows: arrow('M234,124 Q216,190 150,194') },
  // the ark's password
  copy: { label: 'Copy the pose', secs: 2.4, arrows: '' },
};
const BASE = new URL('../assets/mascot/', import.meta.url).href;

export function showHowTo(game, ids, opts = {}) {
  const el = document.createElement('div');
  el.className = 'howto';
  el.innerHTML = ids.map((id) => `<div class="hcard"><div class="noah" style="background-image:url(${BASE}noah_${id}.webp);animation-duration:${CARDS[id].secs}s"><svg viewBox="0 0 250 290">${DEFS}<g transform="translate(0,30)">${CARDS[id].arrows}</g></svg></div><b>${CARDS[id].label}</b></div>`).join('');
  game.canvas.parentElement.appendChild(el);
  const place = () => {
    const c = game.canvas, cr = c.getBoundingClientRect(), pr = c.parentElement.getBoundingClientRect();
    Object.assign(el.style, { left: `${cr.left - pr.left + cr.width / 2}px`, top: `${cr.top - pr.top + cr.height * (opts.y ?? 0.62)}px`, fontSize: `${cr.height / 34}px` });
  };
  place();
  const t = setInterval(place, 300);
  return { remove() { clearInterval(t); el.remove(); } };
}
