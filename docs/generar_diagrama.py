#!/usr/bin/env python3
"""
Genera el diagrama de flujo del sistema de navegación autónoma como PNG.
Uso: python3 generar_diagrama.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path

OUT = Path(__file__).parent

# ── Colores ───────────────────────────────────────────────────────────────────
C = {
    "init":   "#2ecc71",   # verde
    "proc":   "#3498db",   # azul
    "dec":    "#e67e22",   # naranja
    "done":   "#e74c3c",   # rojo
    "state":  "#9b59b6",   # morado
    "edge":   "#2c3e50",
    "text":   "white",
}


def box(ax, x, y, w, h, text, color, shape="rect", fontsize=8.5):
    if shape == "diamond":
        dx, dy = w/2, h/2
        pts = [(x, y+dy), (x+dx, y), (x, y-dy), (x-dx, y)]
        poly = plt.Polygon(pts, closed=True, facecolor=color,
                           edgecolor="white", lw=1.5, zorder=3)
        ax.add_patch(poly)
    elif shape == "oval":
        ell = mpatches.Ellipse((x, y), w, h, facecolor=color,
                               edgecolor="white", lw=1.5, zorder=3)
        ax.add_patch(ell)
    else:
        rect = FancyBboxPatch((x-w/2, y-h/2), w, h,
                              boxstyle="round,pad=0.03",
                              facecolor=color, edgecolor="white",
                              lw=1.5, zorder=3)
        ax.add_patch(rect)
    ax.text(x, y, text, ha="center", va="center",
            fontsize=fontsize, color=C["text"],
            fontweight="bold", zorder=4,
            wrap=True, multialignment="center")


def arr(ax, x1, y1, x2, y2, label="", color="#2c3e50"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color,
                                lw=1.4, mutation_scale=14),
                zorder=2)
    if label:
        mx, my = (x1+x2)/2, (y1+y2)/2
        ax.text(mx+0.15, my, label, fontsize=7.5, color=color,
                fontstyle="italic", zorder=5)


# ════════════════════════════════════════════════════════════════════════════
# FIGURA 1 – Diagrama de flujo principal
# ════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(11, 18))
ax.set_xlim(-1, 9)
ax.set_ylim(-1, 21)
ax.axis("off")
fig.patch.set_facecolor("#1a1a2e")
ax.set_facecolor("#1a1a2e")

title = "Diagrama de Flujo – Navegación Autónoma con A*\nICI 4150 · Robótica y Sistemas Autónomos 2026-01"
ax.text(4, 20.3, title, ha="center", va="center", fontsize=11,
        color="white", fontweight="bold")

W, H = 3.6, 0.7   # ancho y alto de cajas proceso
D     = 2.0        # ancho diamante

nodes = [
    # (x,   y,    w,   h,   texto,                                  color,      shape)
    (4,  19.5, 3.0, 0.6, "INICIO",                                  C["init"],  "oval"),
    (4,  18.3, W,   H,   "Inicializar robot\nMotores · Encoders · Sensores ps0–ps7", C["proc"], "rect"),
    (4,  17.0, W,   H,   "Construir grilla 20×20\nMarcar paredes + obstáculos\nInflar 1 celda (C-space)", C["proc"], "rect"),
    (4,  15.7, D,   0.8, "Paso de\nsimulación?",                    C["dec"],   "diamond"),
    (4,  14.5, W,   H,   "Actualizar odometría\nΔs_l=rΔθ_l  Δs_r=rΔθ_r\nΔs=(Δs_l+Δs_r)/2  Δφ=(Δs_r-Δs_l)/L\nx+=Δs·cos(θ+Δφ/2) | y+=Δs·sin(θ+Δφ/2)", C["proc"], "rect"),
    (4,  13.2, W,   H,   "Filtrar sensores ps0–ps7\nMedia móvil ventana 5",    C["proc"], "rect"),
    (4,  12.0, D,   0.8, "Estado\nactual?",                          C["state"], "diamond"),
]

for (x, y, w, h, txt, col, shp) in nodes:
    box(ax, x, y, w, h, txt, col, shp)

# Flechas columna central
arr(ax, 4, 19.2, 4, 18.65)
arr(ax, 4, 17.95, 4, 17.35)
arr(ax, 4, 16.65, 4, 16.1)
arr(ax, 4, 15.3,  4, 14.85)
arr(ax, 4, 14.15, 4, 13.55)
arr(ax, 4, 12.85, 4, 12.4)

# FIN si simulación termina
box(ax, 7.5, 15.7, 1.6, 0.6, "FIN", C["done"], "oval")
arr(ax, 5.0, 15.7, 6.7, 15.7, "termina")

# Ramas de estados
# -- PLANNING --
box(ax, 1,  10.5, 2.8, H, "Ejecutar A*\nposición → meta (0.7, 0.7)", C["proc"])
box(ax, 1,   9.2, 2.8, H, "¿Ruta\nencontrada?", C["dec"], "diamond")
box(ax, 1,   7.9, 2.8, H, "Estado: navigating", C["state"])
box(ax, 1,   7.1, 2.8, 0.5, "Estado: idle\nDetener motores", C["done"])

arr(ax, 2.2, 12.0, 1.0, 10.85, "planning")
arr(ax, 1,   10.15, 1,   9.6)
arr(ax, 1,    8.88, 1,   8.25)
arr(ax, 1,    7.65, 1,   7.35, "Sí")
arr(ax, 2.2,  9.2,  2.2,  7.9,   "No")   # diagonal a idle - fix
ax.annotate("", xy=(1.4, 7.1), xytext=(2.2, 9.2),
            arrowprops=dict(arrowstyle="-|>", color=C["edge"], lw=1.4), zorder=2)
ax.text(2.35, 8.1, "No", fontsize=7.5, color=C["edge"], fontstyle="italic")

# -- NAVIGATING --
box(ax, 4,  10.5, D,   0.8, "¿Obstáculo\nal frente?",               C["dec"],   "diamond")
box(ax, 4,   9.2, W,   H,   "Control proporcional\nω=Kp_ang·err_ang  v=Kp_lin·dist\nvl=v-ω  vr=v+ω", C["proc"])
box(ax, 4,   7.9, D,   0.7, "¿dist al\nwaypoint < 6cm?",            C["dec"],   "diamond")
box(ax, 4,   6.7, D,   0.7, "¿Último\nwaypoint?",                    C["dec"],   "diamond")
box(ax, 4,   5.6, W,   0.6, "wp_idx++",                              C["proc"])
box(ax, 6.5, 6.7, 2.4, 0.6, "Estado: done\nDetener · Guardar log",  C["done"])

arr(ax, 4, 11.6, 4, 10.9, "navigating")
arr(ax, 4, 10.1, 4,  9.6, "No")
arr(ax, 4,  8.87, 4,  8.25)
arr(ax, 4,  7.55, 4,  7.05, "Sí")
arr(ax, 4,  6.35, 4,  5.9,  "No")
arr(ax, 5.0, 6.7, 5.7, 6.7, "Sí")

# Obstáculo detectado → avoiding
box(ax, 6.5, 10.5, 2.4, 0.6, "Estado: avoiding\nTimer 1.5 s",       C["done"])
arr(ax, 5.0, 10.5, 5.8, 10.5, "Sí")

# -- AVOIDING --
box(ax, 7,   8.8, 2.2, H,   "Evasión reactiva\nGirar lado libre",    C["proc"])
box(ax, 7,   7.8, 2.2, 0.7, "¿Timer\n== 0?",                         C["dec"],   "diamond")
box(ax, 7,   6.8, 2.2, 0.6, "Estado: planning\nReplanificar",         C["state"])

arr(ax, 6.5, 10.2, 7,  9.15, "avoiding")
arr(ax, 7,   8.47, 7,  8.15)
arr(ax, 7,   7.45, 7,  7.1,  "Sí")
# No → loop
ax.annotate("", xy=(8.5, 7.8), xytext=(8.1, 7.8),
            arrowprops=dict(arrowstyle="-|>", color=C["edge"], lw=1.4), zorder=2)
ax.text(8.15, 7.6, "No", fontsize=7.5, color=C["edge"], fontstyle="italic")

# Loop back arrow (wp++ → volver al paso)
ax.annotate("", xy=(4, 5.0), xytext=(4, 5.3),
            arrowprops=dict(arrowstyle="-|>", color="#95a5a6", lw=1.2), zorder=2)

# Flecha loop principal (vuelve al paso de simulación)
ax.annotate("", xy=(5.0, 15.7), xytext=(8.8, 15.7),
            arrowprops=dict(arrowstyle="-", color="#95a5a6", lw=1.0,
                            connectionstyle="arc3,rad=0"), zorder=1)

# Publicar MCP
box(ax, 4, 4.3, W, 0.6, "Publicar estado al MCP\n(pose, modo, sensores, métricas)", C["proc"])
arr(ax, 4, 5.0, 4, 4.6)

# leyenda
leyenda = [
    mpatches.Patch(color=C["init"],  label="Inicio/Fin"),
    mpatches.Patch(color=C["proc"],  label="Proceso"),
    mpatches.Patch(color=C["dec"],   label="Decisión"),
    mpatches.Patch(color=C["state"], label="Estado"),
    mpatches.Patch(color=C["done"],  label="Acción crítica"),
]
ax.legend(handles=leyenda, loc="lower left", fontsize=8,
          facecolor="#2c3e50", edgecolor="white",
          labelcolor="white", framealpha=0.9)

plt.tight_layout(pad=0.5)
out1 = OUT / "diagrama_flujo.png"
plt.savefig(out1, dpi=150, bbox_inches="tight", facecolor="#1a1a2e")
plt.close()
print(f"Guardado: {out1}")


# ════════════════════════════════════════════════════════════════════════════
# FIGURA 2 – Máquina de estados
# ════════════════════════════════════════════════════════════════════════════
fig2, ax2 = plt.subplots(figsize=(10, 6))
ax2.set_xlim(0, 10)
ax2.set_ylim(0, 6)
ax2.axis("off")
fig2.patch.set_facecolor("#1a1a2e")
ax2.set_facecolor("#1a1a2e")
ax2.set_title("Máquina de Estados – Controlador Autónomo",
              color="white", fontsize=12, fontweight="bold", pad=10)

estados = {
    "planning":   (2,   3.5, C["state"]),
    "navigating": (5,   4.5, C["proc"]),
    "avoiding":   (5,   2.5, C["done"]),
    "done":       (8,   4.5, C["init"]),
    "idle":       (8,   2.5, "#7f8c8d"),
}

for name, (x, y, col) in estados.items():
    box(ax2, x, y, 2.2, 0.8, name, col)

# Inicio
box(ax2, 2, 5.2, 1.2, 0.5, "INICIO", C["init"], "oval", fontsize=9)
arr(ax2, 2, 4.95, 2, 3.9)

# planning → navigating
arr(ax2, 3.1, 3.7, 3.9, 4.3, "ruta OK")
# planning → idle
arr(ax2, 3.1, 3.3, 7.0, 2.5, "sin ruta")
# navigating → avoiding
arr(ax2, 5, 4.1, 5, 2.9, "obstáculo")
# navigating → done
arr(ax2, 6.1, 4.5, 6.9, 4.5, "meta OK")
# avoiding → planning
ax2.annotate("", xy=(3.1, 3.5), xytext=(3.9, 2.5),
             arrowprops=dict(arrowstyle="-|>", color=C["edge"],
                             lw=1.4, connectionstyle="arc3,rad=0.3"), zorder=2)
ax2.text(2.8, 2.8, "replanifica\n(timer=0)", fontsize=7.5, color="white",
         ha="center", fontstyle="italic")

# done → FIN
box(ax2, 8, 5.2, 1.2, 0.5, "FIN", C["done"], "oval", fontsize=9)
arr(ax2, 8, 4.9, 8, 5.0)

plt.tight_layout()
out2 = OUT / "maquina_estados.png"
plt.savefig(out2, dpi=150, bbox_inches="tight", facecolor="#1a1a2e")
plt.close()
print(f"Guardado: {out2}")
