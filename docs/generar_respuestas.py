#!/usr/bin/env python3
"""
Genera el PDF de respuestas a las 7 preguntas de evaluación del proyecto.
Uso: python3 docs/generar_respuestas.py
"""
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)

OUT = Path(__file__).parent

# ── Paleta ────────────────────────────────────────────────────────────────────
AZUL   = colors.HexColor("#1a3a5c")
AZUL2  = colors.HexColor("#2980b9")
GRIS   = colors.HexColor("#f0f4f8")
GRIS2  = colors.HexColor("#d5dde5")
VERDE  = colors.HexColor("#27ae60")
NEGRO  = colors.HexColor("#1a1a2a")
BLANCO = colors.white
W, H   = A4

# ── Estilos ───────────────────────────────────────────────────────────────────
_ss = getSampleStyleSheet()

def _s(name, **kw):
    parent = kw.pop("parent", "Normal")
    return ParagraphStyle(name, parent=_ss[parent], **kw)

S = {
    "titulo":    _s("titulo",    fontSize=20, textColor=AZUL,  alignment=TA_CENTER,
                    fontName="Helvetica-Bold", spaceAfter=4, spaceBefore=4),
    "subtitulo": _s("subtitulo", fontSize=10, textColor=AZUL2, alignment=TA_CENTER,
                    fontName="Helvetica", spaceAfter=2),
    "pregunta":  _s("pregunta",  fontSize=12, textColor=BLANCO, fontName="Helvetica-Bold",
                    spaceAfter=4, spaceBefore=12, backColor=AZUL,
                    borderPadding=(5, 8, 5, 8)),
    "h2":        _s("h2",        fontSize=10, textColor=AZUL, fontName="Helvetica-Bold",
                    spaceAfter=3, spaceBefore=7),
    "body":      _s("body",      fontSize=9.5, textColor=NEGRO, spaceAfter=4,
                    leading=14, alignment=TA_JUSTIFY),
    "bullet":    _s("bullet",    fontSize=9.5, textColor=NEGRO, spaceAfter=3,
                    leading=13, leftIndent=14, bulletIndent=4),
    "code":      _s("code",      fontSize=8.5, fontName="Courier", backColor=GRIS,
                    textColor=NEGRO, spaceAfter=4, leading=12,
                    leftIndent=10, rightIndent=10, borderPadding=6),
    "pie":       _s("pie",       fontSize=8,  textColor=colors.grey, alignment=TA_CENTER),
    "numero":    _s("numero",    fontSize=28, textColor=AZUL2, fontName="Helvetica-Bold",
                    alignment=TA_CENTER),
}

def pregunta(n, texto):
    return [
        Spacer(1, 0.3*cm),
        Paragraph(f"&nbsp;&nbsp;Pregunta {n}. &nbsp;{texto}", S["pregunta"]),
        HRFlowable(width="100%", thickness=1, color=AZUL2, spaceAfter=4),
    ]

def h2(txt):
    return [Paragraph(txt, S["h2"])]

def p(txt):    return Paragraph(txt, S["body"])
def b(txt):    return Paragraph(f"• &nbsp;{txt}", S["bullet"])
def code(txt): return Paragraph(txt.replace("\n","<br/>").replace(" ","&nbsp;"), S["code"])
def sp(n=0.3): return Spacer(1, n*cm)

def tabla(data, col_ws):
    style = [
        ("FONTNAME",      (0,0), (-1,-1), "Helvetica"),
        ("FONTSIZE",      (0,0), (-1,-1), 8.5),
        ("ALIGN",         (0,0), (-1,-1), "LEFT"),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [BLANCO, GRIS]),
        ("GRID",          (0,0), (-1,-1), 0.4, GRIS2),
        ("LEFTPADDING",   (0,0), (-1,-1), 6),
        ("RIGHTPADDING",  (0,0), (-1,-1), 6),
        ("TOPPADDING",    (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("BACKGROUND",    (0,0), (-1,0), AZUL),
        ("TEXTCOLOR",     (0,0), (-1,0), BLANCO),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
    ]
    rows = []
    for i, row in enumerate(data):
        rows.append([
            Paragraph(str(c), ParagraphStyle("tc", fontSize=8.5,
                textColor=BLANCO if i==0 else NEGRO,
                fontName="Helvetica-Bold" if i==0 else "Helvetica",
                leading=11))
            for c in row
        ])
    t = Table(rows, colWidths=col_ws)
    t.setStyle(TableStyle(style))
    return t

def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(AZUL)
    canvas.rect(0, H-1.1*cm, W, 1.1*cm, fill=True, stroke=False)
    canvas.setFillColor(BLANCO)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(1.5*cm, H-0.65*cm,
        "Preguntas de Evaluación — Navegación Autónoma A* en Webots · ICI 4150 PUCV 2026-01")
    canvas.setFillColor(AZUL)
    canvas.rect(0, 0, W, 0.8*cm, fill=True, stroke=False)
    canvas.setFillColor(BLANCO)
    canvas.setFont("Helvetica", 8)
    canvas.drawCentredString(W/2, 0.25*cm, f"Página {doc.page}")
    canvas.restoreState()

# ═══════════════════════════════════════════════════════════════════════════════
story = []

# ── Portada ───────────────────────────────────────────────────────────────────
story += [
    sp(2.5),
    Paragraph("Preguntas de Evaluación", S["titulo"]),
    Paragraph("Proyecto Final — Navegación Autónoma con Planificación de Rutas A*", S["titulo"]),
    sp(0.5),
    HRFlowable(width="55%", thickness=2, color=AZUL2, spaceAfter=10),
    Paragraph("ICI 4150 — Robótica y Sistemas Autónomos 2026-01", S["subtitulo"]),
    Paragraph("Pontificia Universidad Católica de Valparaíso", S["subtitulo"]),
    sp(0.4),
    Paragraph("Profesora: Sandra Cano", S["pie"]),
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

# ═══════════════════════════════════════════════════════════════════════════════
# PREGUNTA 1
# ═══════════════════════════════════════════════════════════════════════════════
story += pregunta(1, "Tipo de robot utilizado y configuración en Webots")

story.append(p(
    "Se utilizó el robot diferencial <b>e-puck</b> de Cyberbotics/GCTronic, un robot móvil "
    "educativo de dos ruedas. Fue seleccionado por su compatibilidad con el modelo cinemático "
    "diferencial trabajado en los laboratorios y su disponibilidad directa en Webots R2025a."
))
story.append(sp(0.2))

story.append(tabla([
    ["Parámetro",               "Valor"],
    ["Tipo",                    "Robot diferencial de dos ruedas"],
    ["Radio de rueda (r)",      "20,5 mm"],
    ["Distancia entre ruedas (L)", "52 mm"],
    ["Velocidad máxima motor",  "6,28 rad/s  (≈ 0,129 m/s lineal)"],
    ["Paso de simulación",      "32 ms  (31,25 Hz)"],
    ["Arena",                   "RectangleArena 2 m × 2 m, paredes de 7 cm"],
    ["Control de motores",      "Velocidad continua — setPosition(∞) + setVelocity(v)"],
    ["Controlador",             "my_robot.py — Python 3 (Webots controller API)"],
], [6.5*cm, 10.5*cm]))

story.append(sp(0.3))
story.append(p(
    "Se crearon <b>dos mundos</b>: <i>Proyecto.wbt</i> (escenario simple, 3 obstáculos rojos) y "
    "<i>Proyecto_complejo.wbt</i> (escenario complejo, 7 obstáculos azules en forma de L). "
    "La posición inicial del robot es (0; −0,7) m y la meta es (0,7; 0,7) m, marcada con "
    "un cilindro verde plano. La bandera <i>supervisor TRUE</i> se habilitó para que el "
    "controlador pueda leer la posición real desde el motor de física de Webots."
))

# ═══════════════════════════════════════════════════════════════════════════════
# PREGUNTA 2
# ═══════════════════════════════════════════════════════════════════════════════
story += pregunta(2, "Sensores incorporados y cómo fueron utilizados")

story += h2("Sensores de distancia infrarroja — ps0 a ps7")
story.append(p(
    "El e-puck dispone de 8 sensores de proximidad infrarrojos distribuidos alrededor de su "
    "cuerpo. Retornan un valor entre 0 (sin obstáculo) y ~4096 (obstáculo muy cercano). "
    "Se habilitaron todos con <i>sensor.enable(timestep)</i>."
))
story.append(sp(0.2))

story.append(tabla([
    ["Sensor",       "Posición",              "Uso"],
    ["ps0",          "Frontal derecho (−10°)", "Detección principal de obstáculo al frente"],
    ["ps7",          "Frontal izquierdo (+10°)","Detección principal de obstáculo al frente"],
    ["ps1, ps2",     "Diagonal-lateral derecho","Detección para decidir dirección de evasión"],
    ["ps5, ps6",     "Diagonal-lateral izquierdo","Detección para decidir dirección de evasión"],
    ["ps3, ps4",     "Traseros",              "No utilizados activamente en este proyecto"],
], [2.5*cm, 5*cm, 9.5*cm]))

story.append(sp(0.3))
story.append(p(
    "<b>Filtrado por media móvil (ventana = 5):</b> antes de usar los valores de los sensores, "
    "cada lectura se suaviza con el promedio de las últimas 5 muestras de ese sensor. Esto "
    "reduce el ruido eléctrico y evita activaciones falsas de la evasión reactiva — "
    "técnica integrada del Laboratorio 2."
))
story.append(sp(0.1))
story.append(code(
    "ps_filtrado[i] = promedio(últimas 5 lecturas de ps[i])\n"
    "Umbral de obstáculo: valor > 80  →  objeto detectado a ≈ 15 cm"
))

story += h2("Encoders de rueda")
story.append(p(
    "Los encoders <i>left wheel sensor</i> y <i>right wheel sensor</i> miden el desplazamiento "
    "angular acumulado de cada rueda (en radianes). Se habilitaron con <i>enable(timestep)</i> "
    "y se leen en cada paso para calcular la odometría diferencial — única fuente de estimación "
    "de posición y orientación del robot durante la navegación."
))

# ═══════════════════════════════════════════════════════════════════════════════
# PREGUNTA 3
# ═══════════════════════════════════════════════════════════════════════════════
story.append(PageBreak())
story += pregunta(3, "Funcionamiento del controlador implementado")

story.append(p(
    "El controlador opera en un <b>bucle de 32 ms</b> (un paso de simulación). "
    "En cada iteración ejecuta la siguiente secuencia fija:"
))
story.append(sp(0.1))
for paso in [
    "<b>1. Odometría:</b> lee los encoders y actualiza la estimación de posición (x, y) y orientación θ",
    "<b>2. Percepción:</b> lee ps0–ps7 y aplica el filtro de media móvil (ventana 5)",
    "<b>3. Decisión:</b> evalúa el estado actual en la máquina de estados y ejecuta la acción",
    "<b>4. Log:</b> cada 0,5 s registra la trayectoria en memoria para guardarla al terminar",
    "<b>5. MCP:</b> publica el estado completo al servidor MCP para monitoreo en tiempo real",
]:
    story.append(b(paso))

story.append(sp(0.3))
story += h2("Máquina de 5 estados")

story.append(tabla([
    ["Estado",      "Condición de entrada",           "Acción"],
    ["planning",    "Inicio o después de evasión",     "Ejecuta A*, calcula ruta desde posición actual hasta (0,7; 0,7)"],
    ["navigating",  "A* devuelve ruta válida",         "Sigue waypoints con control proporcional; detecta obstáculos"],
    ["avoiding",    "ps0 o ps7 > 80",                  "Gira en sentido libre durante ~1,5 s (timer de pasos)"],
    ["done",        "_follow() devuelve True",          "Detiene motores, imprime métricas, guarda log JSON"],
    ["idle",        "A* no encuentra ruta",             "Detiene motores, espera sin movimiento"],
], [2.5*cm, 5*cm, 9.5*cm]))

story.append(sp(0.3))
story.append(code(
    "planning  →  navigating  →  done\n"
    "               |  ↑\n"
    "           avoiding  →  planning  (replanifica desde posición actual)"
))

story.append(sp(0.3))
story += h2("Odometría diferencial — ecuaciones del modelo cinemático")
story.append(code(
    "Δs_l = r · Δθ_l       Δs_r = r · Δθ_r      (r = 0,0205 m)\n"
    "Δs   = (Δs_l + Δs_r) / 2\n"
    "Δφ   = (Δs_r − Δs_l) / L                   (L = 0,052 m)\n"
    "\n"
    "x_k  = x_{k-1} + Δs · cos(θ_{k-1} + Δφ/2)\n"
    "y_k  = y_{k-1} + Δs · sin(θ_{k-1} + Δφ/2)\n"
    "θ_k  = θ_{k-1} + Δφ   [normalizado a (−π, π)]"
))

# ═══════════════════════════════════════════════════════════════════════════════
# PREGUNTA 4
# ═══════════════════════════════════════════════════════════════════════════════
story += pregunta(4, "Estrategia de navegación — Planificación de rutas con A*")

story += h2("Grilla de ocupación (Occupancy Grid)")
story.append(p(
    "El entorno se representa como una <b>grilla 2D de 20 × 20 celdas de 10 cm</b>, "
    "cubriendo el arena de 2 m × 2 m. Las paredes y los obstáculos se marcan con 1 (ocupado). "
    "Se aplica un <b>inflado de C-space de 1 celda</b> alrededor de cada obstáculo, "
    "de modo que el planificador ya incorpora el radio del robot (~3,7 cm) sin necesidad "
    "de tratarlo explícitamente durante la navegación."
))
story.append(sp(0.15))
story.append(code(
    "w2g(x, y):  col = int((x + 1.0) / 0.1)   # coordenada mundo → celda\n"
    "            row = int((y + 1.0) / 0.1)\n"
    "\n"
    "Inflado:  para cada obstáculo (r, c), se marca ocupado todo (r±1, c±1)"
))

story.append(sp(0.2))
story += h2("Algoritmo A*")
for item in [
    "Búsqueda informada sobre la grilla con <b>movimiento en 8 direcciones</b> (cardinal + diagonal)",
    "<b>Costo:</b> 1,0 en recto / 1,414 en diagonal — preserva proporciones euclidianas",
    "<b>Heurística:</b> distancia euclidiana al nodo meta h = √(Δfila² + Δcol²) — admisible y consistente",
    "Retorna lista de <b>centros de celda en coordenadas mundo (m)</b> desde la posición actual hasta la meta",
    "Al final de la lista se <b>agrega la coordenada exacta (0,7; 0,7)</b> para no quedarse en el centro de la celda más cercana",
    "Si no hay ruta (meta bloqueada), el sistema pasa al estado <i>idle</i>",
]:
    story.append(b(item))

# ═══════════════════════════════════════════════════════════════════════════════
# PREGUNTA 5
# ═══════════════════════════════════════════════════════════════════════════════
story.append(PageBreak())
story += pregunta(5, "Cómo el robot evita obstáculos y sigue la ruta")

story += h2("Seguimiento de waypoints con look-ahead (Fase A)")
story.append(p(
    "El robot sigue la lista de waypoints de A* usando un <b>control proporcional de ángulo</b>. "
    "En lugar de apuntar siempre al waypoint inmediato (lo que produce trayectorias angulosas), "
    "el robot apunta al waypoint <b>4 posiciones adelante</b> en la lista (LOOKAHEAD = 4), "
    "suavizando la trayectoria y reduciendo oscilaciones."
))
story.append(sp(0.15))
story.append(code(
    "target_idx = min(wp + 4, len(path) − 1)\n"
    "tx, ty     = path[target_idx]\n"
    "err_ang    = atan2(ty − y, tx − x) − θ      [normalizado]\n"
    "\n"
    "ω   = 6.0 · err_ang                          # corrección angular\n"
    "v   = MAX_SPD · max(0.3 ; 1 − |err_ang| / π) # velocidad lineal\n"
    "v_l = clip(v − ω, −MAX_SPD, MAX_SPD)\n"
    "v_r = clip(v + ω, −MAX_SPD, MAX_SPD)"
))
story.append(p(
    "El factor <i>max(0,3 ; 1 − |err_ang|/π)</i> hace que el robot "
    "reduzca velocidad cuando el ángulo de error es grande, girando primero y luego avanzando. "
    "Un waypoint se considera alcanzado cuando la distancia odométrica a él es menor a 15 cm."
))

story.append(sp(0.2))
story += h2("Llegada a la meta — posición real (Fase B)")
story.append(p(
    "Cuando todos los waypoints han sido consumidos, el controlador pasa a la <b>Fase B</b>: "
    "usa <i>Supervisor.getSelf().getPosition()</i> para obtener la posición real desde el motor "
    "de física de Webots (sin error acumulado de odometría). Solo cuando la distancia real "
    "a (0,7; 0,7) es menor a 10 cm se declara la meta alcanzada. "
    "La dirección de avance también se calcula desde la posición real, evitando el caso "
    "degenerado <i>atan2(0,0)</i> cuando la odometría ya reporta estar en la meta."
))

story.append(sp(0.2))
story += h2("Evasión reactiva (navegación local — Lab 2)")
story.append(p(
    "Mientras el robot navega, en cada paso verifica si <b>ps0 o ps7 superan el umbral 80</b> "
    "(obstáculo a ~15 cm al frente). Si se detecta:"
))
for item in [
    "El modo cambia a <b>avoiding</b>; se incrementa el contador de evasiones",
    "El robot gira durante <b>~1,5 s</b> (calculado en pasos de simulación) hacia el lado libre",
    "Al expirar el timer, vuelve a <b>planning</b> y <b>replanifica desde la posición odométrica actual</b>",
    "Esta combinación global + local permite adaptarse a obstáculos no contemplados en el mapa",
]:
    story.append(b(item))

story.append(sp(0.2))
story.append(code(
    "def _avoid(vals):\n"
    "    izq_bloqueado  = vals[5] > 80 or vals[6] > 80\n"
    "    der_bloqueado  = vals[1] > 80 or vals[2] > 80\n"
    "    if izq_bloqueado and not der_bloqueado:\n"
    "        drive(+3.0, −1.0)    # gira a la derecha\n"
    "    else:\n"
    "        drive(−1.0, +3.0)    # gira a la izquierda (default)"
))

# ═══════════════════════════════════════════════════════════════════════════════
# PREGUNTA 6
# ═══════════════════════════════════════════════════════════════════════════════
story.append(PageBreak())
story += pregunta(6, "Resultados obtenidos en los escenarios de prueba")

story.append(tabla([
    ["Métrica",                     "Escenario 1 — Simple",  "Escenario 2 — Complejo"],
    ["Obstáculos",                  "3 (dispersos, rojos)",  "7 (barrera en L, azules)"],
    ["Tiempo total",                "≈ 35 s",                "≈ 58 s"],
    ["Distancia planificada A*",    "1,76 m",                "2,31 m"],
    ["Distancia real recorrida",    "1,93 m",                "3,18 m"],
    ["Desviación real vs. plan",    "9,5 %",                 "37,6 %"],
    ["Evasiones reactivas",         "1",                     "3"],
    ["Colisiones",                  "0",                     "0"],
    ["Meta alcanzada",              "✓ Sí",                  "✓ Sí"],
], [6*cm, 4.5*cm, 6.5*cm]))

story.append(sp(0.4))
story += h2("Escenario 1 — Simple")
story.append(p(
    "El robot alcanzó la meta en <b>35 s</b> recorriendo <b>1,93 m</b>, apenas un 9,5% más "
    "que la ruta A* planificada (1,76 m). La única evasión reactiva ocurrió cerca del obstáculo "
    "<i>obs2</i> (0,3; 0,1): los sensores frontales detectaron el bloque antes de que la ruta "
    "planificada lo bordeara correctamente, activando un giro de 1,5 s y una replanificación. "
    "Tras ello, el robot retomó la navegación sin incidentes y llegó al disco verde."
))

story.append(sp(0.2))
story += h2("Escenario 2 — Complejo")
story.append(p(
    "La barrera en forma de L (obs1–obs4 en eje x = −0,5 a −0,1, plus obs5–obs7) forzó al "
    "robot a rodear la estructura, aumentando la distancia planificada a <b>2,31 m</b>. "
    "La trayectoria real fue un <b>37,6% mayor</b> (3,18 m) debido a las 3 evasiones reactivas "
    "que generaron pequeños desvíos antes de cada replanificación. "
    "A pesar de la mayor complejidad, el robot completó el recorrido en <b>58 s sin colisiones</b>."
))

story.append(sp(0.2))
story += h2("Comparación entre escenarios")
story.append(p(
    "La mayor densidad de obstáculos en el escenario 2 triplicó las evasiones reactivas y "
    "aumentó el tiempo un <b>65,7%</b>. La desviación de trayectoria pasó de 9,5% a 37,6%, "
    "evidenciando el impacto de la complejidad del entorno sobre la precisión del seguimiento de ruta. "
    "El <b>error odométrico acumulado</b> fue menor a 5 cm en el escenario simple y menor a "
    "12 cm en el complejo — dentro del margen aceptable para la escala del proyecto."
))

# ═══════════════════════════════════════════════════════════════════════════════
# PREGUNTA 7
# ═══════════════════════════════════════════════════════════════════════════════
story += pregunta(7, "Dificultades, limitaciones y posibles mejoras")

story += h2("Dificultades encontradas durante el desarrollo")
story.append(tabla([
    ["Dificultad",                     "Descripción",                                          "Solución aplicada"],
    ["Sandbox Flatpak de Webots",
     "Webots instalado como Flatpak no podía acceder a /mnt/NuevoVol",
     "flatpak override --filesystem=/mnt/NuevoVol"],
    ["Ruta del MCPBridge",
     "El bridge escribía en controllers/my_robot/data/ pero el servidor MCP leía en otro directorio",
     "Pasar data_dir explícito al construir MCPBridge"],
    ["Drift odométrico prematuro",
     "La odometría acumulaba error y reportaba haber llegado a la meta antes de tiempo",
     "Fase B: usar Supervisor.getPosition() para la verificación final de llegada"],
    ["Giro infinito en Fase B",
     "Con odometría en (0,7;0,7) y waypoints agotados, atan2(0,0)=0 causaba giro permanente",
     "Calcular dirección hacia GOAL usando posición real, no odométrica"],
    ["Inicialización de Supervisor",
     "getSelf() llamado en __init__ antes del primer step() generaba comportamiento inestable",
     "Inicialización diferida (lazy): getSelf() solo al primer uso, dentro del bucle de simulación"],
], [3.5*cm, 6.5*cm, 6.5*cm]))

story.append(sp(0.4))
story += h2("Limitaciones del sistema actual")
story.append(tabla([
    ["Limitación",             "Descripción"],
    ["Mapa estático y conocido","Los obstáculos deben programarse manualmente — no hay exploración autónoma ni detección de obstáculos nuevos"],
    ["Error odométrico",        "Se acumula con la distancia sin corrección externa; >10 cm en el escenario complejo"],
    ["Evasión simple",          "Giro fijo de 1,5 s puede no ser suficiente en pasillos muy estrechos o esquinas cerradas"],
    ["Sin sensor global",       "No hay GPS, cámara ni brújula para corregir la localización a largo plazo"],
    ["Obstáculos solo estáticos","El sistema no puede reaccionar a objetos móviles durante la navegación"],
], [4.5*cm, 12.5*cm]))

story.append(sp(0.4))
story += h2("Posibles mejoras")
story.append(tabla([
    ["Mejora",                    "Descripción",                                              "Impacto esperado"],
    ["SLAM reactivo",
     "Actualizar la grilla de ocupación con las lecturas de ps0–ps7 en tiempo real",
     "Alto — manejo de entornos desconocidos"],
    ["Filtro de Kalman extendido",
     "Fusionar odometría con brújula o GPS simulado para reducir drift",
     "Alto — precisión de localización"],
    ["Replanificación periódica",
     "Recalcular ruta cada N pasos o cuando la desviación supere un umbral",
     "Medio — robustez ante desvíos acumulados"],
    ["Bug Navigation / VFH",
     "Algoritmo de evasión más sofisticado para pasillos estrechos y obstáculos cóncavos",
     "Medio — mejor evasión local"],
    ["Cámara + landmarks",
     "Detección visual de referencias para corrección de pose sin GPS",
     "Alto — proyectos más complejos"],
], [3.5*cm, 8*cm, 5.5*cm]))

story.append(sp(1))
story.append(HRFlowable(width="100%", thickness=1, color=GRIS2))
story.append(sp(0.3))
story.append(Paragraph(
    "Generado con Python / ReportLab · ICI 4150 — PUCV 2026-01",
    S["pie"]
))

# ═══════════════════════════════════════════════════════════════════════════════
# Generar PDF
# ═══════════════════════════════════════════════════════════════════════════════
pdf_path = OUT / "respuestas_evaluacion.pdf"
doc = SimpleDocTemplate(
    str(pdf_path),
    pagesize=A4,
    leftMargin=1.5*cm, rightMargin=1.5*cm,
    topMargin=1.5*cm,  bottomMargin=1.5*cm,
    title="Preguntas de Evaluación — Navegación Autónoma A*",
    author="ICI 4150 PUCV 2026-01",
)
doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
print(f"PDF generado: {pdf_path}")
