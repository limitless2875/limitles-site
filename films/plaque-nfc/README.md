# Flyer vidéo · plaque avis Google NFC (16 s, 1080×1920)

1. `python3 textures.py && node shot.js ui/` : face de la plaque et écran du téléphone
2. `python3 film.py S3 rendus/ --pct 67 --spp 8 --ui ui/` : un plan 3D (Blender `bpy`). Plans : S1 S2a S2b S3 S4a S4b S4d S5 S6 S7
3. `python3 post.py rendus/ assets/fond.mp4` : halo, transitions, grain
4. `python3 son.py sfx/ assets/son.wav` : musique et bruitages (demande `earshot`)
5. `npx hyperframes@0.10.82 render` : textes animés et export final (`index.html`)
