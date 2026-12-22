"""Revisa que ninguna habilidad tenga claves antes de subir a GitHub."""
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).parent
PATRONES = [
    (r"\b[0-9a-f]{40}\b", "clave de API de Odoo (40 hex)"),
    (r"gh[pousr]_[A-Za-z0-9]{20,}", "token de GitHub"),
    (r"sk-[A-Za-z0-9_-]{20,}", "clave de API"),
    (r"(?i)(password|contraseña|api[_ ]?key|clave)\s*[:=]\s*['\"][^'\"<]{6,}['\"]", "contraseña escrita"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "llave privada"),
]

hallazgos = []
for f in RAIZ.rglob("*"):
    if f.is_dir() or ".git" in f.parts or f.suffix.lower() not in {".md", ".py", ".json", ".txt", ".yaml", ".yml"}:
        continue
    texto = f.read_text(encoding="utf-8", errors="ignore")
    for patron, que in PATRONES:
        for m in re.finditer(patron, texto):
            linea = texto[: m.start()].count("\n") + 1
            hallazgos.append(f"{f.relative_to(RAIZ)}:{linea}: {que}")

if hallazgos:
    print("POSIBLES SECRETOS, no subir:")
    print("\n".join(hallazgos))
    sys.exit(1)
print("Sin secretos.")
