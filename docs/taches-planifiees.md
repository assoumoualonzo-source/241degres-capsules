# Instructions des tâches planifiées

## INFO (tous les jours : lancement 17 h, capsule prête à 18 h, diffusion 19 h, heure de Libreville)
1. Cloner le dépôt, lire `docs/charte-editoriale.md` et `docs/episode-schema.md`.
2. Veille sur toutes les sources de la charte : 5 infos dont une sur le chef de l'État, à une place qui varie (jamais la même que la veille, jamais n°1 deux jours de suite), chacune confirmée par deux médias.
3. Pour chaque sujet : intérêt pour la population, intérêt pour l'État.
4. Images selon les « Principes communs » de la charte : pertinence (on montre la personne, le lieu ou l'objet dont on parle), photos d'articles dans `shots/` (`"image": "shots/NN.jpg"` et `"credit": "Photo : Média · JJ/MM/AAAA"`), sinon Unsplash lumineux et lié au sujet (w=2400). Rendu 4K automatique. Montage dynamique (charte, principe 5 quater) : 2 ou 3 photos par info quand les articles en ont qui montrent le même sujet (`images`, `image_credits`, `image_focus`), et contrôle de `out/prev_NN_coupe.jpg`.
5. Écrire `episodes/AAAA-MM-JJ-info/episode.json` (hook, 5 scènes brief, cta ; voix clonée via voice_ref ; pas de scène civic depuis le 30/11/2026).
6. `python3 pipeline/make.py <dossier> --preview` : contrôler les images et la vignette out/cover.jpg (date, logo, 5 infos lisibles, rien de coupé ; champ `cover` de chaque brief), corriger, puis rendu final.
   **Rendu final : ne jamais terminer la session pendant le rendu** (environ 15 à 20 min). Un rendu lancé avec nohup est tué dès que la session se termine : c'est ce qui a empêché la livraison du 2 décembre. Après l'avoir lancé, attendre au premier plan avec des commandes Bash de moins de 10 min (`for i in $(seq 1 18); do pgrep -f pipeline/make.py >/dev/null || break; sleep 30; done; ls -la <dossier>/out/video.mp4`), jusqu'à ce que `out/video.mp4` existe.
7. Remaster TikTok avec le plugin studio-video-ia (principe n°10 de la charte) : `out/<date> INFO (TikTok).mp4` en 1080p, regarder `out/zones_tiktok.png`.
8. Envoyer `video.mp4`, la version TikTok, `cover.jpg` et le texte de `post.txt` à l'utilisateur. Commit et push du JSON et de `post.txt`.
9. Si un événement national a eu lieu dans la journée (principe n°9) et qu'aucun dossier `*-short-*` du jour ne le traite, produire aussi son short.

## VEILLE VIDÉOS (tous les jours, ~8 h 40 Libreville)
1. Veille sur les vidéos des dernières 24–48 h (section « Veille vidéos » de la charte).
2. Envoyer à Stéphane 3 à 5 vidéos classées : qui, quoi, lien, date, pourquoi elle fait parler (preuves), passage et minutage proposés, titre proposé, et un rappel du dossier Drive où déposer les extraits.
3. Rien à commit.

## EXTRAITS (tous les jours, ~12 h 40 et ~17 h 10 Libreville)
1. Lister les vidéos du dossier Drive « 241degres - Clips à traiter » (id 1_0fo_fZl7uTtcyscLEZeE_CmIefK87pO) qui n'ont pas encore de dossier `episodes/*-clip-*` avec le même `video_url`.
2. Pour chacune : `clip.json`, `--transcribe` si pas de minutage, choix du passage (20–45 s, phrase entière), `--preview`, contrôle des images et des sous-titres, rendu final.
3. Envoyer vidéo, vignette, légende. Commit et push de `clip.json` et `out/post.txt` uniquement.
4. Aucun fichier nouveau : ne rien envoyer.

## CULTURE (tous les jours, ~11 h 10 Libreville)
Un short sur une seule actu culturelle (section « Short CULTURE quotidien » de la charte), dossier `episodes/AAAA-MM-JJ-culture/`, modèle `episodes/2026-11-27-culture/episode.json`. Ne pas reprendre un sujet déjà traité dans les 7 derniers jours (regarder les dossiers `*-culture`). Photos d'articles dans `shots/` avec la source à l'écran. Rendu 4K. Envoyer vidéo, vignette, légende ; commit et push de `episode.json` et `out/post.txt`.

## SHORTS « UNE PERSONNE, UNE ACTU » (tous les jours, lancement ~8 h 45 Libreville, 2 shorts prêts vers 10 h)
1. Cloner le dépôt, lire la section du même nom dans la charte et les modèles `episodes/2026-12-03-short-deguerpis/` et `episodes/2026-12-03-short-budget/`.
2. Veille 24–48 h, en commençant par l'agenda du jour (principe n°9 de la charte : un événement national du jour, comme un congrès de parti, impose l'un des 2 shorts, et un 3e short s'il a lieu après 10 h) ; choisir 2 sujets portés par 2 personnes différentes (pas celles des shorts de la veille, pas le sujet n°1 de la capsule INFO de la veille s'il a déjà été traité en short).
3. Pour chacun : photos d'articles dans `shots/`, portrait avec `python3 tools/portrait.py SRC shots/portrait.jpg --cx --cy --fw [--size 0.36 --y 0.60]` (regarder le résultat), capture avec `tools/capture.py`.
4. `episodes/AAAA-MM-JJ-short-<mot>/episode.json`, `--preview`, contrôle (vignette : visage net et grand, titre lisible, rien ne touche les sous-titres), rendu final : environ 7 à 11 min par short avec le motion design, donc plus que la limite de 10 min d'une commande. Lancer `nohup python3 pipeline/make.py <dossier> > <dossier>/render.log 2>&1 &`, puis attendre dans la session avec des commandes de moins de 10 min (`for i in $(seq 1 18); do pgrep -f pipeline/make.py >/dev/null || break; sleep 30; done; tail -1 <dossier>/render.log`) jusqu'à « OK ». Ne jamais terminer la session pendant un rendu.
5. Remaster TikTok de chaque short avec le plugin studio-video-ia (principe n°10 de la charte), contrôle de `out/zones_tiktok.png`.
6. Envoyer vidéo, version TikTok, vignette, `post.txt` et la légende ; commit et push de `episode.json` et `out/post.txt` uniquement.
