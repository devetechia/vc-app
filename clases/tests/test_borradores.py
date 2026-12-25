"""La tarea automatica deja borradores: nunca publica ni toca git."""
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import auto_sync_studies as gen  # noqa: E402
from control_estudio import revisar  # noqa: E402

FRASES = " ".join(f"palabra{i} idea{i} fe{i} gracia{i}" for i in range(2000))


@pytest.fixture
def tarea(tmp_path, monkeypatch):
    llamadas = []
    monkeypatch.setattr(gen, "BASE", tmp_path)
    monkeypatch.setattr(gen, "BORRADORES", tmp_path / "borradores")
    monkeypatch.setattr(gen, "LOCK_FILE", tmp_path / "lock")
    monkeypatch.setattr(gen, "log", lambda m: None)
    monkeypatch.setattr(gen.time, "sleep", lambda s: None)
    monkeypatch.setattr(gen, "get_videos", lambda: [{"id": "vid1", "title": "Estudio Bíblico | Prueba"}])
    monkeypatch.setattr(gen, "get_transcript", lambda v: FRASES)
    monkeypatch.setattr(gen, "generate_study", lambda t, tr: llamadas.append(t) or "## Idea central\n" + "texto " * 300)
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: pytest.fail(f"no debe ejecutar nada: {a}"))
    return tmp_path, llamadas


def test_deja_borrador_y_no_publica(tarea):
    carpeta, llamadas = tarea
    gen.run_sync()
    assert (carpeta / "borradores" / "vid1.md").exists()
    assert (carpeta / "borradores" / "vid1.transcripcion.txt").read_text(encoding="utf-8") == FRASES
    assert "Secciones incompletas" in (carpeta / "borradores" / "vid1.avisos.txt").read_text(encoding="utf-8")
    assert not (carpeta / "estudios").exists()
    gen.run_sync()
    assert len(llamadas) == 1  # no pisa un borrador pendiente


def test_no_rehace_lo_publicado(tarea):
    carpeta, llamadas = tarea
    (carpeta / "estudios").mkdir()
    (carpeta / "estudios" / "vid1.md").write_text("x" * 1500, encoding="utf-8")
    gen.run_sync()
    assert not llamadas


def test_control_avisa():
    malo = "## Idea central\nReunión dominical. Dijo «esto no se dijo nunca en la grabación» sobre su adicción."
    avisos = " ".join(revisar("Estudio Bíblico | X", malo, FRASES))
    for esperado in ("Apenas recoge", "no esta en la grabacion", "adiccion", "domingo"):
        assert esperado in avisos


def test_control_no_avisa_si_esta_bien():
    p = FRASES.split()
    bueno = "\n".join(" ".join(p[int(len(p) * a):int(len(p) * a) + 40]) for a in (.4, .55, .7, .85))
    assert revisar("Estudio Bíblico | X", bueno + f"\n«{' '.join(p[100:108])}»", FRASES) == []


def test_la_web_no_genera_estudios_al_momento():
    web = Path(gen.__file__).resolve().parent
    for nombre in ("estudio.html", "script.js"):
        assert "/api/study" not in (web / nombre).read_text(encoding="utf-8")
    assert "Estudio en preparación" in (web / "estudio.html").read_text(encoding="utf-8")


def test_si_la_api_falla_usa_los_subtitulos_del_pc(monkeypatch):
    def api_caida(*a, **k):
        raise gen.urllib.error.HTTPError("u", 500, "bloqueada", None, None)
    monkeypatch.setattr(gen, "log", lambda m: None)
    monkeypatch.setattr(gen, "http_get_json", api_caida)
    monkeypatch.setattr(gen, "get_transcript_whisper", lambda v: "audio")
    monkeypatch.setattr(gen, "get_transcript_subtitulos", lambda v: "subtitulos")
    assert gen.get_transcript("x") == "subtitulos"
    monkeypatch.setattr(gen, "get_transcript_subtitulos", lambda v: None)
    assert gen.get_transcript("x") == "audio"


def test_lee_los_subtitulos_de_youtube():
    json3 = '{"events":[{"id":1},{"segs":[{"utf8":"Dios"},{"utf8":" no"}]},{"segs":[{"utf8":"\\n"}]},{"segs":[{"utf8":"falla"}]}]}'
    assert gen.texto_json3(json3) == "Dios no falla"
