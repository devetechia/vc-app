"""El generador recibe la predicacion entera, no solo el principio y el final."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import auto_sync_studies as gen  # noqa: E402


def test_no_se_pierde_el_medio(monkeypatch):
    enviado = []

    def falso(messages, max_tokens):
        enviado.append(messages[0]["content"])
        return "## Idea central\nx", "stop"

    monkeypatch.setattr(gen, "nvidia_stream", falso)
    monkeypatch.setattr(gen, "log", lambda m: None)
    tr = "alabanza " * 5000 + "PREDICACION_CENTRAL " + "anuncios " * 5000
    assert gen.generate_study("Titulo", tr)
    assert tr in enviado[0]
    assert "recortado" not in enviado[0]


def test_demasiado_larga_avisa_en_vez_de_recortar():
    with pytest.raises(ValueError):
        gen.build_prompt("Titulo", "a" * (gen.MAX_TRANSCRIPT + 1))


def test_sin_predicacion_no_genera():
    with pytest.raises(ValueError):
        gen.build_prompt("Titulo", "no me voy a ver " * 60)
