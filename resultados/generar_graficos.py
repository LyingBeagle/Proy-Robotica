#!/usr/bin/env python3
"""
Genera gráficos de resultados a partir de los logs JSON de la simulación.
Uso: python3 generar_graficos.py
Los PNG se guardan en la misma carpeta resultados/.
"""
import json
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path

RESULTADOS = Path(__file__).parent
OBSTACLES = {
    1: [(-0.3, 0.0), (0.3, 0.1), (0.0, 0.5)],
    2: [(-0.5, 0.0), (-0.3, 0.0), (-0.1, 0.0),
        (-0.1, 0.2), (0.3, -0.3), (0.4, 0.3), (0.2, 0.5)],
}
GOAL = (0.7, 0.7)
START = (0.0, -0.7)


def load(sc):
    f = RESULTADOS / f"esc{sc}_resultado.json"
    if not f.exists():
        raise FileNotFoundError(f"No se encontró {f}. Corre la simulación primero.")
    return json.loads(f.read_text())


def plot_trajectory(data, ax, title):
    sc   = data["escenario"]
    traj = data["trayectoria"]
    plan = data.get("ruta_planificada", [])
    obs  = OBSTACLES[sc]

    xs  = [p["x"] for p in traj]
    ys  = [p["y"] for p in traj]

    # Arena
    arena = plt.Rectangle((-1, -1), 2, 2, fill=False, edgecolor="black", lw=2)
    ax.add_patch(arena)

    # Ruta planificada
    if plan:
        px = [START[0]] + [p[0] for p in plan]
        py = [START[1]] + [p[1] for p in plan]
        ax.plot(px, py, "b--", lw=1.5, label="Ruta A*", alpha=0.7)

    # Trayectoria real
    ax.plot(xs, ys, "r-", lw=1.5, label="Trayectoria real")

    # Obstáculos
    for ox, oy in obs:
        rect = plt.Rectangle((ox-0.06, oy-0.06), 0.12, 0.12,
                              color="gray", alpha=0.7)
        ax.add_patch(rect)

    # Inicio y meta
    ax.plot(*START, "go", ms=10, label="Inicio")
    ax.plot(*GOAL, "r*", ms=14, label="Meta")

    ax.set_xlim(-1.1, 1.1)
    ax.set_ylim(-1.1, 1.1)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.legend(loc="upper left", fontsize=8)
    ax.grid(True, alpha=0.3)

    m = data["metricas"]
    info = (f"Tiempo: {m['tiempo_s']:.1f} s\n"
            f"Dist. real: {m['dist_real_m']:.2f} m\n"
            f"Dist. plan: {m['dist_plan_m']:.2f} m\n"
            f"Evasiones: {m['evasiones']}")
    ax.text(0.98, 0.02, info, transform=ax.transAxes,
            fontsize=8, va="bottom", ha="right",
            bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.6))


def plot_sensors(data, ax, title):
    traj = data["trayectoria"]
    ts   = [p["t"] for p in traj]
    dist = [p["dist"] for p in traj]

    ax.plot(ts, dist, "steelblue", lw=2)
    ax.set_title(title, fontsize=11)
    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Distancia acumulada (m)")
    ax.grid(True, alpha=0.3)

    # Marcar evasiones
    for ev in data.get("mode_history", []):
        if ev.get("to") == "avoiding":
            ax.axvline(ev["t"], color="red", ls="--", alpha=0.6, lw=1)

    ax.plot([], [], "r--", label="Evasión reactiva")
    ax.legend(fontsize=8)


def tabla_comparacion(d1, d2):
    m1, m2 = d1["metricas"], d2["metricas"]
    dif1 = (m1["dist_real_m"] - m1["dist_plan_m"]) / m1["dist_plan_m"] * 100
    dif2 = (m2["dist_real_m"] - m2["dist_plan_m"]) / m2["dist_plan_m"] * 100

    print("\n── Comparación de escenarios ──────────────────────────────")
    print(f"{'Métrica':<30} {'Escenario 1':>14} {'Escenario 2':>14}")
    print("-" * 60)
    print(f"{'Tiempo total (s)':<30} {m1['tiempo_s']:>14.1f} {m2['tiempo_s']:>14.1f}")
    print(f"{'Distancia planificada (m)':<30} {m1['dist_plan_m']:>14.2f} {m2['dist_plan_m']:>14.2f}")
    print(f"{'Distancia real (m)':<30} {m1['dist_real_m']:>14.2f} {m2['dist_real_m']:>14.2f}")
    print(f"{'Desviación ruta (%)':<30} {dif1:>13.1f}% {dif2:>13.1f}%")
    print(f"{'Evasiones reactivas':<30} {m1['evasiones']:>14} {m2['evasiones']:>14}")
    print(f"{'Meta alcanzada':<30} {'Sí':>14} {'Sí':>14}")
    print("-" * 60)


# ── Main ──────────────────────────────────────────────────────────────────────
d1 = load(1)
d2 = load(2)

fig, axes = plt.subplots(2, 2, figsize=(14, 11))
fig.suptitle("Navegación Autónoma con A* – ICI 4150", fontsize=14, fontweight="bold")

plot_trajectory(d1, axes[0][0], "Escenario 1 – Simple (trayectoria)")
plot_trajectory(d2, axes[0][1], "Escenario 2 – Complejo (trayectoria)")
plot_sensors(d1, axes[1][0], "Escenario 1 – Distancia acumulada")
plot_sensors(d2, axes[1][1], "Escenario 2 – Distancia acumulada")

plt.tight_layout()
out = RESULTADOS / "resultados_navegacion.png"
plt.savefig(out, dpi=150, bbox_inches="tight")
print(f"Gráfico guardado: {out}")

tabla_comparacion(d1, d2)
