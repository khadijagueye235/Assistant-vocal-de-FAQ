"""Interface Gradio de l'assistant vocal de FAQ (rôle C)."""

import sys
from pathlib import Path

# Permet de lancer `python app/app.py` depuis la racine du projet :
# sans cela, Python ne trouve pas le dossier src/.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import gradio as gr

from src.pipeline import prechauffer, repondre
from src.search import charger_faq

# Les 30 questions officielles, affichées pour guider l'utilisateur : une
# question lue telle qu'elle est affichée est bien reconnue.
QUESTIONS_FAQ = "\n".join(f"{e.id}. {e.question}" for e in charger_faq())


def traiter(audio):
    """Appelée à chaque question. Renvoie 7 valeurs, dans l'ordre des sorties."""
    # Cas 1 : aucun audio envoyé.
    if audio is None:
        return (
            "",
            "—",
            "### ⚠️ Aucun audio reçu\nEnregistre ta question au micro ou téléverse un fichier.",
            "",
            None,
            "",
            "aucun",
        )

    r = repondre(audio)
    lat = r.latences

    latences = (
        f"ASR {lat.asr_s:.2f} s · recherche {lat.recherche_s * 1000:.0f} ms · "
        f"TTS {lat.tts_s:.2f} s · total {lat.total_s:.2f} s"
    )

    # Cas 2 : aucune parole détectée.
    if not r.transcription.strip():
        statut = "### 🔇 Je n'ai rien entendu\nRéessaie en parlant plus près du micro."
    # Cas 3 : question trouvée dans la FAQ.
    elif r.a_trouve:
        statut = f"### ✅ Question retrouvée\n<sub>score de similarité : {r.score:.3f}</sub>"
    # Cas 4 : hors FAQ, « je ne sais pas » bien visible, score en petit.
    else:
        score = f"{r.score:.3f}" if r.score is not None else "—"
        statut = (
            "### ❓ Je ne sais pas répondre à cette question\n"
            f"<sub>meilleur score : {score} (sous le seuil)</sub>"
        )

    # Cas 5 : synthèse vocale indisponible (pas de réseau).
    if r.audio_reponse is None:
        statut += "\n\n🔈 *Réponse non lue : synthèse vocale indisponible (réseau ?).*"
        fichier_audio = None
        info_audio = "aucun fichier audio produit"
    else:
        # Fichier partagé (cache) : on le lit seulement, on ne le modifie jamais.
        fichier_audio = str(r.audio_reponse)
        info_audio = fichier_audio

    return (
        r.transcription or "—",
        r.question_trouvee or "—",
        statut,
        r.reponse_texte,
        fichier_audio,
        latences,
        info_audio,
    )


with gr.Blocks(title="Assistant vocal de FAQ") as demo:
    gr.Markdown(
        "# 🎙️ Assistant vocal de FAQ\n"
        "Pose ta question à l'oral (micro ou fichier audio) et écoute la réponse."
    )

    with gr.Row():
        with gr.Column():
            entree = gr.Audio(
                sources=["microphone", "upload"],
                type="filepath",
                label="Ta question",
            )
            bouton = gr.Button("Envoyer", variant="primary")

        with gr.Column():
            statut = gr.Markdown()
            reponse = gr.Textbox(label="Réponse", lines=4)
            audio_sortie = gr.Audio(
                label="🔊 Réponse parlée (voix synthétique)",
                type="filepath",
                autoplay=True,
                interactive=False,
            )

    with gr.Accordion("Les 30 questions que je connais", open=False):
        gr.Markdown(QUESTIONS_FAQ)

    with gr.Accordion("Détails techniques", open=False):
        transcription = gr.Textbox(label="Transcription")
        question = gr.Textbox(label="Question retrouvée")
        latences = gr.Textbox(label="Latences")
        info_audio = gr.Textbox(label="Fichier audio de la réponse")

    bouton.click(
        traiter,
        inputs=entree,
        outputs=[
            transcription,
            question,
            statut,
            reponse,
            audio_sortie,
            latences,
            info_audio,
        ],
    )

if __name__ == "__main__":
    # Une seule fois, au démarrage (~20 s) : jamais dans traiter(). Placé ici et non
    # à l'import, pour que les tests puissent importer l'interface sans les modèles.
    prechauffer()
    # share=True : lien public valable 72 h, à ne partager qu'avec le groupe et le jury.
    demo.launch(share=True)
