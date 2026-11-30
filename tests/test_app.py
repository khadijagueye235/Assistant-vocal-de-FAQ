"""Interface Gradio (app/app.py) : les cas d'affichage, sans charger de modèle."""

import importlib.util
from pathlib import Path

import pytest

from src.config import RACINE
from src.pipeline import Latences, Reponse

LATENCES = Latences(0.3, 0.012, 0.0004, 0.32)


@pytest.fixture(scope="module")
def app():
    """Importe app/app.py comme un module (le dossier app/ n'est pas un paquet)."""
    spec = importlib.util.spec_from_file_location("app_gradio", RACINE / "app" / "app.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # construit l'interface, sans préchauffer
    return module


def _reponse(transcription="c'est quoi le mtcn", id_question=10, audio=Path("r.mp3")):
    return Reponse(
        transcription=transcription,
        id_question=id_question,
        question_trouvee="Qu'est-ce qu'un numéro de contrôle (MTCN) ?" if id_question else None,
        score=0.92 if transcription else None,
        reponse_texte="Le MTCN est…",
        audio_reponse=audio,
        latences=LATENCES,
    )


def _traiter(app, monkeypatch, reponse):
    monkeypatch.setattr(app, "repondre", lambda audio: reponse)
    noms = ("transcription", "question", "statut", "reponse", "audio", "latences", "info")
    return dict(zip(noms, app.traiter("question.wav"), strict=True))


def test_liste_des_30_questions(app):
    assert len(app.QUESTIONS_FAQ.splitlines()) == 30


def test_aucun_audio(app):
    assert "Aucun audio" in app.traiter(None)[2]


def test_question_retrouvee(app, monkeypatch):
    s = _traiter(app, monkeypatch, _reponse())
    assert "Question retrouvée" in s["statut"] and "0.920" in s["statut"]
    assert s["audio"] == "r.mp3"
    assert "total 0.32 s" in s["latences"]


def test_hors_faq(app, monkeypatch):
    s = _traiter(app, monkeypatch, _reponse(id_question=None))
    assert "Je ne sais pas" in s["statut"]
    assert s["question"] == "—"


def test_rien_entendu(app, monkeypatch):
    s = _traiter(app, monkeypatch, _reponse(transcription="", id_question=None))
    assert "rien entendu" in s["statut"]


def test_voix_indisponible_garde_la_reponse_ecrite(app, monkeypatch):
    s = _traiter(app, monkeypatch, _reponse(audio=None))
    assert s["audio"] is None
    assert "synthèse vocale indisponible" in s["statut"]
    assert s["reponse"] == "Le MTCN est…"
