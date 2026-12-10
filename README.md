# Disposición de Grafos — Parte II (Fruchterman–Reingold y Barnes–Hut)

Visualización interactiva de grafos en 2D con **Pygame** y **Python** mediante algoritmos *force-directed* (dirigidos por fuerzas), implementando tanto la versión exacta de **Fruchterman y Reingold (1991)** en $`O(n^2)`$ como su optimización espacial mediante **Barnes y Hut (1986)** con un **Quadtree** en $`O(n \log n)`$.

Este trabajo fue desarrollado como parte de la materia "Diseño y Análisis de Algoritmos" en los estudios de la Maestría MCIC en el Centro de Investigación en Computación (CIC-IPN).

---

## Fundamento Matemático

### 1. Algoritmo de Fruchterman–Reingold — $`O(n^2)`$
El grafo se modela como un sistema físico contenido en un espacio virtual de área $`A = W \times L`$ ($`10 \times 10`$), definiendo una distancia óptima entre nodos:

$$k = \sqrt{\frac{\text{Área}}{n}}$$

En cada iteración se calculan dos fuerzas:
- **Fuerza de atracción (solo nodos adyacentes):** $`f_a(d) = \frac{d^2}{k}`$
- **Fuerza de repulsión (todos los pares de nodos):** $`f_r(d) = \frac{k^2}{d}`$
- **Actualización de posición con enfriamiento:** el desplazamiento máximo de cada nodo se limita a una temperatura $`t`$ que disminuye exponencialmente en cada paso ($`t \leftarrow t \cdot 0.985`$), permitiendo que el grafo se desenrede rápido al inicio y se estabilice sin vibrar:
  $`\vec{p}_u^{(t+1)} = \vec{p}_u^{(t)} + \frac{\vec{F}_{\text{total}}(u)}{\|\vec{F}_{\text{total}}(u)\|} \cdot \min\left(\|\vec{F}_{\text{total}}(u)\|,\ t\right)`$

### 2. Optimización de Barnes–Hut — $`O(n \log n)`$
Para evitar calcular las repulsiones de todos contra todos ($`n(n-1)`$ pares), en cada iteración se construye un **Quadtree** (árbol cuaternario) que subdivide el espacio en 4 cuadrantes hasta aislar cada nodo en una hoja, manteniendo en cada cuadrante su **masa** (cantidad de nodos) y su **centro de masa**.

Al calcular la repulsión sobre un nodo $`u`$, si un cuadrante de ancho $`s`$ se encuentra a una distancia $`d`$ tal que cumple el criterio:

$$\frac{s}{d} < \theta \qquad (\theta = 0.8)$$

no se desciende a sus sub-cuadrantes; en su lugar, el grupo completo se aproxima como un único cuerpo en su centro de masa. La atracción se calcula únicamente sobre las aristas existentes en $`O(m)`$.

> **Nota sobre desempeño en Python:** Aunque Barnes–Hut tiene menor complejidad asintótica ($`O(n \log n)`$ vs. $`O(n^2)`$), para $`n = 500`$ la versión exacta vectorizada con **NumPy** (que ejecuta ciclos en C) compite de cerca con el `Quadtree` en Python puro debido a la constante oculta de recursión y manejo de objetos. Para mitigar esto, el `Quadtree` evita raíces cuadradas evaluando $`s^2 < \theta^2 d^2`$ y utiliza `__slots__` junto con flotantes nativos.

---

## Estructura del Repositorio

```text
.
├── main.py                  # Menú interactivo, simulación física y renderizado en Pygame
├── quadtree.py              # Estructura Quadtree con centros de masa y fuerza Barnes-Hut
├── grafos.py                # Clases Nodo, Arista y Grafo
├── generadores.py           # 6 modelos de generación de grafos
├── capturas/
│   ├── fruchterman_reingold/ # 12 capturas PNG (100 y 500 nodos)
│   └── barnes_hut/           # 12 capturas PNG (100 y 500 nodos
├── videos/
│   ├── fruchterman_reingold/ # 12 videos MP4 (100 y 500 nodos)
│   └── barnes_hut/           # 12 videos MP4 (100 y 500 nodos))
└── README.md
```

---

## Requisitos y Ejecución

Instalar las dependencias necesarias:

```bash
pip install pygame numpy
```

Ejecutar el programa principal:

```bash
python3 main.py
```

El menú en consola permite elegir primero el algoritmo (`1. Fruchterman-Reingold` o `2. Barnes-Hut`) y después correr cualquiera de los 12 modelos (o todos en secuencia con la opción `0`).

### Controles en Pygame






- **`ESPACIO`**: Pausar / Reanudar la simulación.
- **`R`**: Reiniciar posiciones aleatorias y temperatura.
- **`S`**: Guardar captura `.png` en la subcarpeta correspondiente de `capturas/`.
- **`ESC`**: Cerrar la ventana actual / pasar al siguiente grafo.

---


## Resultados: Fruchterman–Reingold ($`O(n^2)`$)

| Modelo | Tamaño | Captura | Video |
| :--- | :---: | :---: | :---: |
| **Malla** | 100 nodos | ![FR Malla 100](capturas/fruchterman_reingold/01_malla_100.png) | [▶️ Ver video](https://github.com/user-attachments/assets/aca42a6b-b2e5-4755-8c19-c9c3a8fa39f6) |
| **Malla** | 500 nodos | ![FR Malla 500](capturas/fruchterman_reingold/02_malla_500.png) | [▶️ Ver video](https://github.com/user-attachments/assets/d4131dbf-cb5e-48c4-98d7-6f61ee8c013d) |
| **Erdős–Rényi** | 100 nodos | ![FR Erdős–Rényi 100](capturas/fruchterman_reingold/03_erdos_renyi_100.png) | [▶️ Ver video](https://github.com/user-attachments/assets/f45fe58d-da97-477d-9218-4ffbd7eb5e35) |
| **Erdős–Rényi** | 500 nodos | ![FR Erdős–Rényi 500](capturas/fruchterman_reingold/04_erdos_renyi_500.png) | [▶️ Ver video](https://github.com/user-attachments/assets/74c66a04-854d-4e94-a4ff-7dfd4636c191) |
| **Gilbert** | 100 nodos | ![FR Gilbert 100](capturas/fruchterman_reingold/05_gilbert_100.png) | [▶️ Ver video](https://github.com/user-attachments/assets/aecc34a0-1221-4371-98b0-49a245617c31) |
| **Gilbert** | 500 nodos | ![FR Gilbert 500](capturas/fruchterman_reingold/06_gilbert_500.png) | [▶️ Ver video](https://github.com/user-attachments/assets/2524836b-5fc3-4578-90a3-c2a1058e5355) |
| **Geográfico simple** | 100 nodos | ![FR Geográfico 100](capturas/fruchterman_reingold/07_geografico_100.png) | [▶️ Ver video](https://github.com/user-attachments/assets/4fbaadd1-37fe-4a2b-9bf5-a354b5397020) |
| **Geográfico simple** | 500 nodos | ![FR Geográfico 500](capturas/fruchterman_reingold/08_geografico_500.png) | [▶️ Ver video](https://github.com/user-attachments/assets/21105198-a7eb-4443-a36c-21b89bd49c18) |
| **Barabási–Albert** | 100 nodos | ![FR Barabási–Albert 100](capturas/fruchterman_reingold/09_barabasi_albert_100.png) | [▶️ Ver video](https://github.com/user-attachments/assets/286bacb5-60d7-4edf-9eb5-7adbb38346d2) |
| **Barabási–Albert** | 500 nodos | ![FR Barabási–Albert 500](capturas/fruchterman_reingold/10_barabasi_albert_500.png) | [▶️ Ver video](https://github.com/user-attachments/assets/a02ad779-8da0-4c5f-bbfc-09b50e5ed365) |
| **Dorogovtsev–Mendes** | 100 nodos | ![FR Dorogovtsev–Mendes 100](capturas/fruchterman_reingold/11_dorogovtsev_mendes_100.png) | [▶️ Ver video](https://github.com/user-attachments/assets/b0155ced-d59f-4461-be02-0e503e9a0c8c) |
| **Dorogovtsev–Mendes** | 500 nodos | ![FR Dorogovtsev–Mendes 500](capturas/fruchterman_reingold/12_dorogovtsev_mendes_500.png) | [▶️ Ver video](https://github.com/user-attachments/assets/20fb5f1d-3998-4cbc-9cc7-4b73dbf7b08c) |

---

## Resultados: Barnes–Hut ($`O(n \log n)`$)

| Modelo | Tamaño | Captura | Video |
| :--- | :---: | :---: | :---: |
| **Malla** | 100 nodos | ![BH Malla 100](capturas/barnes_hut/01_malla_100.png) | [▶️ Ver video](https://github.com/user-attachments/assets/LINK-BH-MALLA-100) |
| **Malla** | 500 nodos | ![BH Malla 500](capturas/barnes_hut/02_malla_500.png) | [▶️ Ver video](https://github.com/user-attachments/assets/LINK-BH-MALLA-500) |
| **Erdős–Rényi** | 100 nodos | ![BH Erdős–Rényi 100](capturas/barnes_hut/03_erdos_renyi_100.png) | [▶️ Ver video](https://github.com/user-attachments/assets/LINK-BH-ERDOS-100) |
| **Erdős–Rényi** | 500 nodos | ![BH Erdős–Rényi 500](capturas/barnes_hut/04_erdos_renyi_500.png) | [▶️ Ver video](https://github.com/user-attachments/assets/LINK-BH-ERDOS-500) |
| **Gilbert** | 100 nodos | ![BH Gilbert 100](capturas/barnes_hut/05_gilbert_100.png) | [▶️ Ver video](https://github.com/user-attachments/assets/LINK-BH-GILBERT-100) |
| **Gilbert** | 500 nodos | ![BH Gilbert 500](capturas/barnes_hut/06_gilbert_500.png) | [▶️ Ver video](https://github.com/user-attachments/assets/LINK-BH-GILBERT-500) |
| **Geográfico simple** | 100 nodos | ![BH Geográfico 100](capturas/barnes_hut/07_geografico_100.png) | [▶️ Ver video](https://github.com/user-attachments/assets/LINK-BH-GEOGRAFICO-100) |
| **Geográfico simple** | 500 nodos | ![BH Geográfico 500](capturas/barnes_hut/08_geografico_500.png) | [▶️ Ver video](https://github.com/user-attachments/assets/LINK-BH-GEOGRAFICO-500) |
| **Barabási–Albert** | 100 nodos | ![BH Barabási–Albert 100](capturas/barnes_hut/09_barabasi_albert_100.png) | [▶️ Ver video](https://github.com/user-attachments/assets/LINK-BH-BARABASI-100) |
| **Barabási–Albert** | 500 nodos | ![BH Barabási–Albert 500](capturas/barnes_hut/10_barabasi_albert_500.png) | [▶️ Ver video](https://github.com/user-attachments/assets/LINK-BH-BARABASI-500) |
| **Dorogovtsev–Mendes** | 100 nodos | ![BH Dorogovtsev–Mendes 100](capturas/barnes_hut/11_dorogovtsev_mendes_100.png) | [▶️ Ver video](https://github.com/user-attachments/assets/LINK-BH-DOROGOVTSEV-100) |
| **Dorogovtsev–Mendes** | 500 nodos | ![BH Dorogovtsev–Mendes 500](capturas/barnes_hut/12_dorogovtsev_mendes_500.png) | [▶️ Ver video](https://github.com/user-attachments/assets/LINK-BH-DOROGOVTSEV-500) |

## 🛠️ Tecnologías y Herramientas

* **Lenguaje:** Python
* **Visualización en tiempo real:** Pygame
* **Cálculo numérico:** NumPy

## 👤 Autor

**Antonio Baldo**
