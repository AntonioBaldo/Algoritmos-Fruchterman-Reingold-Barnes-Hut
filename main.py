import os
import math
import pygame
import numpy as np
import generadores as gen
from quadtree import Quadtree

# Constantes de Fruchterman-Reingold
W = 10.0
L = 10.0
AREA = W * L
FACTOR_ENFRIAMIENTO = 0.985

# Constantes visuales
ANCHO, ALTO = 800, 600
FONDO_NEGRO = (30, 30, 35)
VERDE_AGUA = (0, 255, 170)
GRIS_ARISTA = (70, 95, 105)


def mapear_a_pantalla(pos, ancho, alto, margen=50):
    min_xy = pos.min(axis=0)
    max_xy = pos.max(axis=0)
    rango = np.maximum(max_xy - min_xy, 1e-5)

    escala = min((ancho - 2 * margen) / rango[0],
                 (alto - 2 * margen) / rango[1])

    centro_grafo = (min_xy + max_xy) / 2.0
    centro_pantalla = np.array([ancho / 2.0, alto / 2.0])

    coords = (pos - centro_grafo) * escala + centro_pantalla
    return coords.astype(int)


def paso_fr_numpy(pos, adj, k, temperatura):
    n = len(pos)
    disp = np.zeros_like(pos)

    for i in range(n):
        dx = pos[:,0] - pos[i,0]
        dy = pos[:,1] - pos[i,1]
        d = np.maximum(np.hypot(dx, dy), 0.001)

        ux = dx / d
        uy = dy / d

        #1. Repulsión: contra TODOS los demás nodos (i != j)
        otros = np.ones(n, dtype=bool)
        otros[i] = False
        f_rep = (k ** 2) / d[otros]
        fx_rep = np.sum(f_rep * ux[otros])
        fy_rep = np.sum(f_rep * uy[otros])

        #2. Atracción: solo contra vecinos
        vecinos = adj[i]
        f_att = (d[vecinos] ** 2) / k
        fx_att = np.sum(f_att * ux[vecinos])
        fy_att = np.sum(f_att * uy[vecinos])

        disp[i,0] = fx_att - fx_rep
        disp[i,1] = fy_att - fy_rep
        
    #3. Mover limitando el paso a la temperatura actual
    for i in range(n):
        mag = np.hypot(disp[i,0], disp[i,1])
        if mag > 0:
            paso = min(mag, temperatura)
            pos[i,0] += (disp[i,0] / mag) * paso
            pos[i,1] += (disp[i,1] / mag) * paso

def paso_barnes_hut(pos, aristas_idx, k, temperatura, theta=0.8):
    disp = np.zeros_like(pos)

    # 1. Construir el Quadtree
    min_x, min_y = pos.min(axis=0)
    max_x, max_y = pos.max(axis=0)
    cx = float(min_x + max_x) * 0.5
    cy = float(min_y + max_y) * 0.5
    lado = float(max(max_x - min_x, max_y - min_y, 1e-3)) * 1.05

    pts = pos.tolist()
    qt = Quadtree(cx, cy, lado)
    for px, py in pts:
        qt.insertar(px, py)

    # 2. Repulsión con Barnes-Hut: O(n log n)
    k2 = float(k * k)
    theta2 = theta * theta
    for i, (px, py) in enumerate(pts):
        fx, fy = qt.calcular_fuerza(px, py, k2, theta2)
        disp[i, 0] = fx
        disp[i, 1] = fy

    # 3. Atracción solo por aristas: O(m)  (dx/d * d^2/k = dx * d / k)
    inv_k = 1.0 / float(k)
    for u, v in aristas_idx:
        dx = pts[v][0] - pts[u][0]
        dy = pts[v][1] - pts[u][1]
        factor = math.hypot(dx, dy) * inv_k
        fx = dx * factor
        fy = dy * factor

        disp[u, 0] += fx
        disp[u, 1] += fy
        disp[v, 0] -= fx
        disp[v, 1] -= fy

    # 4. Mover limitando el paso a la temperatura actual (vectorizado)
    mag = np.hypot(disp[:, 0], disp[:, 1])
    activos = mag > 0
    paso = np.minimum(mag[activos], temperatura)
    pos[activos] += (disp[activos] / mag[activos, None]) * paso[:, None]

def visualizar_grafo(grafo, nombre, max_iter=600, usar_bh=False):
    subcarpeta = "barnes_hut" if usar_bh else "fruchterman_reingold"
    carpeta_capturas = os.path.join("capturas", subcarpeta)
    os.makedirs(carpeta_capturas, exist_ok=True)
    titulo_alg = "Barnes-Hut" if usar_bh else "Fruchterman-Reingold"

    # Parámetros del grafo
    n = len(grafo.nodos)
    k = np.sqrt(AREA / n)
    temp_inicial = W / 20.0
    temperatura = temp_inicial

    id_a_idx = {nodo.id: i for i, nodo in enumerate(grafo.nodos)}
    aristas_idx = [(id_a_idx[a.nodo_inicial], id_a_idx[a.nodo_final]) for a in grafo.aristas]

    adj = None
    if not usar_bh:
        adj = np.zeros((n, n), dtype=bool)
        for u, v in aristas_idx:
            adj[u, v] = True
            adj[v, u] = True

    pos = np.random.uniform(-W/2, W/2, size=(n, 2))

    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    reloj = pygame.time.Clock()

    radio = 5 if n <= 150 else 3
    grosor = 1
    iteracion = 0
    corriendo = True
    pausado = True  # Arranca en pausa

    print(f"\nAbriendo: {nombre} ({n} nodos, {len(aristas_idx)} aristas)")
    print("Controles: [ESPACIO] Pausar/Iniciar | [S] Guardar PNG | [R] Reiniciar | [ESC] Siguiente/Salir")

    while corriendo:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                corriendo = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_r:
                    pos = np.random.uniform(-W/2, W/2, size=(n, 2))
                    temperatura = temp_inicial
                    iteracion = 0
                elif evento.key == pygame.K_ESCAPE:
                    corriendo = False
                elif evento.key == pygame.K_s:
                    ruta = os.path.join(carpeta_capturas, f"{nombre}.png")
                    pygame.image.save(pantalla, ruta)
                    print(f"Captura guardada en: {ruta}") 
                elif evento.key == pygame.K_SPACE:
                    pausado = not pausado
   
        if not pausado and iteracion < max_iter:
            if usar_bh:
                paso_barnes_hut(pos, aristas_idx, k, temperatura, theta=0.8)
            else:
                paso_fr_numpy(pos, adj, k, temperatura)
            temperatura *= FACTOR_ENFRIAMIENTO
            iteracion += 1

        estado = "PAUSA" if pausado else "CORRIENDO"
        pygame.display.set_caption(f"{titulo_alg} - {nombre} | {estado} | Iter: {iteracion}/{max_iter}")
        pantalla.fill(FONDO_NEGRO)
        coords = mapear_a_pantalla(pos, ANCHO, ALTO)
        for u, v in aristas_idx:
            pygame.draw.line(pantalla, GRIS_ARISTA, coords[u], coords[v], grosor)
        for x, y in coords:
            pygame.draw.circle(pantalla, VERDE_AGUA, (x, y), radio)

        pygame.display.flip()
        reloj.tick(60)

    pygame.quit()


# Catálogo de las 12 ejecuciones (se usan lambdas para generar el grafo solo cuando se elige)
MODELOS = [
    ("01_malla_100",               lambda: gen.grafoMalla(10, 10),           400),
    ("02_malla_500",               lambda: gen.grafoMalla(20, 25),           600),
    ("03_erdos_renyi_100",         lambda: gen.grafoErdosRenyi(100, 250),    400),
    ("04_erdos_renyi_500",         lambda: gen.grafoErdosRenyi(500, 1900),   600),
    ("05_gilbert_100",             lambda: gen.grafoGilbert(100, 0.05),      400),
    ("06_gilbert_500",             lambda: gen.grafoGilbert(500, 0.015),     600),
    ("07_geografico_100",          lambda: gen.grafoGeografico(100, 0.15),   400),
    ("08_geografico_500",          lambda: gen.grafoGeografico(500, 0.08),   600),
    ("09_barabasi_albert_100",     lambda: gen.grafoBarabasiAlbert(100, 3),  400),
    ("10_barabasi_albert_500",     lambda: gen.grafoBarabasiAlbert(500, 2),  600),
    ("11_dorogovtsev_mendes_100",  lambda: gen.grafoDorogovstevMendes(100),  400),
    ("12_dorogovtsev_mendes_500",  lambda: gen.grafoDorogovstevMendes(500),  600),
]


if __name__ == "__main__":
    while True:
        print("\n=== Selecciona el algoritmo ===")
        print(" 1. Fruchterman-Reingold O(n^2)")
        print(" 2. Barnes-Hut O(n log n)")
        print(" q. Salir")

        alg = input("\nAlgoritmo: ").strip().lower()
        if alg == "q":
            break
        if alg not in ("1", "2"):
            print("Opción no válida.")
            continue

        usar_bh = (alg == "2")
        nombre_alg = "Barnes-Hut" if usar_bh else "Fruchterman-Reingold"

        print(f"\n=== Visualizador {nombre_alg} ===")
        print("  0. Correr TODOS en secuencia (1 al 12)")
        for i, (nombre, _, _) in enumerate(MODELOS, start=1):
            print(f" {i:2d}. {nombre}")
        print("  b. Volver")

        opcion = input("\nElige una opción: ").strip().lower()
        if opcion == "b":
            continue
        elif opcion == "0":
            for nombre, crear_grafo, iters in MODELOS:
                grafo = crear_grafo()
                visualizar_grafo(grafo, nombre, max_iter=iters, usar_bh=usar_bh)
        elif opcion.isdigit() and 1 <= int(opcion) <= len(MODELOS):
            nombre, crear_grafo, iters = MODELOS[int(opcion) - 1]
            grafo = crear_grafo()
            visualizar_grafo(grafo, nombre, max_iter=iters, usar_bh=usar_bh)
        else:
            print("Opción no válida.")
