# Actividad 2 — Planificación multiobjetivo de rutas de drones

Proyecto didáctico en Python 3.10+ para comparar tres técnicas de planificación multiobjetivo sobre un grafo geométrico con zonas restringidas.

## Ejecución

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python run.py
# o: make run
```

El programa lee las instancias JSON de `instances/` y genera `results/replicas.csv`, `results/summary.json` y tres gráficas PNG. Cada técnica se ejecuta cinco veces.

## Estructura

- `exact_bb/`: backtracking / Branch-and-Bound con poda.
- `geo_heuristic/`: heurística geométrica de conexiones factibles.
- `metaheuristic/`: recocido simulado con archivo de Pareto.
- `common.py`: geometría, costes, factibilidad y dominancia.
- `instances/`: cuatro instancias reproducibles de 10, 15, 20 y 25 destinos.
- `results/`: resultados experimentales y visualizaciones.
- `Memoria_tecnica_Actividad_2.docx`: memoria técnica editable.

## Modelo y limitaciones

El nodo 0 es el hub. Cada arista tiene vector (distancia, riesgo, energía). Se prohíbe una arista si su segmento corta o entra en un polígono no-fly. Las recargas se estiman como `max(0, ceil(energía/capacidad)-1)`. Los objetivos son distancia, riesgo y número de recargas.

La búsqueda exacta está limitada por un máximo de nodos expandidos; en instancias grandes, si se alcanza ese límite, el resultado no prueba optimalidad global. El algoritmo geométrico es constructivo y no calcula un diagrama completo de visibilidad. El recocido simulado es estocástico y no garantiza el óptimo.

El hipervolumen se calcula en dos dimensiones (distancia y riesgo) con un punto de referencia común por instancia; las recargas intervienen en la dominancia y en la diversidad tridimensional, aunque no en el área 2D.

Las instancias son sintéticas y los resultados dependen del equipo, de Python y de las semillas. No representan datos reales de una ciudad.