# Actividad 2 — Planificación multiobjetivo de rutas de drones

Proyecto de Diseño Avanzado de Algoritmos. Implementa y compara tres aproximaciones para planificar circuitos de drones sobre un grafo geométrico con zonas restringidas.

## Ejecución

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python run.py
# Alternativa: make run
```

El programa lee las instancias JSON de `instances/` y genera `results/replicas.csv`, `results/summary.json` y tres gráficas PNG. Cada técnica se ejecuta cinco veces.

## Estructura

- `exact_bb/`: backtracking / Branch-and-Bound con poda.
- `geo_heuristic/`: heurística geométrica de conexiones factibles.
- `metaheuristic/`: recocido simulado con archivo de Pareto.
- `common.py`: geometría, costes, factibilidad y dominancia.
- `instances/`: cuatro instancias reproducibles de 10, 15, 20 y 25 destinos, cada una con tres polígonos no-fly.
- `results/`: mediciones de las cinco réplicas, resumen numérico y gráficas.
- `docs/Memoria_tecnica_Actividad_2.md`: memoria técnica en Markdown.
- `docs/Memoria_tecnica_Actividad_2.docx`: memoria técnica editable en Word (las figuras se entregan en SVG por separado).

## Resultados gráficos

### Tiempo medio (escala logarítmica)
![Tiempo medio](results/tiempo_vs_n.svg)

### Hipervolumen de la aproximación de Pareto
![Hipervolumen](results/hipervolumen.svg)

### Diversidad de la frontera
![Diversidad](results/diversidad.svg)

## Modelo y limitaciones

El nodo 0 es el hub. Cada arista tiene vector (distancia, riesgo, energía). Se prohíbe una arista si su segmento corta o entra en un polígono no-fly. Las recargas se estiman como `max(0, ceil(energía/capacidad)-1)`. La evaluación minimiza distancia, riesgo y número de recargas; la energía se conserva como dato auxiliar.

La búsqueda exacta está limitada a 2.500 nodos expandidos para N=10 y 600 para N=15/20/25. En N mayores el resultado puede estar truncado y no prueba optimalidad global. El algoritmo geométrico es constructivo y no calcula un diagrama completo de visibilidad. El recocido simulado es estocástico y no garantiza el óptimo.

El hipervolumen se calcula en dos dimensiones (distancia y riesgo) con un punto de referencia común por instancia; las recargas intervienen en la dominancia y en la diversidad tridimensional, aunque no en el área 2D. Las instancias son sintéticas y no representan datos reales de una ciudad.
