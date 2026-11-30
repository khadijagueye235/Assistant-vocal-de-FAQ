# Avancement du projet

*Mettre à jour une ligne à chaque brique terminée.*

| # | Brique | Responsable | État | Fichier |
|---|---|---|---|---|
| 1 | Choix du service et FAQ (30 questions) | B | ✅ fait | `data/faq.csv` |
| 2 | Nettoyage de la FAQ | A | ✅ fait | `data/faq.csv` |
| 3 | ASR (faster-whisper + VAD) | A | ✅ vocabulaire métier dans le prompt ; TEM 11 % sur le dev audio (wolof 37 %) | `src/asr.py` |
| 4 | Recherche par embeddings | A | ✅ e5-small, index question officielle + question_recherche + réponse, requêtes normalisées, seuil 0,8775 ; top1 dev texte 81 %, dev audio 77 % | `src/search.py`, `scripts/` |
| 5 | TTS (Edge TTS) | A | ✅ voix Denise, cache audio (TTS ~0,5 ms), sans voix si le réseau tombe | `src/tts.py` |
| 6 | Assemblage `repondre()` | A | ✅ pipeline complet, plus rien de simulé | `src/pipeline.py`, `docs/contrat_repondre.md` |
| 7 | Interface Gradio | C | ✅ micro et fichier, statut par cas, réponse lue, liste des 30 questions, détails repliés ; lancement depuis le notebook ; essais manuels | `app/app.py`, `docs/tests_interface.md` |
| 8 | Jeu de test oral (35 audios) | B | ✅ 30 questions de la FAQ + 5 hors FAQ, 6 locuteurs, consentement recueilli ; audios sur le Drive | `data/audio_test/manifeste.csv` |
| 9 | Mesures (taux, latences) | B | ✅ 18/30 bonnes (60 %), 5/5 hors FAQ refusées, 0,36 s médian sur GPU ; indicatif après correction : 21/30 | `scripts/mesurer_test.py`, `results/resultats_test*.csv` |
| 10 | Analyse des échecs | A + B | ✅ 10 échecs ASR sur 12, 2 de recherche (défaut d'index corrigé) | `results/cas_d_echec.csv` |
| 11 | README, fiche technique, support | C | 🟡 README de base, licence, CI et notebook Colab posés par A ; résultats du test ajoutés par B, interface documentée par C ; reste : capture d'écran et noms | `README.md`, `docs/` |

**Légende :** ✅ fait · 🟡 en cours · ⬜ à faire
