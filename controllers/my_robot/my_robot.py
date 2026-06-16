"""
Navegación Autónoma con Planificación de Rutas A*
ICI 4150 – Robótica y Sistemas Autónomos 2026-01
"""
import math
import heapq
import json
from datetime import datetime
from pathlib import Path
from controller import Supervisor

# ─── Parámetros configurables ────────────────────────────────────────────────
SCENARIO   = 1            # 1 = simple  |  2 = complejo
GOAL       = (0.7, 0.7)   # meta en coordenadas mundo (m)
START      = (0.0, -0.7)  # posición inicial del robot (m)

# ─── E-puck ──────────────────────────────────────────────────────────────────
WHEEL_R    = 0.0205        # radio de rueda (m)
AXLE_L     = 0.052         # distancia entre ruedas (m)
MAX_SPD    = 6.28          # velocidad máxima motor (rad/s)

# ─── Grilla de ocupación ─────────────────────────────────────────────────────
WORLD_HALF = 1.0           # semilado del arena (m) → arena 2×2
CELL       = 0.1           # tamaño de celda (m)
N          = int(2 * WORLD_HALF / CELL)  # 20 × 20

# ─── Sensores ────────────────────────────────────────────────────────────────
PS_THR     = 80            # umbral de obstáculo en sensores ps (~15 cm)
FILT_WIN   = 5             # ventana de media móvil
LOOKAHEAD  = 4             # waypoints adelante a los que apunta el robot

# ─── Obstáculos por escenario (x, y en metros) ───────────────────────────────
# Deben coincidir con los Solid del archivo .wbt correspondiente
OBSTACLES = {
    1: [(-0.3, 0.0), (0.3, 0.1), (0.0, 0.5)],
    2: [(-0.5, 0.0), (-0.3, 0.0), (-0.1, 0.0),
        (-0.1, 0.2),  (0.3, -0.3), (0.4, 0.3), (0.2, 0.5)],
}

LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)


# ─── Utilidades de grilla ────────────────────────────────────────────────────

def w2g(x, y):
    """Convierte coordenadas mundo → (fila, col) de la grilla."""
    col = int((x + WORLD_HALF) / CELL)
    row = int((y + WORLD_HALF) / CELL)
    return (max(0, min(N-1, row)), max(0, min(N-1, col)))


def g2w(row, col):
    """Devuelve el centro de la celda en coordenadas mundo."""
    return (col * CELL - WORLD_HALF + CELL / 2,
            row * CELL - WORLD_HALF + CELL / 2)


def build_grid(scenario):
    """
    Construye la grilla de ocupación.
    Las paredes del arena y los obstáculos se marcan con 1.
    Se infla 1 celda alrededor de cada obstáculo (C-space).
    """
    grid = [[0]*N for _ in range(N)]

    # Paredes del arena (borde)
    for i in range(N):
        for j in range(N):
            if i == 0 or i == N-1 or j == 0 or j == N-1:
                grid[i][j] = 1

    # Obstáculos con inflado de 1 celda
    for ox, oy in OBSTACLES.get(scenario, []):
        r, c = w2g(ox, oy)
        for dr in range(-1, 2):
            for dc in range(-1, 2):
                nr, nc = r+dr, c+dc
                if 0 <= nr < N and 0 <= nc < N:
                    grid[nr][nc] = 1

    return grid


# ─── Algoritmo A* ────────────────────────────────────────────────────────────

def astar(grid, start_xy, goal_xy):
    """
    Planifica una ruta desde start_xy hasta goal_xy usando A*.
    Retorna lista de puntos (x, y) en coordenadas mundo, o [] si no hay ruta.
    """
    start = w2g(*start_xy)
    goal  = w2g(*goal_xy)

    def h(a, b):
        return math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2)

    open_set   = [(h(start, goal), 0.0, start)]
    came_from  = {}
    g_score    = {start: 0.0}

    while open_set:
        _, cost, cur = heapq.heappop(open_set)

        if cur == goal:
            path = []
            while cur in came_from:
                path.append(g2w(*cur))
                cur = came_from[cur]
            path.reverse()
            return path

        neighbors = [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]
        for dr, dc in neighbors:
            nb = (cur[0]+dr, cur[1]+dc)
            if not (0 <= nb[0] < N and 0 <= nb[1] < N):
                continue
            if grid[nb[0]][nb[1]] == 1:
                continue
            step = 1.414 if dr and dc else 1.0
            ng   = cost + step
            if ng < g_score.get(nb, float('inf')):
                g_score[nb]   = ng
                came_from[nb] = cur
                heapq.heappush(open_set, (ng + h(nb, goal), ng, nb))

    return []


# ─── Filtro de media móvil para sensores ─────────────────────────────────────

class MovingAverage:
    def __init__(self, n_sensors=8, window=FILT_WIN):
        self.win = window
        self.bufs = [[] for _ in range(n_sensors)]

    def update(self, raw):
        out = []
        for i, v in enumerate(raw):
            self.bufs[i].append(v)
            if len(self.bufs[i]) > self.win:
                self.bufs[i].pop(0)
            out.append(sum(self.bufs[i]) / len(self.bufs[i]))
        return out


# ─── Controlador principal ───────────────────────────────────────────────────

class AutonomousRobot:
    def __init__(self):
        self.robot      = Supervisor()
        self.robot_node = None          # se obtiene en primer uso, no en __init__
        self.ts         = int(self.robot.getBasicTimeStep())
        # Motores
        self.lm = self.robot.getDevice("left wheel motor")
        self.rm = self.robot.getDevice("right wheel motor")
        self.lm.setPosition(float('inf'))
        self.rm.setPosition(float('inf'))
        self._drive(0, 0)

        # Encoders de rueda (para odometría)
        self.enc_l = self.robot.getDevice("left wheel sensor")
        self.enc_r = self.robot.getDevice("right wheel sensor")
        self.enc_l.enable(self.ts)
        self.enc_r.enable(self.ts)

        # Sensores de distancia ps0–ps7
        self.ps  = [self.robot.getDevice(f"ps{i}") for i in range(8)]
        for s in self.ps:
            s.enable(self.ts)
        self.filt = MovingAverage()

        # Estado odométrico (ecuaciones del modelo cinemático diferencial)
        self.x, self.y, self.theta = START[0], START[1], 0.0
        self._el_prev = None
        self._er_prev = None

        # Planificación y navegación
        self.grid    = build_grid(SCENARIO)
        self.path    = []          # waypoints en coordenadas mundo
        self.wp      = 0           # índice del waypoint actual
        self.mode    = "planning"
        self.avoid_t = 0           # contador de pasos en evasión

        # Métricas
        self.t0         = None
        self.dist_real  = 0.0      # distancia odométrica recorrida
        self.dist_plan  = 0.0      # longitud de la ruta planificada
        self.near_miss  = 0        # veces que se activó evasión reactiva
        self.log        = []       # trayectoria registrada

    # ── Posición real (Supervisor API, inicialización diferida) ──────────────

    def _actual_pos(self):
        """
        Devuelve la posición (x, y) real desde el motor de física de Webots.
        getSelf() se llama la primera vez (después del primer step), no en __init__.
        En caso de error devuelve la estimación odométrica como fallback.
        """
        try:
            if self.robot_node is None:
                self.robot_node = self.robot.getSelf()
            p = self.robot_node.getPosition()
            return p[0], p[1]          # x_mundo, y_mundo (z es la altura)
        except Exception:
            return self.x, self.y      # fallback a odometría

    # ── Motores ──────────────────────────────────────────────────────────────

    def _drive(self, l, r):
        self.lm.setVelocity(l)
        self.rm.setVelocity(r)

    # ── Odometría (Lab 1 + Lab 2) ────────────────────────────────────────────

    def _update_odom(self):
        """
        Estimación de posición mediante encoders.
        Implementa las ecuaciones cinemáticas diferenciales del enunciado.
        """
        el = self.enc_l.getValue()
        er = self.enc_r.getValue()

        if self._el_prev is None:
            self._el_prev, self._er_prev = el, er
            return

        # Desplazamiento angular de cada rueda (rad → metros de arco)
        dsl = (el - self._el_prev) * WHEEL_R   # Δs_l = r · Δθ_l
        dsr = (er - self._er_prev) * WHEEL_R   # Δs_r = r · Δθ_r
        self._el_prev, self._er_prev = el, er

        ds   = (dsl + dsr) / 2.0               # Δs
        dphi = (dsr - dsl) / AXLE_L            # Δφ

        self.x     += ds * math.cos(self.theta + dphi / 2)
        self.y     += ds * math.sin(self.theta + dphi / 2)
        self.theta += dphi
        # Normalizar ángulo a [-π, π]
        self.theta  = math.atan2(math.sin(self.theta), math.cos(self.theta))

        self.dist_real += abs(ds)

    # ── Planificación A* ─────────────────────────────────────────────────────

    def _plan(self):
        self.path = astar(self.grid, (self.x, self.y), GOAL)
        self.wp   = 0
        if self.path:
            # Agregar la meta exacta como último punto (A* retorna centros de celda)
            self.path.append(GOAL)
            self.dist_plan = sum(
                math.sqrt((self.path[i][0]-self.path[i-1][0])**2 +
                          (self.path[i][1]-self.path[i-1][1])**2)
                for i in range(1, len(self.path))
            )
            print(f"[A*] Ruta: {len(self.path)} waypoints, "
                  f"longitud={self.dist_plan:.2f} m")
            return True
        print("[A*] No se encontró ruta")
        return False

    # ── Seguimiento de ruta (control proporcional) ───────────────────────────

    def _follow(self):
        """
        Controlador proporcional con look-ahead.

        Fase A – waypoints intermedios: usa odometría (como en Lab 1 y Lab 2).
        Fase B – llegada final (todos los waypoints consumidos): usa posición
                 real del motor de física (Supervisor) para:
                 1) evitar detección prematura por drift odométrico, y
                 2) calcular la dirección hacia GOAL desde la posición exacta
                    (evita el atan2(0,0) que ocurre cuando la odometría ya
                    dice que el robot está en la meta pero físicamente no).
        """
        # ── Avance de waypoints intermedios (odometría) ──────────────────────
        if self.wp < len(self.path):
            wx, wy = self.path[self.wp]
            if math.sqrt((wx-self.x)**2 + (wy-self.y)**2) < 0.15:
                self.wp += 1

        # ── Fase B: todos los waypoints consumidos ────────────────────────────
        if self.wp >= len(self.path):
            ax, ay = self._actual_pos()
            dist   = math.sqrt((GOAL[0]-ax)**2 + (GOAL[1]-ay)**2)
            if dist < 0.10:
                return True
            # Dirección hacia GOAL usando posición real (no odométrica)
            dx, dy = GOAL[0] - ax, GOAL[1] - ay
        else:
            # ── Fase A: apuntar al waypoint con look-ahead ────────────────────
            target_idx = min(self.wp + LOOKAHEAD, len(self.path) - 1)
            tx, ty     = self.path[target_idx]
            dx, dy     = tx - self.x, ty - self.y

        target  = math.atan2(dy, dx)
        err_ang = math.atan2(math.sin(target - self.theta),
                             math.cos(target - self.theta))

        Kp_ang = 6.0
        w      = Kp_ang * err_ang
        v      = MAX_SPD * max(0.3, 1.0 - abs(err_ang) / math.pi)

        lv     = max(-MAX_SPD, min(MAX_SPD, v - w))
        rv     = max(-MAX_SPD, min(MAX_SPD, v + w))
        self._drive(lv, rv)
        return False

    # ── Evasión reactiva (Lab 2) ──────────────────────────────────────────────

    def _avoid(self, vals):
        """
        Evasión simple basada en sensores: gira opuesto al lado con obstáculo.
        ps7 y ps0 = frente; ps6 = izquierda; ps1 = derecha.
        """
        left_blocked  = vals[5] > PS_THR or vals[6] > PS_THR
        right_blocked = vals[1] > PS_THR or vals[2] > PS_THR

        if left_blocked and not right_blocked:
            self._drive(3.0, -1.0)   # gira a la derecha
        elif right_blocked:
            self._drive(-1.0, 3.0)   # gira a la izquierda
        else:
            self._drive(-1.0, 3.0)   # por defecto, gira izquierda

    def _obstacle_ahead(self, vals):
        return vals[0] > PS_THR or vals[7] > PS_THR

    # ── Guardar log ───────────────────────────────────────────────────────────

    def _save_log(self, t):
        fname = LOG_DIR / f"esc{SCENARIO}_{datetime.now():%Y%m%d_%H%M%S}.json"
        data  = {
            "escenario":  SCENARIO,
            "timestamp":  datetime.now().isoformat(),
            "metricas": {
                "tiempo_s":       round(t, 1),
                "dist_real_m":    round(self.dist_real, 3),
                "dist_plan_m":    round(self.dist_plan, 3),
                "evasiones":      self.near_miss,
                "meta_alcanzada": self.mode == "done",
            },
            "trayectoria": self.log,
        }
        fname.write_text(json.dumps(data, indent=2, ensure_ascii=False))
        print(f"[LOG] Guardado en {fname.name}")

    # ── Bucle principal ───────────────────────────────────────────────────────

    def run(self):
        self.t0     = self.robot.getTime()
        last_log_s  = -1
        last_save_s = -1

        while self.robot.step(self.ts) != -1:
            self._update_odom()
            raw  = [s.getValue() for s in self.ps]
            vals = self.filt.update(raw)
            t    = self.robot.getTime() - self.t0

            # ── Máquina de estados ────────────────────────────────────────────
            if self.mode == "planning":
                self._drive(0, 0)
                self.mode = "navigating" if self._plan() else "idle"

            elif self.mode == "navigating":
                if self._obstacle_ahead(vals):
                    self.near_miss += 1
                    self.avoid_t    = int(1500 / self.ts)  # ~1.5 s
                    self.mode       = "avoiding"
                else:
                    if self._follow():
                        self.mode = "done"

            elif self.mode == "avoiding":
                self._avoid(vals)
                self.avoid_t -= 1
                if self.avoid_t <= 0:
                    self.mode = "planning"   # replanificar tras evasión

            elif self.mode == "done":
                self._drive(0, 0)
                if int(t) > last_save_s:
                    last_save_s = int(t)
                    print(f"[✓] Meta alcanzada | t={t:.1f}s | "
                          f"dist_real={self.dist_real:.2f}m | "
                          f"dist_plan={self.dist_plan:.2f}m | "
                          f"evasiones={self.near_miss}")
                    self._save_log(t)

            elif self.mode == "idle":
                self._drive(0, 0)

            # ── Registro de trayectoria cada 0.5 s ───────────────────────────
            t_half = int(t * 2)
            if t_half > last_log_s:
                last_log_s = t_half
                self.log.append({
                    "t":     round(t, 2),
                    "x":     round(self.x, 3),
                    "y":     round(self.y, 3),
                    "theta": round(math.degrees(self.theta), 1),
                    "mode":  self.mode,
                    "dist":  round(self.dist_real, 3),
                })


if __name__ == "__main__":
    AutonomousRobot().run()
