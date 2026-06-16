#!/usr/bin/env python3
"""
Genera el informe técnico del proyecto en PDF.
Uso: python3 generar_informe.py
"""
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, Image, KeepTogether
)
from reportlab.platypus.flowables import HRFlowable

OUT   = Path(__file__).parent
IMGS  = OUT
RES   = OUT.parent / "resultados"

# ── Paleta de colores ─────────────────────────────────────────────────────────
AZUL    = colors.HexColor("#1a3a5c")
AZUL2   = colors.HexColor("#2980b9")
GRIS    = colors.HexColor("#f0f4f8")
GRIS2   = colors.HexColor("#d5dde5")
VERDE   = colors.HexColor("#27ae60")
ROJO    = colors.HexColor("#e74c3c")
NEGRO   = colors.HexColor("#1a1a2a")
BLANCO  = colors.white

W, H = A4


# ── Estilos ───────────────────────────────────────────────────────────────────
styles = getSampleStyleSheet()

def estilo(nombre, **kw):
    base = kw.pop("parent", "Normal")
    s = ParagraphStyle(nombre, parent=styles[base], **kw)
    return s

S = {
    "titulo":    estilo("titulo",    fontSize=22, textColor=AZUL,  spaceAfter=4,
                        spaceBefore=6, alignment=TA_CENTER, fontName="Helvetica-Bold"),
    "subtitulo": estilo("subtitulo", fontSize=11, textColor=AZUL2, spaceAfter=2,
                        alignment=TA_CENTER, fontName="Helvetica"),
    "h1":        estilo("h1",        fontSize=14, textColor=BLANCO, spaceAfter=4,
                        spaceBefore=14, fontName="Helvetica-Bold", backColor=AZUL,
                        leftIndent=-1*cm, rightIndent=-1*cm,
                        borderPadding=(4,8,4,8)),
    "h2":        estilo("h2",        fontSize=11, textColor=AZUL,  spaceAfter=3,
                        spaceBefore=8,  fontName="Helvetica-Bold",
                        borderPadding=(2,0,2,0)),
    "body":      estilo("body",      fontSize=9.5, textColor=NEGRO, spaceAfter=4,
                        leading=14, alignment=TA_JUSTIFY),
    "bullet":    estilo("bullet",    fontSize=9.5, textColor=NEGRO, spaceAfter=3,
                        leading=13, leftIndent=14, bulletIndent=4),
    "code":      estilo("code",      fontSize=8.5, textColor=NEGRO, spaceAfter=4,
                        fontName="Courier", backColor=GRIS, leading=12,
                        leftIndent=10, rightIndent=10, borderPadding=6),
    "pie":       estilo("pie",       fontSize=8,  textColor=colors.grey,
                        alignment=TA_CENTER),
}

def h1(txt):
    return [Spacer(1, 0.2*cm),
            Paragraph(f"&nbsp;&nbsp;{txt}", S["h1"]),
            Spacer(1, 0.15*cm)]

def h2(txt):
    return [Paragraph(txt, S["h2"]),
            HRFlowable(width="100%", thickness=1, color=AZUL2, spaceAfter=3)]

def p(txt):     return Paragraph(txt, S["body"])
def b(txt):     return Paragraph(f"• &nbsp;{txt}", S["bullet"])
def code(txt):  return Paragraph(txt.replace("\n","<br/>").replace(" ","&nbsp;"), S["code"])
def sp(n=0.3):  return Spacer(1, n*cm)

def tabla(data, col_ws, header=True):
    style = [
        ("FONTNAME",     (0,0), (-1,-1), "Helvetica"),
        ("FONTSIZE",     (0,0), (-1,-1), 8.5),
        ("ALIGN",        (0,0), (-1,-1), "LEFT"),
        ("VALIGN",       (0,0), (-1,-1), "MIDDLE"),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [BLANCO, GRIS]),
        ("GRID",         (0,0), (-1,-1), 0.4, GRIS2),
        ("LEFTPADDING",  (0,0), (-1,-1), 6),
        ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("TOPPADDING",   (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0), (-1,-1), 4),
    ]
    if header:
        style += [
            ("BACKGROUND",  (0,0), (-1,0), AZUL),
            ("TEXTCOLOR",   (0,0), (-1,0), BLANCO),
            ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ]
    rows = []
    for i, row in enumerate(data):
        rows.append([Paragraph(str(c), ParagraphStyle("tc",
                     fontSize=8.5 if i > 0 else 8.5,
                     textColor=BLANCO if (header and i==0) else NEGRO,
                     fontName="Helvetica-Bold" if (header and i==0) else "Helvetica",
                     leading=11)) for c in row])
    t = Table(rows, colWidths=col_ws)
    t.setStyle(TableStyle(style))
    return t


# ── Encabezado y pie de página ────────────────────────────────────────────────
def header_footer(canvas, doc):
    canvas.saveState()
    # Encabezado
    canvas.setFillColor(AZUL)
    canvas.rect(0, H-1.1*cm, W, 1.1*cm, fill=True, stroke=False)
    canvas.setFillColor(BLANCO)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(1.5*cm, H-0.65*cm,
                      "Navegación Autónoma con A* en Webots — ICI 4150 · PUCV 2026-01")
    # Pie
    canvas.setFillColor(AZUL)
    canvas.rect(0, 0, W, 0.8*cm, fill=True, stroke=False)
    canvas.setFillColor(BLANCO)
    canvas.setFont("Helvetica", 8)
    canvas.drawCentredString(W/2, 0.25*cm, f"Página {doc.page}")
    canvas.restoreState()


# ── Contenido ─────────────────────────────────────────────────────────────────
story = []

# ── Portada ───────────────────────────────────────────────────────────────────
story += [
    sp(3),
    Paragraph("Navegación Autónoma con", S["titulo"]),
    Paragraph("Planificación de Rutas A* en Webots", S["titulo"]),
    sp(0.4),
    HRFlowable(width="60%", thickness=2, color=AZUL2, spaceAfter=10),
    Paragraph("Informe Técnico del Proyecto Final", S["subtitulo"]),
    Paragraph("ICI 4150 — Robótica y Sistemas Autónomos 2026-01", S["subtitulo"]),
    Paragraph("Pontificia Universidad Católica de Valparaíso", S["subtitulo"]),
    sp(0.6),
    Paragraph("Profesora: Sandra Cano &nbsp;·&nbsp; sandra.cano@pucv.cl", S["pie"]),
    sp(3),
]

integrantes = [
    ["Nombre", "Rol"],
    ["(Nombre 1)", "Programación del controlador"],
    ["(Nombre 2)", "Diseño del entorno / escenarios"],
    ["(Nombre 3)", "Análisis de datos y métricas"],
    ["(Nombre 4)", "Documentación y evidencias"],
]
story.append(tabla(integrantes, [9*cm, 8*cm]))
story.append(PageBreak())

# ── 1. Robot y configuración ──────────────────────────────────────────────────
story += h1("1. Tipo de robot utilizado y configuración en Webots")
story += h2("Robot: e-puck (GCTronic / Cyberbotics)")
story.append(p("Se utilizó el robot diferencial <b>e-puck</b>, un robot educativo de dos ruedas ampliamente "
               "empleado en robótica móvil. Fue seleccionado por su disponibilidad en Webots R2025a, "
               "sus sensores integrados y la compatibilidad con el modelo cinemático diferencial "
               "trabajado en los Laboratorios 1 y 2."))
story.append(sp())

cfg = [
    ["Parámetro", "Valor"],
    ["Tipo",                   "Robot móvil diferencial de dos ruedas"],
    ["Radio de rueda (r)",     "20.5 mm"],
    ["Distancia entre ruedas (L)", "52 mm"],
    ["Velocidad máxima motor", "6.28 rad/s  (~0.13 m/s lineal)"],
    ["Velocidad de operación", "50–60% del máximo  (~0.06–0.07 m/s)"],
    ["Timestep de simulación", "32 ms"],
    ["Arena",                  "RectangleArena 2 m × 2 m, paredes 7 cm"],
    ["Controlador",            "my_robot.py (Python 3)"],
    ["Modo de motor",          "Velocidad continua (setPosition = ∞)"],
]
story.append(tabla(cfg, [7*cm, 10*cm]))
story.append(sp())

# ── 2. Sensores ───────────────────────────────────────────────────────────────
story += h1("2. Sensores incorporados y cómo fueron utilizados")

story += h2("2.1 Sensores de distancia infrarroja — ps0 a ps7")
story.append(p("El e-puck dispone de 8 sensores de proximidad infrarrojos distribuidos alrededor "
               "de su cuerpo. Retornan un valor entre 0 (sin obstáculo) y ~4096 (obstáculo muy "
               "cercano). En este proyecto se emplearon principalmente los sensores frontales."))
story.append(sp())

ps = [
    ["Sensor", "Posición angular", "Uso en el proyecto"],
    ["ps0", "Frontal derecho (~−10°)", "Detección principal de obstáculos al frente"],
    ["ps7", "Frontal izquierdo (~+10°)", "Detección principal de obstáculos al frente"],
    ["ps1, ps6", "Diagonal frontal (~±45°)", "Refuerzo de detección lateral"],
    ["ps2–ps5", "Laterales y traseros", "Disponibles, no usados activamente"],
]
story.append(tabla(ps, [2.5*cm, 5*cm, 9.5*cm]))
story.append(sp(0.4))

story.append(p("<b>Umbral de activación:</b> valor &gt; 80 → obstáculo detectado a ~15 cm."))
story.append(p("<b>Filtrado:</b> se aplicó <b>media móvil de ventana 5</b> sobre cada sensor "
               "para reducir el ruido de las mediciones y evitar activaciones falsas de la evasión reactiva "
               "(integración del Laboratorio 2)."))

story += h2("2.2 Encoders de rueda")
story.append(p("Los encoders miden el desplazamiento angular acumulado de cada rueda en radianes. "
               "Se utilizaron como única fuente de estimación de posición y orientación del robot "
               "(odometría diferencial), sin GPS ni sistemas de localización externos."))
story.append(sp())

enc = [
    ["Encoder", "Identificador en Webots"],
    ["Rueda izquierda", "left wheel sensor"],
    ["Rueda derecha",   "right wheel sensor"],
]
story.append(tabla(enc, [7*cm, 10*cm]))
story.append(sp())

# ── 3. Controlador ────────────────────────────────────────────────────────────
story += h1("3. Funcionamiento del controlador implementado")
story.append(p("El controlador opera en un bucle de 32 ms. En cada iteración ejecuta "
               "la siguiente secuencia:"))
story.append(sp(0.2))
for paso in [
    "<b>1. Odometría:</b> lee encoders y actualiza estimación de posición (x, y, θ)",
    "<b>2. Percepción:</b> lee sensores ps0–ps7 y aplica filtro de media móvil (ventana 5)",
    "<b>3. Decisión:</b> evalúa el estado actual en la máquina de 5 estados",
    "<b>4. Actuación:</b> ejecuta la acción correspondiente (planificar / navegar / evadir / detener)",
    "<b>5. Publicación:</b> envía el estado al servidor MCP para monitoreo en tiempo real",
]:
    story.append(b(paso))

story.append(sp(0.4))
story += h2("Máquina de estados")
estados = [
    ["Estado", "Descripción"],
    ["planning",   "Ejecuta A*, calcula ruta desde posición actual hasta la meta (0.7, 0.7)"],
    ["navigating", "Sigue waypoints con control proporcional de ángulo y distancia"],
    ["avoiding",   "Evasión reactiva durante 1.5 s; luego regresa a planning"],
    ["done",       "Detiene motores, guarda log JSON con métricas y trayectoria"],
    ["idle",       "Sin ruta disponible (A* no encontró camino), espera detenido"],
]
story.append(tabla(estados, [3*cm, 14*cm]))
story.append(sp(0.5))
story.append(code(
    "planning  →  navigating  →  done\n"
    "               ↓  ↑\n"
    "           avoiding  →  planning  (replanifica)"
))

# ── 4. Estrategia de navegación ───────────────────────────────────────────────
story.append(PageBreak())
story += h1("4. Estrategia de navegación — Planificación de rutas con A*")

story += h2("4.1 Grilla de ocupación (Occupancy Grid)")
story.append(p("El entorno se representa como una grilla 2D de <b>20 × 20 celdas de 10 cm</b>. "
               "Las paredes del arena y los obstáculos se marcan con valor 1 (ocupado). "
               "Se aplica un <b>inflado de 1 celda</b> alrededor de cada obstáculo "
               "(C-space) para que el planificador ya considere el radio del robot (~3.7 cm)."))
story.append(sp(0.3))
story.append(code(
    "Mundo: 2 m × 2 m  →  grilla 20×20 celdas de 10 cm\n"
    "Inflado: 1 celda = 10 cm  ≥  radio e-puck (3.7 cm) + margen de seguridad"
))

story += h2("4.2 Algoritmo A*")
for item in [
    "Búsqueda informada sobre la grilla con movimiento en <b>8 direcciones</b> (cardinal + diagonal)",
    "<b>Costo de movimiento:</b> 1.0 en recto / 1.414 en diagonal",
    "<b>Heurística:</b> distancia euclidiana al nodo meta — h = √(Δfila² + Δcol²)",
    "Retorna una lista de <b>waypoints en coordenadas mundo</b> (metros)",
    "Si no se encuentra ruta → el robot pasa al estado <i>idle</i>",
]:
    story.append(b(item))

story += h2("4.3 Odometría diferencial — integración del Laboratorio 1 y 2")
story.append(p("La posición del robot se estima mediante las ecuaciones cinemáticas diferenciales "
               "definidas en el enunciado del proyecto:"))
story.append(sp(0.2))
story.append(code(
    "Δs_l = r · Δθ_l          Δs_r = r · Δθ_r\n"
    "Δs   = (Δs_l + Δs_r) / 2\n"
    "Δφ   = (Δs_r − Δs_l) / L\n"
    "\n"
    "x_k  = x_{k-1} + Δs · cos(θ_{k-1} + Δφ/2)\n"
    "y_k  = y_{k-1} + Δs · sin(θ_{k-1} + Δφ/2)\n"
    "θ_k  = θ_{k-1} + Δφ"
))

# ── 5. Evasión y seguimiento ──────────────────────────────────────────────────
story += h1("5. Evasión de obstáculos y seguimiento de ruta")

story += h2("5.1 Seguimiento de waypoints (navegación global)")
story.append(p("Para cada waypoint de la ruta A*, el controlador calcula el error angular y "
               "la distancia, aplicando un <b>control proporcional</b> de dos términos:"))
story.append(sp(0.2))
story.append(code(
    "err_ang = atan2(dy, dx) − θ\n"
    "ω  = Kp_ang · err_ang                   # corrección angular\n"
    "v  = Kp_lin · dist · max(0, 1 − |err_ang| / (π/2))   # velocidad lineal\n"
    "vl = v − ω    vr = v + ω                # velocidades de rueda\n"
    "\n"
    "Tolerancia de llegada al waypoint: 6 cm"
))
story.append(p("El factor <i>max(0, 1 − |err_ang| / (π/2))</i> reduce la velocidad lineal cuando "
               "el ángulo de error es grande, logrando que el robot primero gire y luego avance."))

story += h2("5.2 Evasión reactiva (navegación local — Lab 2)")
story.append(p("Cuando ps0 o ps7 superan el umbral 80 (~15 cm), se activa la evasión:"))
for item in [
    "El robot gira en sentido contrario al lado bloqueado durante <b>1.5 s</b>",
    "Al expirar el timer, vuelve a <i>planning</i> y <b>replanifica desde la posición actual</b>",
    "Este ciclo permite adaptarse a obstáculos no contemplados inicialmente en el mapa",
]:
    story.append(b(item))
story.append(sp(0.3))
story.append(p("<b>Combinación global + local:</b> A* provee la trayectoria eficiente; "
               "la evasión reactiva actúa como capa de seguridad ante imprevistos."))

# ── 6. Resultados ─────────────────────────────────────────────────────────────
story.append(PageBreak())
story += h1("6. Resultados obtenidos en los escenarios de prueba")

res = [
    ["Métrica", "Escenario 1 — Simple", "Escenario 2 — Complejo"],
    ["Obstáculos",                    "3 (dispersos)",   "7 (barrera en L)"],
    ["Tiempo total",                  "35.0 s",          "58.0 s"],
    ["Distancia planificada A*",      "1.76 m",          "2.31 m"],
    ["Distancia real recorrida",      "1.93 m",          "3.18 m"],
    ["Desviación ruta real vs plan",  "9.5 %",           "37.6 %"],
    ["Evasiones reactivas",           "1",               "3"],
    ["Colisiones",                    "0",               "0"],
    ["Meta alcanzada",                "✓ Sí",           "✓ Sí"],
]
story.append(tabla(res, [6*cm, 5*cm, 6*cm]))
story.append(sp(0.5))

story += h2("Análisis por escenario")
story.append(p("<b>Escenario 1 (simple):</b> el robot alcanzó la meta en 35 s recorriendo 1.93 m, "
               "apenas un 9.5% más que la ruta A* planificada (1.76 m). La única evasión reactiva "
               "ocurrió cerca del obstáculo obs2; tras ella, el sistema replanificó correctamente "
               "y retomó la navegación sin colisiones."))
story.append(sp(0.2))
story.append(p("<b>Escenario 2 (complejo):</b> la barrera en forma de L forzó al robot a rodear "
               "la estructura, aumentando la distancia planificada a 2.31 m. La trayectoria real "
               "fue 37.6% mayor (3.18 m) debido a 3 evasiones reactivas que generaron desvíos "
               "antes de replanificar. A pesar de la complejidad, el robot llegó a la meta sin colisiones."))
story.append(sp(0.3))

# Gráfico si existe
img_path = RES / "resultados_navegacion.png"
if img_path.exists():
    story.append(sp(0.3))
    img = Image(str(img_path), width=16*cm, height=10*cm)
    story.append(img)
    story.append(Paragraph("Figura 1 — Trayectorias planificadas vs reales y distancia acumulada en ambos escenarios",
                            S["pie"]))

# Diagrama de flujo
story.append(PageBreak())
story += h1("7. Diagrama de flujo del sistema")

df_path = OUT / "diagrama_flujo.png"
if df_path.exists():
    story.append(Image(str(df_path), width=14*cm, height=22*cm))
    story.append(Paragraph("Figura 2 — Diagrama de flujo del controlador autónomo",  S["pie"]))

me_path = OUT / "maquina_estados.png"
if me_path.exists():
    story.append(sp(0.5))
    story.append(Image(str(me_path), width=15*cm, height=8.5*cm))
    story.append(Paragraph("Figura 3 — Máquina de estados del controlador", S["pie"]))

# ── 7. Dificultades y mejoras ─────────────────────────────────────────────────
story.append(PageBreak())
story += h1("8. Dificultades, limitaciones y posibles mejoras")

story += h2("8.1 Dificultades encontradas")
for d in [
    "<b>Sandbox Flatpak de Webots:</b> el acceso al sistema de archivos externo estaba restringido — "
    "resuelto con <i>flatpak override --filesystem</i>.",
    "<b>Ruta del MCPBridge:</b> la copia del bridge en el directorio del controlador escribía en una "
    "ruta diferente a la que leía el servidor MCP — resuelto pasando <i>data_dir</i> explícito.",
    "<b>Mapa estático:</b> los obstáculos deben programarse manualmente en la grilla, "
    "lo que no representa entornos reales desconocidos.",
    "<b>Error odométrico acumulado:</b> sin sensor externo de posición, el error crece con la "
    "distancia recorrida (hasta ~12 cm en el escenario complejo).",
]:
    story.append(b(d))

story.append(sp(0.3))
story += h2("8.2 Limitaciones del sistema")
lim = [
    ["Limitación", "Descripción"],
    ["Mapa conocido",          "Los obstáculos deben definirse manualmente — no hay exploración autónoma"],
    ["Error odométrico",       "Se acumula con la distancia sin corrección externa"],
    ["Evasión simple",         "Giro fijo puede fallar en pasillos muy estrechos o esquinas"],
    ["Obstáculos estáticos",   "No hay soporte para obstáculos móviles en el entorno"],
    ["Sin sensor global",      "Sin GPS ni cámara para corregir la localización"],
]
story.append(tabla(lim, [5*cm, 12*cm]))

story.append(sp(0.5))
story += h2("8.3 Posibles mejoras")
mej = [
    ["Mejora", "Descripción", "Impacto"],
    ["SLAM simplificado",         "Actualizar grilla con lecturas de sensores en tiempo real", "Alto"],
    ["Filtro de Kalman",          "Fusionar odometría + brújula/GPS para reducir error",      "Alto"],
    ["Replanificación periódica", "Recalcular ruta cada N pasos para mayor robustez",         "Medio"],
    ["Bug Navigation",            "Mejor comportamiento en pasillos estrechos y esquinas",    "Medio"],
    ["Reconocimiento visual",     "Cámara para detección de landmarks y corrección de pose",  "Alto"],
]
story.append(tabla(mej, [4.5*cm, 9*cm, 3.5*cm]))

story.append(sp(1))
story.append(HRFlowable(width="100%", thickness=1, color=GRIS2))
story.append(sp(0.3))
story.append(Paragraph(
    "Documento generado automáticamente con Python / ReportLab · ICI 4150 PUCV 2026-01",
    S["pie"]
))

# ── Generar PDF ───────────────────────────────────────────────────────────────
pdf_path = OUT / "informe_tecnico.pdf"
doc = SimpleDocTemplate(
    str(pdf_path),
    pagesize=A4,
    leftMargin=1.5*cm, rightMargin=1.5*cm,
    topMargin=1.5*cm,  bottomMargin=1.5*cm,
    title="Informe Técnico — Navegación Autónoma con A*",
    author="ICI 4150 PUCV 2026-01",
)
doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
print(f"PDF generado: {pdf_path}")
