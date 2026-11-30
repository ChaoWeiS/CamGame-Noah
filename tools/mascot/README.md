# Noah, the mascot

Noah shows kids each move on the how-to cards (js/howto.js). His animations are
pre-rendered in Blender into 12-frame strips (assets/mascot/noah_<move>.webp) that CSS
steps through, so they play smoothly even on a TV browser.

Run from this folder, with Blender's Python (the `bpy` module):

    python3 rig.py                                   # Noah.glb → noah_rigged.blend (skeleton + heat weights)
    python3 anim.py -- full pump,tilt,twist,flap,glide,dive   # → frames/full_<move>_NN.png
    # then crop all frames to the same box (2,36,252,292) and join each move's 12 frames
    # side by side into ../../assets/mascot/noah_<move>.webp

To add a move: add a branch to `pose(move, ph)` in anim.py (ph runs 0→1 around the loop;
`armUp(side, degrees)` raises an arm, `rot(bone, axis, degrees)` turns any bone), render
it, and add a card to CARDS in js/howto.js.
