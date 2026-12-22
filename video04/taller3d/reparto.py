"""Reparto del video 04, según la página 8 del brief de arte."""
from nucleo import *

OLA, AMARILLO, MOSTAZA = "#1F6C7C", "#C9932E", "#9A6A2A"


def ropa(kind, color, color2=None):
    return tela(color, kind, True, color2)


def reparto():
    """Se llama después de nueva(): los materiales pertenecen a la escena abierta."""
    R = {}
    R["nora"] = dict(sem=1, piel="#E0A478", rubor="#D98263", pelo="#4A2A1A", peinado="melena", parte=.30, cintillo="#3F7F8A", lentes="#1B1717", iris="#4A2A16",
                     arriba=ropa("lana", MOSTAZA), manga=ropa("algodon", "#E7DCC4"), cuello="#EFE6D2", falda=ropa("lana", "#5B4636"), calcetin="#E7DCC4", zapato="#6B2F26", camara=True, tablas=0)
    R["alumna"] = dict(sem=2, piel="#EDB48C", rubor="#DF8A6C", pelo="#A0682C", peinado="largo", parte=-.30, iris="#3C6A78", pecas="#B8683F", ceja=.0095,
                       arriba=ropa("lana", AMARILLO), manga=ropa("lana", AMARILLO), cuello="#F4EBD8", falda=ropa("lana", "#5E4330"), calcetin="#F4EBD8", zapato="#7A4A2A", tablas=16)
    R["profe"] = dict(sem=3, piel="#D99B70", rubor="#CC7B5C", pelo="#3B2417", peinado="corto", parte=.5, escala=1.10, ojo=.86, ceja=.0125, ancho=1.06,
                      arriba=ropa("algodon", "#E4DCC8"), manga=ropa("algodon", "#E4DCC8"), cuello="#F0E9D8", corbata="#5B3A2A", abajo=ropa("cotele", "#6A5238"), cinturon="#2A1B14", zapato="#3A2418", suela="#2A1B14", puntera=False)
    R["guardia"] = dict(sem=4, piel="#E8B08A", rubor="#D98468", pelo="#2A1B14", peinado="corto", parte=-.5, frente=.48, escala=1.07, ancho=1.08,
                        arriba=ropa("lana", "#5E6B78"), manga=ropa("lana", "#5E6B78"), cuello="#D9D2C2", abajo=ropa("cotele", "#3E4046"), zapato="#2A2A2E")
    R["papa"] = dict(sem=5, piel="#D79A72", rubor="#C97C5E", pelo="#5A5048", peinado="corto", parte=.4, escala=1.12, ojo=.88, ancho=1.14,
                     arriba=ropa("lana", "#6B6A68"), manga=ropa("lana", "#6B6A68"), cuello="#C9D3D6", abajo=ropa("rayas", "#8AA0AE", "#C9D3D6"), zapato="#4A3526", puntera=False, sombrero="#4A4642")
    R["biblio"] = dict(sem=6, piel="#E2AE8C", rubor="#CF8468", pelo="#8C857C", peinado="cola", parte=0, escala=1.04, ojo=.9, lentes="#6B4A2A",
                       arriba=ropa("lana", "#3C3A44"), manga=ropa("lana", "#3C3A44"), cuello="#EDE4D2", falda=ropa("lana", "#4A4038"), largo_falda=.36, zapato="#2A1B14", suela="#2A1B14", puntera=False, tablas=0, cintillo="#3C3A44")
    R["inspector"] = dict(sem=9, piel="#D9A078", rubor="#C97C5E", pelo="#5A5048", peinado="corto", parte=.4, arriba=ropa("cotele", "#6B4A34"), manga=ropa("cotele", "#6B4A34"), abajo=ropa("cotele", "#3E4046"))
    # el curso: ocho alumnos bien distintos entre sí
    curso = [
        dict(sem=11, piel="#8F5A3A", rubor="#7E4630", pelo="#1A110D", peinado="rizado", c="#7E3B2C", t="lana", abajo=ropa("cotele", "#55606B"), cuello="#EFE6D2"),
        dict(sem=12, piel="#EDB994", rubor="#E08E70", pelo="#C08A3E", peinado="melena", parte=.3, c="#59643A", t="lana", falda=ropa("lana", "#3E4A5A"), calcetin="#EFE6D2", cuello="#EFE6D2", pecas="#B8683F"),
        dict(sem=13, piel="#C98A5C", rubor="#B96A48", pelo="#221611", peinado="corto", parte=.5, c="#3A4E68", t="rayas", c2="#E8DDC4", abajo=ropa("algodon", "#8A6A42")),
        dict(sem=14, piel="#D9A078", rubor="#CB7B5C", pelo="#2B1A12", peinado="cola", parte=.1, c="#653240", t="lana", falda=ropa("lana", "#6B5340"), calcetin="#D8C48A", cuello="#F3EAD8", cintillo="#D9912F"),
        dict(sem=15, piel="#F0C2A0", rubor="#E39476", pelo="#B4562A", peinado="corto", parte=-.5, c="#94602C", t="cuadros", c2="#7A3E22", abajo=ropa("cotele", "#4A5A4A"), pecas="#BE6A42"),
        dict(sem=16, piel="#7A4A30", rubor="#6B3828", pelo="#140D0A", peinado="melena", parte=-.2, c="#B7A472", t="lana", falda=ropa("lana", "#8A3F2E"), calcetin="#EFE6D2", cintillo="#8E4232"),
        dict(sem=17, piel="#E3AC82", rubor="#D48466", pelo="#5A3A20", peinado="rizado", c="#5E7A62", t="cuadros", c2="#D8CDB0", abajo=ropa("algodon", "#5A4632"), lentes="#2A1B14"),
        dict(sem=18, piel="#EBB890", rubor="#DD8C6C", pelo="#3A2418", peinado="largo", parte=.35, c="#45425A", t="lana", falda=ropa("lana", "#4A4038"), calcetin="#C9D3D6", cuello="#EFE6D2"),
    ]
    for k, c in enumerate(curso):
        base = dict(c)
        col, t, c2 = base.pop("c"), base.pop("t"), base.pop("c2", None)
        for var, tl in (("", ropa(t, col, c2)), ("_ola", ropa("lana", OLA))):
            R[f"c{k}{var}"] = dict(base, arriba=tl, manga=tl, zapato=["#2E3440", "#7A3A2A", "#EDE4D2", "#3A5A4A"][k % 4])
        az = ropa("lana", "#22304E")               # uniforme chileno genérico, para la sala de hoy
        R[f"h{k}"] = dict(base, arriba=az, manga=az, cuello="#EDEBE4", zapato="#24262C", cintillo=None, **({"falda": ropa("lana", "#3A4152"), "calcetin": "#22304E"} if base.get("falda") else {"abajo": ropa("algodon", "#4A4F58")}))
    am = ropa("lana", AMARILLO)
    R["hoy"] = dict(R["c3"], sem=31, peinado="largo", parte=.3, arriba=am, manga=am, cuello=None, falda=None, abajo=ropa("algodon", "#3A4152"), cintillo="#F0AE1E", pelo="#2A1812", piel="#CF9468", rubor="#BC6E4C")
    R["guardia_ola"] = dict(R["guardia"], arriba=ropa("lana", OLA), manga=ropa("lana", OLA))
    R["nora_ola"] = dict(R["nora"], arriba=ropa("lana", OLA), manga=ropa("lana", OLA), camara=False)
    return R
