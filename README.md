# Assistant vocal de FAQ

[![CI](https://github.com/khadijagueye235/Assistant-vocal-de-FAQ/actions/workflows/ci.yml/badge.svg)](https://github.com/khadijagueye235/Assistant-vocal-de-FAQ/actions/workflows/ci.yml)
[![Ouvrir dans Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/khadijagueye235/Assistant-vocal-de-FAQ/blob/main/notebooks/demo_colab.ipynb)
[![Licence MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

On pose une question **à l'oral** sur les transferts d'argent au Sénégal.
L'assistant la transcrit, retrouve la question la plus proche dans une FAQ de
30 entrées (tirée des pages publiques de Western Union) et lit la réponse à voix
haute. S'il n'est pas assez sûr de lui, il dit « je ne sais pas » et renvoie
vers le service client plutôt que d'inventer. Une interface web (Gradio)
permet de l'essayer au micro, sur ordinateur ou sur téléphone.

Projet du cours *IA Voix et Vidéo*. Il n'est pas affilié à Western Union.

## Fonctionnement

```mermaid
flowchart LR
    A["Question orale<br/>interface Gradio"] --> B["ASR<br/>faster-whisper small<br/>+ VAD + vocabulaire métier"]
    B --> C["Recherche<br/>embeddings multilingual-e5-small<br/>similarité cosinus"]
    C --> D{"score ≥ 0,8775 ?"}
    D -- oui --> E[Réponse de la FAQ]
    D -- non --> F["« Je ne sais pas »"]
    E --> G["TTS<br/>Edge TTS + cache"]
    F --> G
    G --> H[Réponse parlée]
```

| Étape | Choix | Pourquoi |
|---|---|---|
| ASR | faster-whisper `small`, VAD, prompt avec le vocabulaire métier | Le prompt fait baisser de 40 % les erreurs sur les mots locaux (MTCN, Western Union, Wave) |
| Recherche | `multilingual-e5-small`, index question officielle + reformulation + réponse, requête normalisée | Meilleur top1 et meilleure séparation FAQ / hors FAQ parmi 4 modèles comparés |
| Seuil | 0,8775, calibré par une fonction d'utilité | Une réponse fausse dite avec assurance coûte plus cher qu'un refus |
| TTS | Edge TTS (voix Denise) + cache des 32 messages possibles | Chaque requête coûte environ 1 s fixe ; les réponses étant fixes, le cache ramène le TTS à moins d'1 ms |
| Interface | Gradio : micro ou fichier, réponse écrite et parlée | Lien public depuis Colab, utilisable sur téléphone ; chaque cas (refus, silence, voix indisponible) est affiché clairement |

## Résultats sur le jeu de test (voix réelles)

35 questions enregistrées par 6 personnes extérieures au groupe, avec leur
accord : les 30 questions de la FAQ et 5 questions hors FAQ. Ce jeu n'a servi
à aucun réglage ; il a été mesuré une seule fois, sur GPU T4
(`scripts/mesurer_test.py`).

| Mesure | Mesure officielle (en aveugle) | Après correction (indicatif) |
|---|---|---|
| Questions de la FAQ bien répondues | **18 / 30 (60 %)** | 21 / 30 (70 %) |
| Bonne question classée 1re, avant le seuil | 21 / 30 | 25 / 30 |
| Réponses fausses données avec assurance | 4 / 35 | 1 / 35 |
| Questions hors FAQ refusées | 5 / 5 | 5 / 5 |
| Latence totale, médiane / p95 | 0,36 s / 0,50 s | 0,35 s / 0,48 s |

- **Le chiffre de référence est 60 %.** Avec 30 questions, une question vaut
  3,3 points : l'intervalle de confiance à 95 % va de 42 % à 75 %.
- **Les 12 échecs ont été analysés un par un** (`results/cas_d_echec.csv`) :
  10 viennent de l'ASR (5 phrases inintelligibles, 5 mots clés mal transcrits,
  par exemple « documents » devenu « équipements »), 2 de la recherche.
- **Ces 2 échecs de recherche ont révélé un défaut** : des questions officielles
  lues mot pour mot n'étaient pas retrouvées, parce que l'index ne contenait plus
  leur texte depuis la réécriture de `question_recherche`. La correction (indexer
  aussi la question officielle) a été validée sur le jeu de **dev**, avec un seuil
  recalibré sur le dev (0,8775). Repasser ensuite le jeu de test donne 70 %, mais
  ce chiffre est **indicatif** : la correction a été décidée après avoir vu les
  échecs du test, qui n'est donc plus neutre.
- **Le seuil protège bien** : aucune question hors FAQ n'a reçu de réponse
  (meilleur score 0,857). Trois refus ont pourtant la bonne question en 1re
  position, à quelques millièmes sous le seuil ; on ne l'a pas baissé pour
  autant, ce serait régler le système sur le test.

## Résultats sur le jeu de développement

| Mesure | Texte écrit | Audio (8 voix synthétiques) |
|---|---|---|
| Bonne question classée 1re (top1) | 81 % | 77 % |
| Taux d'erreur sur les mots de l'ASR | — | 11 % (wolof : 37 %) |
| Questions hors FAQ refusées | 14 / 15 | 14 / 15 |

| Latence par question | GPU T4 (Colab) | CPU (PC portable) |
|---|---|---|
| ASR | 0,3 à 0,4 s | environ 2 s |
| Recherche | environ 15 ms | environ 15 ms |
| TTS (cache) | < 1 ms | < 1 ms |

Ces chiffres viennent du jeu de **développement**, celui sur lequel le système a
été réglé : ils sont optimistes. L'écart avec le jeu de test (77 % contre 70 %
de bonnes questions classées 1res) vient surtout des vraies voix, plus
difficiles à transcrire que les voix synthétiques.

## Démarrer

**Le plus simple :** le bouton *Ouvrir dans Colab* ci-dessus (choisir un GPU T4),
puis la section *6. Lancer l'interface* du notebook : elle affiche un lien
public `gradio.live` qu'on peut ouvrir sur ordinateur ou sur téléphone.

**En local** (Python 3.10 ou plus, [ffmpeg](https://ffmpeg.org/) installé) :

```bash
python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install torch --index-url https://download.pytorch.org/whl/cpu   # sans GPU NVIDIA
pip install -r requirements-dev.txt
python -m pytest -q
```

```python
from src.pipeline import prechauffer, repondre

prechauffer()  # une fois : charge les modèles et prépare les voix
r = repondre("ma_question.m4a")  # chemin, tableau numpy ou tuple de gr.Audio
print(r.transcription, r.id_question, r.reponse_texte, r.latences)
```

Le contrat complet de `repondre()` est dans [docs/contrat_repondre.md](docs/contrat_repondre.md).

### Interface

```bash
python app/app.py   # environ 20 s de chargement, puis un lien local et un lien public
```

On pose sa question au micro ou avec un fichier audio, et l'assistant affiche
puis lit la réponse. L'interface montre clairement les cas « je ne sais pas »,
« rien entendu » et « voix indisponible » (la réponse écrite reste affichée),
liste les 30 questions connues et donne, dans un volet replié, la
transcription, le score et les latences. Aucun enregistrement n'est conservé
par le projet. Le lien public dure 72 h au plus : ne le partager qu'avec les
personnes qui testent.

Essais manuels de l'interface (micro, fichier, silence, hors FAQ) :
[docs/tests_interface.md](docs/tests_interface.md).

![Interface de l'assistant vocal de FAQ](docs/interface.png)

## Structure

```
src/
  config.py      réglages (tous remplaçables par variable d'environnement)
  asr.py         audio -> texte (faster-whisper)
  search.py      texte -> question de la FAQ (embeddings)
  tts.py         texte -> audio (Edge TTS + cache)
  pipeline.py    repondre() : assemble les trois étapes, mesure les latences
app/app.py       interface Gradio
scripts/         comparaison des modèles, calibration du seuil, jeu de dev audio
data/            FAQ, jeux de développement et de test (voir data/LISEZMOI.md)
results/         résultats des évaluations (CSV)
notebooks/       démonstration Colab
tests/           tests automatiques (pytest)
docs/            contrat de repondre(), étude de latence du TTS, essais de l'interface
```

## Démarche

Chaque choix a été mesuré avant d'être adopté, et les mesures sont versionnées :

- **Choix du modèle de recherche** : 4 modèles × 2 index × 2 prétraitements
  (`scripts/evaluer_recherche.py`, `results/evaluation_recherche.csv`).
- **Seuil « je ne sais pas »** : calibré par une fonction d'utilité sur le jeu
  de dev ; on retient le milieu d'un plateau plutôt que le maximum brut, qui
  est bruité (`scripts/calibrer_seuil.py`).
- **Jeu de dev audio** (`scripts/generer_dev_audio.py`, `scripts/evaluer_dev_audio.py`) :
  il a révélé que la majuscule et la ponctuation ajoutées par Whisper faisaient
  perdre 12 points de top1 à la recherche, corrigé en normalisant la requête.
- **Questions confondues** : 17 questions reformulées pour se distinguer de
  leurs voisines, en cherchant systématiquement les régressions (`data/LISEZMOI.md`).
- **TTS phrase par phrase** : étudié, puis écarté au profit d'un cache, chiffres
  à l'appui ([docs/latence_tts.md](docs/latence_tts.md)).
- **Jeu de test** : manifeste vérifié avant la mesure, une seule mesure par audio
  (le script refuse d'écraser un résultat), analyse de chaque échec. Il a révélé
  un défaut d'index que le jeu de dev ne pouvait pas voir.

## Limites connues

- **Wolof** : Whisper ne connaît pas cette langue. Les questions qui mélangent
  wolof et français sont mal transcrites (37 % d'erreurs sur les mots).
  L'assistant les refuse le plus souvent plutôt que de mal répondre.
- **Questions proches dans la FAQ** : « retirer de l'argent » (n°23) et
  « documents pour le retrait » (n°30) restent difficiles à distinguer.
- **Vraies voix** : l'ASR cause 10 des 12 échecs du jeu de test. Un modèle
  Whisper plus grand (`medium`) serait la piste suivante, au prix de la latence.
- **Jeu de test** : petit (30 questions de la FAQ, 6 locuteurs, dont un qui en
  a enregistré 10) ; plusieurs personnes ont lu la question officielle au lieu
  de la reformuler, ce qui mesure moins la robustesse aux reformulations que
  prévu. Faute de transcription de référence écrite à l'écoute, le taux
  d'erreur de l'ASR n'est pas mesuré sur ce jeu et les causes des échecs sont
  déduites des transcriptions.
- **Seuil serré** : sur de vraies voix, les bonnes réponses et les refus se
  jouent à quelques millièmes autour de 0,8775.
- **Hors FAQ proche du domaine** : lors des essais de l'interface, « ouvrir un
  compte bancaire » a reçu la réponse sur l'envoi en ligne. Les questions qui
  partagent beaucoup de mots avec la FAQ restent le cas le plus risqué.
- Le TTS nécessite une connexion Internet. Sans réseau, la réponse s'affiche
  sans voix.

## Qualité

- Tests automatiques (pytest) : 87 tests, dont 74 rapides, lancés à chaque push
  par GitHub Actions avec ruff (style).
- Les tests qui chargent un modèle (marqueur `modele`) ou appellent Edge TTS
  (marqueur `reseau`) tournent en local ou sur Colab.

## Équipe

| Rôle | Membre | Responsabilité |
|---|---|---|
| A | Cheikh A. T. Ciss | Pipeline : ASR, recherche, TTS, évaluation sur le jeu de dev |
| B | Rokhaya C. Diouf | Données et mesures : FAQ, jeu de test oral (35 audios), mesures finales, analyse des échecs |
| C | Khadidiatou Gueye | Interface Gradio, essais de l'interface, documentation |

## Licence

Code sous licence [MIT](LICENSE). Le contenu de la FAQ reste la propriété de
Western Union (source de chaque réponse dans `data/faq.csv`).
