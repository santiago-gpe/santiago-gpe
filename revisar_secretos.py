"""Revisa el repositorio antes de subir a GitHub.

  python revisar_secretos.py            -> solo claves y contraseñas (repos privados)
  python revisar_secretos.py --publico  -> además datos privados: correos, NIT, números de
                                           documentos, direcciones de bases y los términos del
                                           archivo local ~/.claude/terminos_privados.txt
                                           (empresas, personas; ese archivo nunca se sube)
"""
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).parent
PUBLICO = "--publico" in sys.argv

PATRONES = [
    (r"\b[0-9a-f]{40}\b", "clave de API de Odoo (40 hex)"),
    (r"gh[pousr]_[A-Za-z0-9]{20,}", "token de GitHub"),
    (r"sk-[A-Za-z0-9_-]{20,}", "clave de API"),
    (r"(?i)(password|contraseña|api[_ ]?key|clave)\s*[:=]\s*['\"][^'\"<]{6,}['\"]", "contraseña escrita"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "llave privada"),
]
PRIVADOS = [
    (r"[\w.+-]+@(?!users\.noreply\.github\.com|anthropic\.com|example\.)[\w-]+\.[\w.]+", "correo"),
    (r"\b\d{3}\.?\d{3}\.?\d{3}-\d\b", "NIT"),
    (r"\b(SO|PO|P|S|FP|FV|FE|NC|ND|CR|DSE|BO|RI)[/-]?(20\d\d/)?\d{3,}\b", "número de documento"),
    (r"(?i)\bST/(IN|OUT|INT)/\d+", "número de documento"),
    (r"(?i)https?://(?!tu\.odoo\.com|github\.com|claude\.com|www\.odoo\.com)[\w-]+(\.dev)?\.odoo\.com", "dirección de base Odoo"),
]
if PUBLICO:
    lista = pathlib.Path.home() / ".claude" / "terminos_privados.txt"
    if not lista.exists():
        sys.exit(f"Falta {lista} (un término privado por línea)")
    for t in lista.read_text(encoding="utf-8").splitlines():
        t = t.strip()
        if t and not t.startswith("#"):
            PRIVADOS.append((r"(?i)\b" + re.escape(t) + r"\b", "término privado"))
    PATRONES += PRIVADOS

hallazgos = []
for f in RAIZ.rglob("*"):
    if f.is_dir() or ".git" in f.parts or f.suffix.lower() not in {".md", ".py", ".json", ".txt", ".yaml", ".yml", ".html"}:
        continue
    if f.name == "revisar_secretos.py":
        continue
    texto = f.read_text(encoding="utf-8", errors="ignore")
    for patron, que in PATRONES:
        for m in re.finditer(patron, texto):
            linea = texto[: m.start()].count("\n") + 1
            hallazgos.append(f"{f.relative_to(RAIZ)}:{linea}: {que}: {m.group(0)[:40]}")

if PUBLICO:  # también los mensajes de los commits que se van a subir, que se ven en GitHub
    import subprocess
    log = subprocess.run(["git", "-C", str(RAIZ), "log", "HEAD", "--format=%h %B"], capture_output=True).stdout.decode("utf-8", "ignore")
    for patron, que in PATRONES + [(r"(?i)co-authored-by", "coautor en commit")]:
        for m in re.finditer(patron, log):
            hallazgos.append(f"mensaje de commit: {que}: {m.group(0)[:40]}")

if hallazgos:
    print("REVISAR ANTES DE SUBIR:")
    print("\n".join(hallazgos))
    sys.exit(1)
print("Sin secretos" + (" ni datos privados." if PUBLICO else "."))
