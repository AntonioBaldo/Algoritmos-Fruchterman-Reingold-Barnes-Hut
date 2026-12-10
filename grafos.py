import random   # Libreria para introducir numeros aleatorios
import heapq    # Libreria para poder utilizar colas de prioridad

class Nodo:
    # Un nodo necesita una etiqueta para identificarlo, un ID
    def __init__(self,id):
        self.id = id
    # Se define el método para comparar 2 nodos, son iguales si sus ID son iguales
    def __eq__(self,other):
        if not isinstance(other, Nodo):
            return NotImplemented
        return self.id == other.id

class Arista:
    # Una arista necesita un nodo inicial, un nodo final, un peso, y saber si es dirigida o no
    def __init__(self,nodo1,nodo2,dirigido=False, peso=1.0):
        self.nodo_inicial = nodo1
        self.nodo_final = nodo2
        self.dirigido = dirigido
        self.peso = peso
    # Se define el método para comparar 2 aristas, son iguales si ambos nodos iniciales son identicos, y ambos 
    # finales tambien, y si es no dirigido, tambien si son iguales el nodo inicial de la arista 1 y el nodo final 
    # de la arista 2, y el nodo final de la arista 1 junto con el nodo inicial de la arista 2.
    def __eq__(self,other):
        if not isinstance(other, Arista):
            return NotImplemented
        mismo_sentido = (self.nodo_inicial == other.nodo_inicial and self.nodo_final == other.nodo_final)
        sentido_inverso = (self.nodo_inicial == other.nodo_final and self.nodo_final == other.nodo_inicial)
        if self.dirigido==False:
            return mismo_sentido or sentido_inverso
        else:
            return mismo_sentido

class Grafo:
    # Un grafo necesita saber sus nodos, sus aristas, su lista de adyacencia y si es dirigido o no.
    # Estrictamente, con la lista de adyacencia basta pero las listas de nodos y aristas nos ayudan a
    # escribir diferentes métodos necesarios de una forma más sencilla que revisar la lista.
    def __init__(self, dirigido=False):
        self.lista_adyacencia = {}
        self.dirigido = dirigido
        self.nodos = []
        self.aristas = []
        self.pesos = {}

    def agregar_nodo(self, id):
        # Crear el nodo
        nuevo_nodo = Nodo(id)
        # Si el nodo no esta, lo agrega
        if nuevo_nodo.id not in self.lista_adyacencia:
            self.lista_adyacencia[nuevo_nodo.id] = set()
        if nuevo_nodo not in self.nodos:
            self.nodos.append(nuevo_nodo)

    def agregar_arista(self, nodo1, nodo2, peso=1.0):
        # No permitir aristas entre el mismo nodo (lazos)
        if nodo1 == nodo2:
            return
        # No perimitir aristas repetidas
        if nodo1 in self.lista_adyacencia and nodo2 in self.lista_adyacencia[nodo1]:
            return
        # Crear y agregar la nueva arista
        nueva_arista = Arista(nodo1, nodo2, self.dirigido, peso)
        self.aristas.append(nueva_arista)
        # Crear los nodos si es que no existen
        if nueva_arista.nodo_inicial not in self.lista_adyacencia:
            self.agregar_nodo(nueva_arista.nodo_inicial)
        if nueva_arista.nodo_final not in self.lista_adyacencia:
            self.agregar_nodo(nueva_arista.nodo_final)
        # Añadir la arista a la lista de adyacencia
        self.lista_adyacencia[nueva_arista.nodo_inicial].add(nueva_arista.nodo_final)
        self.pesos[(nueva_arista.nodo_inicial, nueva_arista.nodo_final)] = peso
        # Si el grafo no es dirigido, añadir el sentido inverso tambien
        if self.dirigido == False:
            self.lista_adyacencia[nueva_arista.nodo_final].add(nueva_arista.nodo_inicial)
            self.pesos[(nueva_arista.nodo_final, nueva_arista.nodo_inicial)] = peso

    def exportar_a_GraphViz(self, nombre_archivo):
        if self.dirigido == True:
            declaracion = "digraph"
            conector = "->"
        else:
            declaracion = "graph"
            conector = "--"
        with open(nombre_archivo, "w") as archivo:
            archivo.write(f"{declaracion} G {{\n")
            for arista in self.aristas:
                archivo.write(f'"{arista.nodo_inicial}" {conector} "{arista.nodo_final}" [label="{arista.peso}"];\n')
            # Si hay un nodo que no tenga aristas, faltará en el archivo .gv, si se desease
            # agregar todos los nodos aunque no esten conectados, se podría añadir cada nodo individualmente
            #for nodo in self.nodos:
            #    archivo.write(f"{nodo.id};\n")
            archivo.write("}\n")
        return self
    
    def BFS(self, s):
        grafo = Grafo()
        grafo.agregar_nodo(s)
        visitados = set()
        visitados.add(s)
        i = 0
        lista_capas = {}
        lista_capas[i] = [s]
        while lista_capas[i]:
            lista_capas[i+1] = []
            for nodo in lista_capas[i]:
                for nodo_incidente in self.lista_adyacencia[nodo]:
                    if nodo_incidente not in visitados:
                        visitados.add(nodo_incidente)
                        lista_capas[i+1].append(nodo_incidente)
                        grafo.agregar_arista(nodo, nodo_incidente)
            i += 1
        return grafo

    def DFS_R(self, s):
        grafo = Grafo()
        grafo.agregar_nodo(s)
        visitados = set()
        visitados.add(s)
        def explorar(nodo_actual):
            for nodo_incidente in self.lista_adyacencia[nodo_actual]:
                if nodo_incidente not in visitados:
                    grafo.agregar_arista(nodo_actual, nodo_incidente)
                    visitados.add(nodo_incidente)
                    explorar(nodo_incidente)
        explorar(s)
        return grafo

    def DFS_I(self, s):
        grafo = Grafo()
        grafo.agregar_nodo(s)
        visitados = set()
        lista_aristas = []
        lista_aristas.append((None, s))
        while lista_aristas:
            (nodo_padre, nodo_actual) = lista_aristas.pop()
            if nodo_actual not in visitados:
                visitados.add(nodo_actual)
                grafo.agregar_nodo(nodo_actual)
                if nodo_padre is not None:
                    grafo.agregar_arista(nodo_padre, nodo_actual)
                for nodo_incidente in self.lista_adyacencia[nodo_actual]:
                    lista_aristas.append((nodo_actual, nodo_incidente))
        return grafo

    def Dijkstra(self, s):
        arbol_minimo = Grafo()
        arbol_minimo.dirigido = self.dirigido
        distancias, predecesores = {}, {}
        visitados = set()
        cola_prioridad = []
        
        for nodo in self.nodos:
            distancias[nodo.id] = float('inf')
            predecesores[nodo.id] = None
        distancias[s] = 0
        heapq.heappush(cola_prioridad, (distancias[s], s))
        
        while cola_prioridad:
            (distancia_actual, nodo_actual) = heapq.heappop(cola_prioridad)
            if nodo_actual in visitados:
                continue
            visitados.add(nodo_actual)
            for vecino in self.lista_adyacencia[nodo_actual]:
                if vecino in visitados:
                    continue
                peso = self.pesos[(nodo_actual, vecino)]
                if (distancia_actual + peso) < distancias[vecino]:
                    distancias[vecino] = distancia_actual + peso
                    predecesores[vecino] = nodo_actual
                    heapq.heappush(cola_prioridad, (distancias[vecino], vecino))

        for hijo, padre in predecesores.items():
            if padre != None:
                arbol_minimo.agregar_arista(f"{padre} ({distancias[padre]:.2f})",f"{hijo} ({distancias[hijo]:.2f})", self.pesos[(padre, hijo)])
        return arbol_minimo
    
    def KruskalD(self):
        mst = Grafo(self.dirigido)
        peso_total = 0.0
        padre, rango = {}, {}
        for nodo in self.nodos:
            mst.agregar_nodo(nodo.id)
            padre[nodo.id] = nodo.id
            rango[nodo.id] = 0
        
        def busqueda(u):
            while padre[u] != u:
                padre[u] = padre[padre[u]]
                u = padre[u]
            return u

        def union(u, v):
            raiz_u = busqueda(u)
            raiz_v = busqueda(v)
            if raiz_u == raiz_v:
                return False
            if rango[raiz_u] > rango[raiz_v]:
                padre[raiz_v] = raiz_u
            elif rango[raiz_u] < rango[raiz_v]:
                padre[raiz_u] = raiz_v
            else:
                padre[raiz_v] = raiz_u
                rango[raiz_u] += 1
            return True
        
        aristas_ordenadas = sorted(self.aristas, key=lambda arista: arista.peso)

        for arista in aristas_ordenadas:
            if union(arista.nodo_inicial, arista.nodo_final):
                mst.agregar_arista(arista.nodo_inicial, arista.nodo_final, arista.peso)
                peso_total += arista.peso
        print(f"Peso total MST (KruskalD): {peso_total:.2f}")
        return mst

    def KruskalI(self):
        mst = Grafo(self.dirigido)
        peso_total = 0.0
        vecinos = {}
        for nodo in self.nodos:
            mst.agregar_nodo(nodo.id)

        for k,v in self.lista_adyacencia.items():
            vecinos[k] = v.copy()
        
        def existe_camino(origen, destino):
            visitados = set()
            visitados.add(origen)
            pila = [origen]

            while pila:
                nodo_actual = pila.pop()
                if nodo_actual == destino:
                    return True

                for vecino in vecinos[nodo_actual]:
                    if vecino not in visitados:
                        visitados.add(vecino)
                        pila.append(vecino)
            return False

        aristas_ordenadas = sorted(self.aristas, key= lambda arista:arista.peso, reverse=True)
        for arista in aristas_ordenadas:
            vecinos[arista.nodo_inicial].discard(arista.nodo_final)
            vecinos[arista.nodo_final].discard(arista.nodo_inicial)
            if existe_camino(arista.nodo_inicial, arista.nodo_final):
                continue
            else:
                vecinos[arista.nodo_inicial].add(arista.nodo_final)
                vecinos[arista.nodo_final].add(arista.nodo_inicial)
                mst.agregar_arista(arista.nodo_inicial, arista.nodo_final, arista.peso)
                peso_total += arista.peso
        
        print(f"Peso total MST (KruskalI): {peso_total:.2f}")
        return mst

    def Prim(self):
        mst = Grafo()
        mst.dirigido = self.dirigido
        distancias, predecesores = {}, {}
        visitados = set()
        cola_prioridad = []
        peso_total = 0.0

        for nodo in self.nodos:
            mst.agregar_nodo(nodo.id)
            distancias[nodo.id] = float('inf')
            predecesores[nodo.id] = None
        
        for nodo in self.nodos:
            if nodo.id in visitados:
                continue
            distancias[nodo.id] = 0
            heapq.heappush(cola_prioridad, (distancias[nodo.id], nodo.id))
        
            while cola_prioridad:
                (distancia_actual, nodo_actual) = heapq.heappop(cola_prioridad)
                if nodo_actual in visitados:
                    continue
                visitados.add(nodo_actual)
                for vecino in self.lista_adyacencia[nodo_actual]:
                    if vecino in visitados:
                        continue
                    peso = self.pesos[(nodo_actual, vecino)]
                    if peso < distancias[vecino]:
                        distancias[vecino] = peso
                        predecesores[vecino] = nodo_actual
                        heapq.heappush(cola_prioridad, (distancias[vecino], vecino))

        for hijo, padre in predecesores.items():
            if padre != None:
                mst.agregar_arista(padre, hijo, self.pesos[(padre, hijo)])
                peso_total += self.pesos[(padre, hijo)]
        print(f"Peso total MST (Prim): {peso_total:.2f}")
        return mst
