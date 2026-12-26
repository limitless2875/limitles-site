# Film Porsche 911 GT3 RS

Film de 78,5 s (1920 × 1080, 24 i/s) : `videos/porsche-gt3rs.mp4`, affiche `videos/porsche-gt3rs.jpg`.

Film non officiel, sans lien avec Porsche AG. Images de synthèse, voix de synthèse (ElevenLabs).

## Fabrication

| Étape | Fichiers |
|---|---|
| Plans 3D (Blender 5.3 / Cycles, module `bpy`) | `road.py`, `dark.py` (ambiance heure bleue, massif, ville, jantes et freins), `sky.py`, `plate.py`, `shots.py`, `mountain.py`, `film.py`, `car.py`, `mats.py`, `dial.py` |
| Montage, étalonnage et transitions | `edl.py`, `conform.py` |
| Voix, moteur et mixage | `voix.py`, `engine.py`, `realeng.py` (moteur tiré d'un vrai passage de Porsche sur circuit), `mix5.py`, `asr.py` |
| Titres, compteurs, logo et rendu final (HyperFrames) | `build.py`, `build3.py` |

Les modèles 3D, décors, sons et images calculées ne sont pas dans le dépôt (plusieurs centaines de Mo).

## Musique

La version du dépôt utilise une musique originale générée pour ce film. L'instrumental fourni pour la version livrée à part n'est pas publié ici, car il appartient à ses auteurs.

## Chiffres

Source : Porsche Newsroom, 911 GT3 RS (génération 991.2, 2018).
520 ch, 470 Nm, 4,0 l atmosphérique, 9 000 tr/min, PDK 7 rapports, 0 à 100 km/h en 3,2 s, 0 à 200 km/h en 10,6 s, 312 km/h,
1 430 kg avec le Pack Weissach, Nürburgring boucle nord en 6 min 56,4 s.

- https://newsroom.porsche.com/en/products/porsche-911-gt3-rs-world-premiere-motorsport-naturally-aspired-engine-geneva-motor-show-weissach-aerodynamics-interior-chassis-technology-clubsport-14896.html
- https://newsroom.porsche.com/en/products/porsche-911-gt3-rs-nuerburgring-nordschleife-lap-time-below-seven-minutes-normally-aspirated-engine-green-hell-kevin-estre-lars-kern-15250.html

## Crédits

- Voiture : « 2018 Porsche 911 GT3 RS Weissach » par GT500Kicks!, CC BY 4.0, https://sketchfab.com/3d-models/dbc39a3eb046493fbaedba80b06ba30d (matériaux et éclairage modifiés)
- Décors et textures : Poly Haven, CC0
- Sons Freesound : 62931, 62932, 62933, 62934 (rfhache, Porsche sur circuit) et 71736, 71738 (audible-edge), CC BY 3.0 ; 113215, 113217 (victormalloy), 90404 (mmplisskin), 350674 (Dominik_W), CC0. Sons modifiés (égalisation, vitesse, niveau).
