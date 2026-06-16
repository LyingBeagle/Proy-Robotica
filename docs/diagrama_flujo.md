# Diagrama de Flujo – Sistema de Navegación Autónoma con A*

## Diagrama de flujo principal

![Diagrama de flujo](diagrama_flujo.png)

```mermaid
flowchart TD
    INIT([INICIO]) --> SETUP[Inicializar robot\nMotores · Encoders · Sensores ps0–ps7]
    SETUP --> GRID[Construir grilla de ocupación 20×20\nMarcar paredes + obstáculos\nInflar 1 celda → C-space]
    GRID --> LOOP{Paso de simulación\nrobot.step 32 ms}
    LOOP -->|termina| END([FIN])
    LOOP -->|continúa| ODOM["Actualizar odometría\nΔs_l = r·Δθ_l   Δs_r = r·Δθ_r\nΔs = (Δs_l + Δs_r) / 2\nΔφ = (Δs_r − Δs_l) / L\nx += Δs·cos(θ + Δφ/2)\ny += Δs·sin(θ + Δφ/2)\nθ += Δφ"]
    ODOM --> FILT[Filtrar sensores ps0–ps7\nMedia móvil ventana 5]
    FILT --> STATE{Estado actual}

    STATE -->|planning| ASTAR[Ejecutar A*\nposición actual → meta 0.7 0.7\n8 direcciones · heurística euclidiana]
    ASTAR -->|ruta OK| NMODE[Estado: navigating]
    ASTAR -->|sin ruta| IDLE[Estado: idle\nDetener motores]

    STATE -->|navigating| OBS{¿Obstáculo\nal frente?\nps0 o ps7 > 80}
    OBS -->|Sí| AVOID[Estado: avoiding\nnear_miss++\ntimer = 1.5 s]
    OBS -->|No| FOLLOW["Control proporcional\nerr_ang = atan2(dy,dx) − θ\nω = Kp_ang · err_ang\nv = Kp_lin · dist · factor\nvl = v − ω   vr = v + ω"]
    FOLLOW --> WP{¿dist waypoint\n< 6 cm?}
    WP -->|Sí| LAST{¿Último\nwaypoint?}
    LAST -->|No| INC[wp_idx++]
    LAST -->|Sí| DONE[Estado: done\nDetener · Guardar log]
    WP -->|No| LOOP

    STATE -->|avoiding| REACT["Evasión reactiva\nSi izq bloqueada → girar der\nSi der bloqueada → girar izq"]
    REACT --> TIMER{timer == 0?}
    TIMER -->|No| LOOP
    TIMER -->|Sí| REPLAN[Estado: planning\nReplanificar]

    STATE -->|done| STOP[Motores detenidos\nLogs guardados]
    STOP --> LOOP

    NMODE --> LOOP
    IDLE --> LOOP
    AVOID --> LOOP
    INC --> LOOP
    REPLAN --> LOOP
    DONE --> LOOP
```

---

## Máquina de estados

![Máquina de estados](maquina_estados.png)

```mermaid
stateDiagram-v2
    [*] --> planning : Inicio del controlador

    planning --> navigating : A* encontró ruta
    planning --> idle : Sin ruta disponible

    navigating --> avoiding : Obstáculo detectado\n(ps0 o ps7 > 80)
    navigating --> done : Waypoint final alcanzado\n(dist < 6 cm)

    avoiding --> planning : Timer expirado (1.5 s)\nReplanifica desde posición actual

    done --> [*] : Meta alcanzada · Log guardado
    idle --> [*] : Sin ruta posible
```

---

## Algoritmo A*

```mermaid
flowchart TD
    A1[Convertir posición actual y meta\na coordenadas de grilla] --> A2[Inicializar open_set\ncon nodo inicial f=h]
    A2 --> A3{open_set\nvacío?}
    A3 -->|Sí| FAIL[Retornar lista vacía\nsin ruta]
    A3 -->|No| A4[Extraer nodo con\nmenor f = g + h]
    A4 --> A5{¿Es la meta?}
    A5 -->|Sí| A6[Reconstruir camino\ndesde came_from]
    A6 --> A7[Convertir celdas\na coordenadas mundo]
    A7 --> OK[Retornar waypoints]
    A5 -->|No| A8[Explorar 8 vecinos]
    A8 --> A9{¿Celda libre\ny dentro del mapa?}
    A9 -->|No| A3
    A9 -->|Sí| A10["g_nuevo = g + (1.414 si diagonal, 1.0 si recto)"]
    A10 --> A11{g_nuevo <\ng_score vecino?}
    A11 -->|No| A3
    A11 -->|Sí| A12[Actualizar came_from y g_score\nAgregar a open_set con f=g+h]
    A12 --> A3
```

---

## Relación con los Laboratorios

| Componente | Código | Laboratorio origen |
|---|---|---|
| Modelo cinemático diferencial | `_update_odom()` — ecuaciones Δs, Δφ, x/y/θ | **Lab 1** |
| Control de velocidad de ruedas | `_drive(vl, vr)` con Kp proporcional | **Lab 1** |
| Lectura de encoders | `left wheel sensor` / `right wheel sensor` | **Lab 2** |
| Filtrado de sensores | `MovingAverage.update()` — media móvil ventana 5 | **Lab 2** |
| Navegación reactiva | `_avoid()` + `_obstacle_ahead()` con umbral ps | **Lab 2** |
| Grilla de ocupación 2D | `build_grid()` con inflado C-space | **Proyecto** |
| Planificación A* | `astar()` con heurística euclidiana | **Proyecto** |
| Seguimiento de waypoints | `_follow()` — control proporcional ángulo + distancia | **Proyecto** |

---

## Pseudocódigo

```
INICIALIZAR robot, motores, encoders, sensores ps0–ps7
CONSTRUIR grilla_ocupacion(escenario)   # 20×20, inflado 1 celda
estado ← "planning"

MIENTRAS simulacion_activa:
    ACTUALIZAR odometría(encoders)      # Lab 1: Δs, Δφ → x, y, θ
    FILTRAR sensores(media_movil, n=5)  # Lab 2: filtrado simple

    SEGÚN estado:
        "planning":
            ruta ← A*(posicion_actual, meta=(0.7, 0.7))
            SI ruta no vacía: estado ← "navigating"
            SINO:             estado ← "idle"

        "navigating":
            SI obstáculo_al_frente(ps0, ps7 > 80):
                near_miss++
                estado ← "avoiding"
                timer  ← 1.5 s
            SINO:
                ejecutar control_proporcional(waypoint_actual)
                SI dist(waypoint) < 6 cm:
                    wp_idx++
                    SI wp_idx == len(ruta):
                        estado ← "done"

        "avoiding":
            girar_lado_libre(sensores)  # Lab 2: navegación reactiva
            timer -= dt
            SI timer == 0: estado ← "planning"  # replanificar

        "done":
            DETENER motores
            GUARDAR log(metricas, trayectoria)

    PUBLICAR estado al MCP(pose, modo, sensores, métricas)
```
