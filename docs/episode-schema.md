# Format de episode.json

```json
{
  "type": "info | culture",
  "date": "23 NOV. 2026",
  "title": "Titre de publication",
  "voice": "fr-FR-HenriNeural",
  "rate": "+10%",
  "scenes": [ ... ],
  "sources": ["url", "..."],
  "credits": "Photos : Unsplash (auteurs)",
  "hashtags": "#Gabon #241degres ..."
}
```

## Types de scènes (`kind`)
| kind | champs | usage |
|---|---|---|
| hook | kicker, headline, headline_size (facultatif) | accroche, 2 lignes max ; `headline_size` (ex. 150) réduit la police pour un titre de 3 lignes |
| brief | kicker, headline, problem, clear, cover | une info : titre + POURQUOI ÇA COMPTE + CONCRÈTEMENT (format INFO quotidien) |
| story | kicker, headline, stat, stat_label | une actu + un chiffre |
| split | kicker, left_title, left, right_title, right | pour vous / pour l'État |
| alert | kicker, headline, bullets[3] (les 2 premières = interdits, la dernière = action) | arnaque, sécurité |
| civic | kicker, headline (3 lignes courtes), question | réflexe citoyen + question — **ne plus utiliser** (supprimé de toutes les vidéos depuis le 30/11/2026) |
| cta | kicker, headline, sub | abonnement + commentaires |
| rank | kicker, rank, headline, stat, stat_label | élément de top (culture) |
| map | kicker, layers [{img, at}], shot (facultatif, pour la vignette) | infographie plein écran : calques 4K fixes (sans zoom) révélés à la fraction `at` de la scène ; carte du Gabon via `tools/carte_littoral.py` |
| screen | kicker, headline, shot, source | capture d'écran créditée d'une publication (short BUZZ) ; `image` facultative (sinon fond flou tiré de la capture) |

Chaque scène a `image` (URL d'une photo libre de droit, portrait de préférence) et `voice` (texte lu). La durée de la scène suit la voix.

## Extrait vidéo (`clip.json`, `pipeline/clip.py`)
Dossier `episodes/AAAA-MM-JJ-clip-<nom>/` contenant `clip.json` (la vidéo source `src.*` et `work/` restent hors dépôt).
```json
{
  "type": "clip",
  "date": "26 NOV. 2026",
  "video": "src.mp4",
  "video_url": "https://drive.google.com/file/d/<id>/view",
  "source_url": "lien de la vidéo d'origine (YouTube, Facebook, site du média…)",
  "start": "12:30.5", "end": "13:05",
  "speaker": "Prénom Nom", "role": "Fonction exacte",
  "kicker": "ENTRETIEN", "headline": "« LA PHRASE\nFORTE »", "cover_title": "« LA PHRASE\nFORTE »",
  "source": "Gabon 24 · 25/11/2026",
  "question": "Et toi, tu en penses quoi ?",
  "zoom": 1.15, "cover_at": 0.35,
  "fix": {"mot mal transcrit": "mot juste"},
  "title": "…", "hashtags": "…", "sources": ["…"], "credits": "Extrait : <média>"
}
```
- `python3 pipeline/clip.py <dossier> --transcribe` : transcription complète minutée (`out/transcript.txt`) pour choisir `start`/`end`.
- `--preview` : images de contrôle `out/prev_clip_*.jpg`, `out/prev_end.jpg`, `out/cover.jpg` ; relire `out/subtitles.txt` et corriger les mots mal compris avec `fix`.
- Sans option : `out/video.mp4` (vignette 1 s + extrait habillé + carton de fin 2,8 s), `cover.jpg`, `post.txt`.
- `headline` : 2 lignes de 18 caractères max ; `role` : 45 caractères max ; `source` : 35 caractères max.
- Vidéo verticale (téléphone, TikTok) : plein cadre automatiquement. Vidéo horizontale : bandeau central recadré (`zoom`) sur fond flou.

## Short BUZZ (`"type": "buzz"`)
- Dossier `episodes/AAAA-MM-JJ-buzz/`, scènes hook → screen → brief → cta, 20 à 40 s.
- `cover_title` : titre de la vignette (2 lignes de 14 caractères max).
- `shot` : chemin relatif au dossier de l'épisode (ex. `shots/01.png`), produit par
  `python3 tools/capture.py URL <dossier>/shots/01.png --above 10 --height 220` (ajuster pour garder le titre, la date et le nom du média, sans pub ni pop-up).
  Les captures ne sont pas versionnées (`episodes/*/shots/` dans .gitignore).
- `source` : « Média ou @compte · JJ/MM/AAAA » (35 caractères max), affiché en très petit en haut à droite (« Photo : … ») ; à omettre pour une photo Unsplash.

## Short CULTURE (`"type": "culture"`, une actu)
- Champs de vignette : `"cover_style": "short"`, `"cover_pill": "CULTURE"`, `"cover_pill_color": "green"`, `"cover_title"` (2 lignes de 14 caractères max), `"cover_image_scene"` (index de la scène dont la photo sert de fond), `"cover_shot_scene"` (index de la scène screen dont la photo est mise en avant, ex. celle de l'artiste).
- `shot` d'une scène `screen` : photo de l'article téléchargée dans `shots/` (hors dépôt) ou capture (`tools/capture.py`). `image` peut aussi être un chemin local relatif au dossier.
- `credit` (facultatif, toute scène) : petite mention en haut à droite quand la photo de fond vient d'un média.

## Rendu 4K et luminosité
- Sortie 2160×3840 (vidéo et vignette). La mise en page reste en coordonnées 1080×1920 ; les fonds sont traités en 4K.
- `RENDER_SCALE=1 python3 pipeline/make.py …` pour un aperçu rapide en 1080p.
- Les URL Unsplash sont demandées automatiquement en `w=2400`. Les photos d'articles sont souvent en 960 à 1200 px : elles sont agrandies, donc on les montre plutôt cadrées (scène `screen`) qu'en plein écran.

## Règles de mise en page
- Titres : 2 lignes de 14 caractères max (3 lignes de 10 max pour civic).
- `stat` : 12 caractères max.
- Voix brief : 40 à 60 mots par info. Voix : fr-FR-HenriNeural, débit +5 %, timbre de Stéphane via `voice_ref` (assets/voix/stephane_se.json, hors dépôt).
- cover : titre court en MAJUSCULES pour la vignette TikTok (32 caractères max, ex. « RACKET ROUTIER : TOLÉRANCE ZÉRO »).
- problem / clear : 70 caractères max ; titres brief : 2 lignes de 18 caractères max.
- split accepte left_color et right_color (red, green, blue, yellow).
- Écrire les sigles comme ils se prononcent dans `voice` (« F M I », « CCC moins ») et normalement à l'écran.

## Short « une personne, une actu » (`"type": "short"`, `"cover_style": "portrait"`)
- `cover_title` : 3 lignes de 13 caractères max, affichées en bandeaux (noir, noir, rouge) ; `cover_title_size` facultatif (118 par défaut).
- `cover_name` : nom et fonction sous le visage (40 caractères max) ; `cover_image_scene` : scène dont la photo sert de vignette (0 = hook).
- `cover_logos` (facultatif) : jusqu'à 2 logos sur pastille blanche ronde, à gauche puis à droite du visage, ex. `[{"image": "shots/logo_udb.png", "y": 1290}, {"image": "shots/logo_psd.png", "y": 1290}]` (`size` 250 par défaut). `cover_title_y` (300 par défaut) remonte le titre quand il a 4 lignes ; `cover_title_size` le réduit (94 pour 4 lignes de 17 caractères).
- Photo portrait : `python3 tools/portrait.py shots/source.jpg shots/portrait.jpg --cx 0.49 --cy 0.29 --fw 0.10 --size 0.36 --y 0.60` (cx, cy = centre du visage dans la source ; fw = largeur du visage / largeur de la source). Si tu refais un portrait, supprime `img/NN.jpg` des scènes qui l'utilisent.

## Montage dynamique (depuis le 07/12/2026, par défaut pour tous les formats)
- Scènes concernées : brief, screen, story, split, alert, rank, counter, timeline (pas hook ni cta). Coupe à chaque début de phrase des sous-titres s'il s'est écoulé au moins 2,4 s depuis la précédente, jamais dans la dernière 1,6 s de la scène.
- Plans alternés : large (zoom 1,00 → 1,08 avec glissement) et serré (zoom 1,22 → 1,29 sur le point `focus`). Coupe en whip : flou horizontal sur 0,10 s avant et 0,14 s après, éclair blanc de 2 images, whoosh discret.
- `"images": ["shots/01b.jpg", "…"]` : photos supplémentaires de la scène (même sujet), affichées à tour de rôle après la photo `image`. `"image_credits": ["Photo : Média · JJ/MM/AAAA", ""]` : crédit de chacune (vide pour Unsplash), affiché quand elle est à l'écran.
- `"focus": [x, y]` : point du sujet dans la photo `image` (fractions de la largeur et de la hauteur, 0.5/0.42 par défaut) ; `"image_focus": [[x, y], …]` : idem pour chaque photo de `images`. Indispensable pour une photo horizontale dont le sujet n'est pas au centre (la photo entière est gardée et cadrée sur ce point).
- Aperçu : `--preview` produit aussi `out/prev_NN_coupe.jpg` (image juste après la première coupe de la scène).
- `"montage": "classique"` au niveau de l'épisode : une seule photo par scène, zoom lent (ancien rendu).

## Motion design (depuis le 03/12/2026, pour tous les formats)
- **Titre qui claque** : `"bands": true` sur une scène hook → chaque ligne de `headline` arrive en bandeau (noir, noir, rouge) avec un effet de choc, l'une après l'autre ; le fond zoome plus fort (`"zoom"`, 0.18 par défaut avec bands, 0.07 sinon).
- **Bandeau nom et fonction** : `"lower_third": {"name": "…", "role": "…", "at": 1.3, "y": 1530}` sur n'importe quelle scène où la personne est à l'écran ; il glisse depuis la gauche à `at` secondes et repart avant la fin de la scène.
- **Chiffre animé** : scène `"kind": "counter"` avec `kicker`, `headline` court, `to` (valeur finale), `of` (total, facultatif : affiche « SUR … » et une jauge qui se remplit), `label`, `suffix` (ex. " %"), `count_dur` (1.6 s par défaut). Le chiffre vient toujours d'une source lue le jour même.
- **Frise ou schéma** : scène `"kind": "timeline"` avec `kicker`, `headline`, `steps` : [{"date": "JANVIER 2027", "text": "…"}] (3 étapes max, textes courts), révélées une à une sur un fond sombre.
- **Transitions de marque** : automatiques, des bandes vert, jaune et bleu balaient l'écran entre deux scènes.
- Cartes : pour une carte du Gabon, la scène `map` avec `tools/carte_littoral.py` reste disponible. Il n'y a pas encore de fond de carte de Libreville.
