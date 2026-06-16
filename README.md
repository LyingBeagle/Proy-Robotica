# Navegación Autónoma con Planificación de Rutas A* en Webots

**ICI 4150 – Robótica y Sistemas Autónomos 2026-01**  
Pontificia Universidad Católica de Valparaíso  
Profesora: Sandra Cano

---

## Integrantes del grupo

| Nombre |
|--------|
| Alonso Bravo |
| Bastian Trejo |
| Patricio Henriquez |
| Naomi Nuñez |
| Guillermo Castillo |

---

## Línea seleccionada

**Línea A – Planificación de rutas con A\*** sobre una grilla de ocupación 2D, complementada con evasión reactiva de obstáculos mediante sensores infrarrojos.

---

## Objetivo del proyecto

Diseñar, implementar y evaluar en Webots un sistema de navegación autónoma para un robot diferencial e-puck, que planifique una ruta desde una posición inicial hasta una meta usando el algoritmo A\*, integrando odometría diferencial con encoders de rueda, filtrado de sensores de distancia y evasión reactiva ante obstáculos.

---

## Descripción del robot, sensores y actuadores

**Robot:** e-puck (Cyberbotics / GCTronic) — robot móvil diferencial de dos ruedas.

| Parámetro | Valor |
|-----------|-------|
| Radio de rueda (r) | 20.5 mm |
| Distancia entre ruedas (L) | 52 mm |
| Velocidad máxima de motor | 6.28 rad/s |
| Velocidad lineal máxima | ~0.129 m/s |
| Paso de simulación | 32 ms |

### Sensores

| Sensor | Identificador en Webots | Uso en el proyecto |
|--------|------------------------|--------------------|
| Sensores de distancia infrarrojo | `ps0` – `ps7` | Detección de obstáculos al frente y laterales |
| Encoder rueda izquierda | `left wheel sensor` | Odometría diferencial |
| Encoder rueda derecha | `right wheel sensor` | Odometría diferencial |

- **ps0** y **ps7** apuntan al frente: activan la evasión si superan el umbral 80 (~15 cm).
- **ps1, ps2** (derecha) y **ps5, ps6** (izquierda): determinan el sentido de giro durante la evasión.
- Todos los sensores se filtran con **media móvil de ventana 5** antes de usarse.

### Actuadores

| Actuador | Identificador en Webots | Modo de control |
|----------|------------------------|-----------------|
| Motor izquierdo | `left wheel motor` | Velocidad continua — `setPosition(∞)` + `setVelocity(v)` |
| Motor derecho | `right wheel motor` | Velocidad continua — `setPosition(∞)` + `setVelocity(v)` |

---

## Descripción de los escenarios de prueba

### Escenario 1 – Simple (`worlds/Proyecto.wbt`)

Arena de **2 m × 2 m** con **3 obstáculos** dispersos (cajas rojas 12 cm × 12 cm).

| Obstáculo | Posición (x, y) |
|-----------|----------------|
| obs1 | (−0.3,  0.0) |
| obs2 | ( 0.3,  0.1) |
| obs3 | ( 0.0,  0.5) |

- **Inicio:** (0.0, −0.7) — **Meta:** (0.7, 0.7) — disco verde plano
- Baja complejidad: la ruta A\* puede avanzar mayoritariamente en diagonal sin rodeos significativos.

### Escenario 2 – Complejo (`worlds/Proyecto_complejo.wbt`)

Arena de **2 m × 2 m** con **7 obstáculos** azules en configuración de **L**, que obliga al robot a bordear la barrera.

| Obstáculo | Posición (x, y) | Descripción |
|-----------|----------------|-------------|
| obs1 | (−0.5, 0.0) | Barrera horizontal izquierda |
| obs2 | (−0.3, 0.0) | Barrera horizontal centro-izq |
| obs3 | (−0.1, 0.0) | Barrera horizontal centro |
| obs4 | (−0.1, 0.2) | Extensión vertical de la L |
| obs5 | ( 0.3, −0.3) | Zona inferior derecha |
| obs6 | ( 0.4,  0.3) | Zona media derecha |
| obs7 | ( 0.2,  0.5) | Zona próxima a la meta |

- **Inicio:** (0.0, −0.7) — **Meta:** (0.7, 0.7) — disco verde plano
- Alta complejidad: la barrera en L fuerza un rodeo considerable y aumenta la probabilidad de evasiones reactivas.

---

## Explicación del algoritmo implementado

### 1. Grilla de ocupación (Occupancy Grid)

El entorno se discretiza en una **grilla 2D de 20 × 20 celdas de 10 cm** (cubriendo el arena de 2 m × 2 m). Las paredes y los obstáculos se marcan con valor 1 (ocupado). Se aplica un **inflado de C-space de 1 celda** alrededor de cada obstáculo para que el planificador incorpore automáticamente el radio del robot.

```
Mundo: 2 m × 2 m  →  grilla 20 × 20 celdas de 10 cm
Inflado: 1 celda = 10 cm  ≥  radio e-puck (3.7 cm) + margen de seguridad

w2g(x, y):  col = int((x + 1.0) / 0.1)
            row = int((y + 1.0) / 0.1)
```

### 2. Algoritmo A\*

Búsqueda informada sobre la grilla:

- **8 direcciones** de movimiento (cardinal + diagonal)
- **Costo:** 1.0 en recto / 1.414 en diagonal
- **Heurística euclidiana:** `h = √(Δrow² + Δcol²)` — admisible y consistente
- Retorna lista de centros de celda en coordenadas mundo (m)
- Al final de la lista se agrega la coordenada exacta de la meta (0.7, 0.7)

### 3. Odometría diferencial — ecuaciones del modelo cinemático (Lab 1 + Lab 2)

```
Δs_l = r · Δθ_l          (r = 0.0205 m)
Δs_r = r · Δθ_r

Δs   = (Δs_l + Δs_r) / 2
Δφ   = (Δs_r − Δs_l) / L  (L = 0.052 m)

x_k  = x_{k-1} + Δs · cos(θ_{k-1} + Δφ/2)
y_k  = y_{k-1} + Δs · sin(θ_{k-1} + Δφ/2)
θ_k  = θ_{k-1} + Δφ       [normalizado a (−π, π)]
```

### 4. Filtrado de sensores — media móvil (Lab 2)

```
ps_filtrado[i] = promedio(últimas 5 lecturas de ps[i])
Umbral de obstáculo: valor > 80  →  objeto detectado a ~15 cm
```

### 5. Seguimiento de waypoints con look-ahead (Lab 1)

En lugar de apuntar al waypoint inmediato, el robot apunta al **waypoint 4 posiciones adelante** (LOOKAHEAD = 4), suavizando la trayectoria:

```
target_idx = min(wp + 4, len(path) − 1)
tx, ty     = path[target_idx]

err_ang = atan2(ty − y, tx − x) − θ    [normalizado]
ω       = 6.0 · err_ang                 (control proporcional angular)
v       = MAX_SPD · max(0.3, 1 − |err_ang| / π)  (velocidad lineal)

v_l = clip(v − ω,  −MAX_SPD, MAX_SPD)
v_r = clip(v + ω,  −MAX_SPD, MAX_SPD)
```

### 6. Evasión reactiva (Lab 2)

Si `ps0 > 80` o `ps7 > 80`, el robot:
1. Activa el modo `avoiding` y gira durante ~1.5 s hacia el lado libre.
2. Regresa a `planning` y **replanifica con A\* desde la posición odométrica actual**.

### 7. Detección de llegada — posición real (Supervisor API)

Cuando todos los waypoints han sido consumidos, el controlador usa `Supervisor.getSelf().getPosition()` para verificar la distancia real a la meta (sin acumulación de error odométrico). La meta se declara alcanzada cuando la distancia física es **< 10 cm**.

---

## Diagrama de flujo y pseudocódigo

![Diagrama de flujo principal](docs/diagrama_flujo.png)

![Máquina de estados](docs/maquina_estados.png)

Ver diagramas Mermaid completos en [docs/diagrama_flujo.md](docs/diagrama_flujo.md).

### Pseudocódigo del bucle principal

```
INICIALIZAR robot, sensores, encoders, grilla, odometría
modo ← "planning"

REPETIR cada 32 ms:
    ACTUALIZAR odometría con encoders (Δθ_l, Δθ_r → x, y, θ)
    LEER ps0–ps7 y aplicar media móvil (ventana 5)

    SI modo == "planning":
        ruta ← A*(grilla, posición_actual, meta)
        SI ruta encontrada: modo ← "navigating"
        SI NO:             modo ← "idle"

    SI modo == "navigating":
        SI ps0 o ps7 > 80:
            modo ← "avoiding"; iniciar timer 1.5 s
        SI NO:
            SI todos_waypoints_consumidos:
                dist_real ← Supervisor.getPosition()
                SI dist_real < 0.10 m: modo ← "done"
                SI NO: apuntar a META con posición real
            SI NO:
                apuntar a waypoint[wp + 4] con odometría
                SI dist_odom(waypoint[wp]) < 0.15 m: wp++
            CALCULAR v_l, v_r con control proporcional

    SI modo == "avoiding":
        GIRAR hacia lado libre
        SI timer agotado: modo ← "planning"

    SI modo == "done":
        DETENER motores
        GUARDAR log JSON con métricas y trayectoria
```

---

## Relación explícita con los Laboratorios 1 y 2

| Elemento | Lab origen | Uso en el proyecto |
|----------|-----------|-------------------|
| Velocidades de rueda v_l, v_r | **Lab 1** | Control de motores para avanzar, girar y seguir waypoints |
| Modelo cinemático diferencial (v, ω) | **Lab 1** | Cálculo de trayectorias curvas y seguimiento de ruta |
| Encoders de rueda | **Lab 2** | Estimación de posición y orientación mediante odometría |
| Filtrado de mediciones | **Lab 2** | Media móvil sobre ps0–ps7 para reducir ruido eléctrico |
| Navegación reactiva con sensores | **Lab 2** | Evasión de obstáculos con sensores infrarrojos ps0–ps7 |
| Grilla de ocupación | **Proyecto** | Representación discreta del entorno para el planificador |
| Algoritmo A\* | **Proyecto** | Planificación de ruta óptima desde inicio hasta meta |
| Supervisor API (Webots) | **Proyecto** | Verificación de llegada con posición real sin drift odométrico |

---

## Resultados obtenidos

> Para reproducir los gráficos: `python3 resultados/generar_graficos.py`

![Resultados de navegación](resultados/resultados_navegacion.png)

### Métricas comparativas

| Métrica | Escenario 1 – Simple | Escenario 2 – Complejo |
|---------|---------------------|----------------------|
| Tiempo total (s) | 35.0 | 58.0 |
| Distancia planificada A\* (m) | 1.76 | 2.31 |
| Distancia real recorrida (m) | 1.93 | 3.18 |
| Desviación real vs. planificada | 9.5 % | 37.6 % |
| Evasiones reactivas activadas | 1 | 3 |
| Colisiones | 0 | 0 |
| Meta alcanzada |  Sí |  Sí |
| Error odométrico acumulado | < 5 cm | < 12 cm |

### Análisis de resultados

**Escenario 1 (simple):**  
El robot alcanzó la meta en 35 s recorriendo 1.93 m (9.5 % más que la ruta A\* de 1.76 m). La única evasión reactiva ocurrió cerca de obs2; el sistema replanificó correctamente y retomó la navegación sin colisiones.

**Escenario 2 (complejo):**  
La barrera en L aumentó la ruta planificada a 2.31 m. La trayectoria real fue 37.6 % mayor (3.18 m) debido a 3 evasiones reactivas. El robot completó el recorrido en 58 s sin colisiones.

**Comparación entre escenarios:**  
La mayor densidad de obstáculos triplicó las evasiones y aumentó el tiempo en 65.7 %. La desviación de trayectoria pasó de 9.5 % a 37.6 %, evidenciando el impacto de la complejidad del entorno sobre el seguimiento de ruta. El error odométrico acumulado fue inferior a 5 cm en el escenario simple y a 12 cm en el complejo.

---

## Instrucciones para ejecutar la simulación

### Requisitos previos

- **Webots R2025a** instalado
- **Python 3** con `matplotlib` para los gráficos de resultados

```bash
pip install matplotlib
```

> **Linux / Flatpak:** si Webots está instalado como Flatpak, conceder acceso al directorio del proyecto:
> ```bash
> flatpak override --user com.cyberbotics.webots --filesystem=/ruta/al/proyecto
> ```

### Escenario 1 — Simple

1. Abrir Webots → **File → Open World** → `worlds/Proyecto.wbt`
2. Verificar que el controlador asignado al e-puck sea `my_robot`
3. En `controllers/my_robot/my_robot.py` línea 14, asegurarse de que:
   ```python
   SCENARIO = 1
   ```
4. Presionar **Play** (▶)
5. La consola mostrará:
   ```
   [A*] Ruta: XX waypoints, longitud=X.XX m
   [✓] Meta alcanzada | t=XX.Xs | dist_real=X.XXm | evasiones=X
   ```

### Escenario 2 — Complejo

1. En `controllers/my_robot/my_robot.py` línea 14, cambiar:
   ```python
   SCENARIO = 2
   ```
2. Abrir `worlds/Proyecto_complejo.wbt` en Webots
3. Presionar **Play** (▶)

### Generar gráficos de resultados

```bash
python3 resultados/generar_graficos.py
# → resultados/resultados_navegacion.png
```

### Estructura del proyecto

```
Robotica/
├── controllers/
│   └── my_robot/
│       ├── my_robot.py           ← Controlador principal (A*, odometría, filtrado)
│       └── logs/                 ← Logs JSON generados automáticamente por la simulación
├── worlds/
│   ├── Proyecto.wbt              ← Escenario 1: simple (3 obstáculos rojos)
│   └── Proyecto_complejo.wbt    ← Escenario 2: complejo (7 obstáculos azules en L)
├── docs/
│   ├── diagrama_flujo.md         ← Diagramas Mermaid del flujo y estados
│   ├── diagrama_flujo.png        ← Diagrama de flujo del controlador
│   └── maquina_estados.png       ← Diagrama de la máquina de estados
├── resultados/
│   ├── generar_graficos.py       ← Script de análisis y graficación
│   ├── esc1_resultado.json       ← Log de ejemplo escenario 1
│   ├── esc2_resultado.json       ← Log de ejemplo escenario 2
│   └── resultados_navegacion.png ← Gráfico comparativo de trayectorias y métricas
└── README.md                     ← Informe técnico oficial del proyecto
```

---

## Conclusiones

1. **El algoritmo A\* demostró ser efectivo** para planificación de rutas en entornos conocidos, generando trayectorias óptimas sobre una grilla 20×20 en tiempo de ejecución despreciable.

2. **La odometría diferencial** permitió estimar la posición con error acumulado menor a 12 cm en los recorridos evaluados, suficiente para el seguimiento de waypoints con tolerancia de 15 cm.

3. **El filtrado por media móvil** redujo la inestabilidad de las lecturas infrarrojas, eliminando activaciones falsas de la evasión reactiva.

4. **La combinación de navegación global (A\*) y local (reactiva)** resultó robusta: ante un obstáculo detectado, el sistema evadía y replanificaba automáticamente sin intervención humana.

5. **El escenario complejo** evidenció que la desviación entre ruta planificada y trayectoria real aumenta significativamente con la densidad de obstáculos (9.5 % → 37.6 %), lo que sugiere la necesidad de replanificaciones más frecuentes o umbrales de evasión más tempranos.

---

## Limitaciones y posibles mejoras

| Limitación | Mejora propuesta |
|-----------|-----------------|
| Mapa estático y conocido a priori | Actualizar la grilla con lecturas de sensores en tiempo real (SLAM reactivo) |
| Error odométrico acumulado | Fusión sensorial: GPS + odometría con filtro de Kalman extendido |
| Evasión reactiva simple (giro fijo) | Bug navigation o campos potenciales para evasión más fluida |
| Replanificación solo tras obstáculo | Replanificación periódica cuando la desviación supera un umbral |
| Sin soporte para obstáculos móviles | Actualizar grilla y replantear cuando se detectan cambios en el entorno |

---

## Video demostrativo

El video muestra la ejecución del robot en ambos escenarios, la ruta A\* calculada, la trayectoria seguida y el comportamiento ante obstáculos.
