# Tests de l'interface (C2)

Novembre 2026 · Interface Gradio (`app/app.py`) · Colab GPU T4

## Résultats

| # | Test | Ce qui a été dit | Attendu | Résultat | Question retrouvée | Score | ASR (s) | Voix |
|---|------|------------------|---------|----------|--------------------|-------|---------|------|
| 1 | FAQ | « Est-ce que c'est payant de créer un compte ? » | n°13 | Refus au 1er essai, OK après reformulation | n°13 | … | … | oui |
| 2 | FAQ | « C'est quoi le MTCN ? » | n°10 | Refus au 1er essai, OK après reformulation | n°10 | … | … | oui |
| 3 | FAQ | « Combien je peux envoyer par jour ? » | n°5 | OK | n°5 | … | … | oui |
| 4a | Hors FAQ | « Comment je fais pour ouvrir un compte bancaire ? » | « Je ne sais pas » | **Réponse fausse** (réponse n°1 donnée) | n°1 | … | … | oui |
| 4b | Hors FAQ | « Comment réparer un téléphone cassé ? » | « Je ne sais pas » | OK (refus correct) | — | … | … | — |
| 5 | Silence | (aucune parole) | « Je n'ai rien entendu » | OK | — | — | … | oui |
| 6 | Fichier téléversé | Fichier `.m4a` avec une question de la FAQ | Même résultat qu'au micro | OK après renommage | … | … | … | oui |

## Cas d'échec observés (à transmettre à A et B)

- **Refus à tort (tests 1 et 2)** : deux questions de la FAQ refusées avec une formulation libre, acceptées après reformulation. Cause probable : formulation éloignée du texte de la FAQ, ou sigle mal reconnu (MTCN). À confirmer avec la transcription.
- **Réponse fausse (test 4a)** : une question hors FAQ sur le compte bancaire a reçu la réponse n°1 (envoi en ligne), probablement à cause des mots proches (« virement bancaire », « créer un profil »). C'est le pire cas : le système répond avec assurance à côté.

## Remarques

- Fichier refusé par Gradio au premier essai : le nom avait une double extension (`Dakar 3.m4a.mp4`). Le renommer en `Dakar3.m4a` a réglé le problème. À signaler à B : pas d'espace ni de double extension dans les noms des audios du jeu de test.
- Les tests ont été faits avec des questions de l'équipe : ils valident l'interface, ils ne mesurent pas le système (c'est le rôle du jeu de test de B).