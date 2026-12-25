"""Control automatico de un borrador contra la transcripcion. Solo avisa: la revision la hace una persona.

No detecta versiculos mal escritos: un borrador llego a decir "tu reino sera duradero" (1 Samuel 13:14 dice
que NO sera duradero) porque asi estaba en los subtitulos.
"""
import re
import unicodedata

INTIMO = re.compile(
    r"\b(drog\w+|cocaina|heroina|adiccion\w*|adict\w+|toxicoman\w+|alcoholi\w+|carcel|preso|presa|cancer|"
    r"depresion|vih|sida|rehabilitacion|suicid\w+|abort\w+|divorci\w+)\b")
SIN_CONTENIDO = re.compile(r"\b(transcripcion|subtitulos|fallo tecnico|sin contenido)\b")
TRAMOS = (.35, .50, .65, .80)  # antes suele haber alabanza y anuncios


def normaliza(texto):
    texto = re.sub(r"\[[^\]]*\]", " ", texto.lower())
    texto = "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", texto).strip()


def _grupos(palabras):
    return [tuple(palabras[i:i + 4]) for i in range(len(palabras) - 3)]


def revisar(titulo, md, transcripcion):
    """Lista de avisos para quien revisa el borrador."""
    avisos = []
    palabras = normaliza(transcripcion).split()
    donde = {}
    for i, g in enumerate(_grupos(palabras)):
        donde.setdefault(g, i / len(palabras))
    texto = normaliza(md)

    huellas = [donde[g] for g in set(_grupos(texto.split())) if g in donde]
    flojos = [f"{int(a * 100)}-{int(a * 100) + 15} %" for a in TRAMOS
              if sum(a <= p < a + .15 for p in huellas) < 4]
    if flojos:
        avisos.append("Apenas recoge estas partes de la grabacion: " + ", ".join(flojos))

    for linea in md.splitlines():
        if linea.startswith(">"):
            continue  # texto biblico: se comprueba con la Biblia
        for cita in re.findall(r'"([^"\n]{12,}?)"|“([^”\n]{12,}?)”|«([^»\n]{12,}?)»', linea):
            cita = "".join(cita)
            grupos = _grupos(normaliza(cita).split())
            if grupos and sum(g in donde for g in grupos) / len(grupos) < .8:
                avisos.append(f"Frase entre comillas que no esta en la grabacion: {cita}")

    intimas = sorted(set(INTIMO.findall(texto)))
    if intimas:
        avisos.append("Posibles datos intimos: " + ", ".join(intimas))
    if SIN_CONTENIDO.search(texto):
        avisos.append("Habla de la transcripcion o de falta de contenido")
    if "estudio biblico" in normaliza(titulo) and re.search(r"\b(dominical|domingo)\b", texto):
        avisos.append("Es un estudio biblico y el texto habla de domingo")
    return avisos
