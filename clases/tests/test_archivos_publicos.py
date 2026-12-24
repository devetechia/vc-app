"""El servidor solo entrega los archivos de la web, nunca los internos."""
import sys
from pathlib import Path

import pytest

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import server  # noqa: E402

cliente = server.app.test_client()

PUBLICOS = (
    ["", "favicon.ico", "manifest.json", "logos/logo vc.png"]
    + [p.name for ext in ("html", "css", "js") for p in BASE.glob(f"*.{ext}")]
    + [p.relative_to(BASE).as_posix() for c in ("fuentes", "logos", "estudios", "cuestionarios") for p in (BASE / c).iterdir()]
)
INTERNOS = [
    "cookies.txt", "./cookies.txt", "//cookies.txt", "logos/../cookies.txt", "logos/%2e%2e/cookies.txt",
    "server.py", "auto_sync_studies.py", "live_status.py", "requirements.txt", "Dockerfile", "fly.toml",
    ".env", ".env.example", ".gitignore", ".dockerignore", "iniciar.bat", "test-auth.mjs", "vercel.json",
    "docs/arquitectura-estudio-biblico.md", "tests/test_live.py", "sync_studies.log",
]


@pytest.fixture(autouse=True, scope="module")
def cookies_de_mentira():
    f = BASE / "cookies.txt"
    creado = not f.exists()
    if creado:
        f.write_text("prueba", encoding="utf-8")
    yield
    if creado:
        f.unlink()


@pytest.mark.parametrize("ruta", PUBLICOS)
def test_publico(ruta):
    assert cliente.get("/" + ruta).status_code == 200


@pytest.mark.parametrize("ruta", INTERNOS)
def test_interno(ruta):
    r = cliente.get("/" + ruta, follow_redirects=True)
    assert r.status_code == 404
