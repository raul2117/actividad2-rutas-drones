# Memoria técnica — Actividad 2

## 1. Introducción

El problema consiste en diseñar un circuito para un dron que parte de un centro logístico (hub), visita una sola vez cada punto de entrega y regresa al origen. No basta con encontrar la ruta más corta: también interesa reducir la exposición al riesgo y el número de recargas. Además, los segmentos de vuelo no pueden atravesar zonas urbanas restringidas. Por tanto, se trata de una variante multiobjetivo del problema del viajante (TSP) sobre un grafo dirigido con pesos vectoriales.

Se han implementado tres aproximaciones: búsqueda con backtracking y poda, una heurística geométrica de conexiones visibles y recocido simulado. El objetivo del trabajo es comparar su coste y la calidad de las soluciones, sin asumir que una única ruta sea la mejor en todos los criterios.

## 2. Modelado formal

Se representa la ciudad mediante un grafo G=(V,E), con V={0,1,...,N}. El vértice 0 es el hub y los restantes vértices son destinos. Para cada par de vértices se considera una posible arista dirigida (i,j). Su peso es w(i,j)=⟨d(i,j), r(i,j), e(i,j)⟩, donde d es la distancia euclídea, r es un coste de riesgo ambiental y e es el consumo energético estimado. Una arista se considera factible únicamente si el segmento que une sus extremos no corta ni penetra ningún polígono no-fly.

Una solución es un circuito π=(0,π1,...,πN,0), en el que cada destino aparece exactamente una vez. Los objetivos son minimizar simultáneamente D(π)=Σd(i,j), R(π)=Σr(i,j) y C(π)=max(0, ceil(E(π)/B)-1), siendo B la capacidad de batería y E(π)=Σe(i,j). Las recargas se modelan como el número de cargas adicionales necesarias después de consumir la batería inicial. Las soluciones no dominadas forman una aproximación de la frontera de Pareto: una solución domina a otra si no es peor en ninguno de los tres objetivos y mejora al menos uno.

Para comprobar las restricciones geométricas se utilizan orientación de tres puntos, comprobación de pertenencia a polígonos y tests de intersección entre segmentos. El riesgo incorpora un término proporcional a la distancia y una penalización adicional cuando el punto medio del trayecto se aproxima a una zona sensible. Se trata de un modelo sintético para poder comparar rutas; no representa una evaluación aeronáutica real.

## 3. Descripción de los algoritmos

**Backtracking / Branch-and-Bound.** Construye la ruta de forma incremental, eligiendo destinos no visitados conectados mediante aristas factibles. Se poda una rama si no existe conexión geométrica o si la cota inferior de distancia supera la mejor distancia completa encontrada. Se limita el número de nodos expandidos para evitar que las instancias grandes consuman un tiempo excesivo; cuando se alcanza ese límite, el resultado deja de ser una prueba de optimalidad.

**Heurística geométrica.** Genera varios circuitos mediante una selección voraz del siguiente destino factible, priorizando la distancia y variando ligeramente el desempate aleatorio. El test de intersección elimina conexiones que cruzan polígonos restringidos. Es una heurística rápida basada en visibilidad directa entre puntos de entrega; no construye un grafo completo de visibilidad con vértices auxiliares en las esquinas de los polígonos, por lo que puede descartar rutas que serían posibles rodeando un obstáculo.

**Recocido simulado.** Parte de circuitos factibles construidos de forma aleatorizada y aplica intercambios o inversiones de subsecuencias. Una función escalar con pesos aleatorios permite explorar distintos compromisos entre distancia, riesgo y recargas. Los cambios se aceptan si mejoran el valor escalar o, con una probabilidad dependiente de la temperatura, aunque lo empeoren. Las soluciones visitadas se incorporan a un archivo de Pareto.

## 4. Configuración experimental

Se generaron cuatro instancias sintéticas reproducibles con 10, 15, 20 y 25 destinos, además de un hub y tres polígonos no-fly rectangulares. Los destinos se distribuyeron aproximadamente en un anillo alrededor del hub para disponer de circuitos factibles de referencia. Se realizaron cinco réplicas por algoritmo e instancia. Se registraron el tiempo de ejecución y la memoria máxima observada mediante tracemalloc. Los tiempos dependen del equipo y del entorno de Python.

Para Branch-and-Bound se fijó un límite de 2.500 nodos expandidos en N=10 y 600 en el resto. La heurística geométrica utilizó entre 8 y 12 construcciones por réplica. El recocido simulado ejecutó 1.600 iteraciones repartidas en cuatro reinicios por réplica. La aproximación de Pareto se obtuvo agregando las soluciones de las cinco réplicas y eliminando las dominadas.

## 5. Resultados

| N | Algoritmo | Tiempo medio (s) | Memoria pico (MB) | Pareto | HV 2D |
|---|---|---:|---:|---:|---:|
| 10 | Backtracking / B&B | 0.597 | 0.012 | 2 | 22.23 |
| 10 | Geométrica | 0.031 | 0.007 | 2 | 22.23 |
| 10 | Recocido simulado | 0.757 | 0.007 | 2 | 22.23 |
| 15 | Backtracking / B&B | 0.295 | 0.017 | 1 | 25.63 |
| 15 | Geométrica | 0.057 | 0.007 | 1 | 36.45 |
| 15 | Recocido simulado | 1.023 | 0.007 | 1 | 36.45 |
| 20 | Backtracking / B&B | 0.364 | 0.028 | 1 | 62.64 |
| 20 | Geométrica | 0.100 | 0.009 | 5 | 76.75 |
| 20 | Recocido simulado | 1.512 | 0.010 | 5 | 86.79 |
| 25 | Backtracking / B&B | 0.427 | 0.038 | 1 | 33.69 |
| 25 | Geométrica | 0.151 | 0.009 | 2 | 45.97 |
| 25 | Recocido simulado | 1.772 | 0.009 | 2 | 45.97 |

### Figura 1. Tiempo medio (escala logarítmica)

![Tiempo medio](../results/tiempo_vs_n.svg)

### Figura 2. Hipervolumen de Pareto

![Hipervolumen](../results/hipervolumen.svg)

### Figura 3. Diversidad de la frontera

![Diversidad](../results/diversidad.svg)

## 6. Discusión

En las cuatro instancias, la heurística geométrica presenta los menores tiempos medios. Es el resultado esperable porque construye rutas mediante decisiones locales y no explora sistemáticamente todas las permutaciones. El recocido simulado consume más tiempo que la heurística constructiva, pero en N=20 obtiene cinco soluciones no dominadas y el mayor hipervolumen de las tres técnicas. Esto indica una mayor exploración de compromisos en esa instancia concreta, no una superioridad garantizada para cualquier mapa.

Branch-and-Bound solo agotó el árbol en la instancia de 10 destinos. Para N=15, 20 y 25 alcanzó el límite de expansión establecido, por lo que sus resultados deben considerarse incompletos. No sería correcto presentarlos como óptimos. Además, las fronteras agregadas son pequeñas y la diversidad es cero en varias combinaciones: las semillas y los parámetros utilizados no han generado suficiente variedad de rutas. Por tanto, los resultados son ilustrativos y no permiten afirmar una superioridad estadística general.

La memoria máxima medida es reducida en todas las técnicas, aunque debe interpretarse como memoria rastreada por Python durante la ejecución y no como consumo total del proceso o del sistema. El hipervolumen compara distancia y riesgo en dos dimensiones; al excluir las recargas del área, puede ocultar diferencias en el tercer objetivo. La diversidad se calcula como la distancia media al vecino más cercano en el espacio de tres objetivos, cuyos valores dependen de la escala de cada magnitud.

También hay dos simplificaciones relevantes. Primero, el consumo de batería se estima mediante una fórmula determinista asociada a la distancia y a los índices de los nodos; no se modelan viento, carga transportada ni variaciones de velocidad. Segundo, la heurística geométrica solo permite conexiones directas entre puntos de entrega. Una versión más completa debería añadir los vértices de los polígonos al grafo de visibilidad y calcular caminos de rodeo mediante Dijkstra antes de resolver el orden de visita.

## 7. Conclusiones

La actividad permite observar el compromiso entre exactitud, rapidez y exploración multiobjetivo. La búsqueda con poda es adecuada para instancias pequeñas y puede ofrecer garantías cuando termina; la heurística geométrica proporciona soluciones rápidamente, aunque depende de decisiones locales; y el recocido simulado explora alternativas y puede mejorar la diversidad de Pareto a costa de mayor tiempo y sin garantía de optimalidad. En este experimento, la técnica geométrica fue la más rápida y el recocido simulado logró el mejor hipervolumen en N=20. Sin embargo, la búsqueda exacta quedó truncada en las instancias mayores y el tamaño de las fronteras sigue siendo limitado.

Como trabajo futuro se propone ampliar el grafo de visibilidad con vértices auxiliares, incorporar restricciones de autonomía por tramo y carga, aumentar las réplicas y ajustar los parámetros con una validación independiente. Así se obtendría una comparación más sólida y cercana a un escenario urbano real.

**Reproducibilidad:** el código fuente, las cuatro instancias JSON, los resultados experimentales, las gráficas y esta memoria técnica se publican en el repositorio público [raul2117/actividad2-rutas-drones](https://github.com/raul2117/actividad2-rutas-drones).
