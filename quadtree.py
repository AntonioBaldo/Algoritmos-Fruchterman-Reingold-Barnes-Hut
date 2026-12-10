class Quadtree:
    __slots__ = (
        "x", "y", "lado", "lado2", "punto", "dividido",
        "masa", "cx", "cy", "no", "ne", "so", "se"
    )

    def __init__(self, x, y, lado):
        self.x = x
        self.y = y
        self.lado = lado
        self.lado2 = lado * lado

        self.punto = None
        self.dividido = False

        self.masa = 0
        self.cx = 0.0
        self.cy = 0.0

        self.no = None
        self.ne = None
        self.so = None
        self.se = None

    def subdividir(self):
        nuevo_lado = self.lado * 0.5
        cuarto = self.lado * 0.25
        self.no = Quadtree(self.x - cuarto, self.y + cuarto, nuevo_lado)
        self.ne = Quadtree(self.x + cuarto, self.y + cuarto, nuevo_lado)
        self.so = Quadtree(self.x - cuarto, self.y - cuarto, nuevo_lado)
        self.se = Quadtree(self.x + cuarto, self.y - cuarto, nuevo_lado)
        self.dividido = True

    def _elegir_hijo(self, px, py):
        if py >= self.y:
            return self.no if px < self.x else self.ne
        return self.so if px < self.x else self.se

    def insertar(self, px, py):
        # Actualizar masa y centro de masa
        total_masa = self.masa + 1
        self.cx = (self.cx * self.masa + px) / total_masa
        self.cy = (self.cy * self.masa + py) / total_masa
        self.masa = total_masa

        if self.lado < 1e-5:
            return

        if not self.dividido and self.punto is None:
            self.punto = (px, py)
            return

        if not self.dividido:
            self.subdividir()
            vx, vy = self.punto
            self.punto = None
            self._elegir_hijo(vx, vy).insertar(vx, vy)

        self._elegir_hijo(px, py).insertar(px, py)

    def calcular_fuerza(self, px, py, k2, theta2):
        # Devuelve la repulsión (fx, fy)
        dx = px - self.cx
        dy = py - self.cy
        d2 = dx * dx + dy * dy

        # Si es hoja o cumple el criterio de Barnes-Hut: lado^2 < theta^2 * d^2
        if not self.dividido:
            if d2 < 1e-10:  # Es el mismo nodo
                return 0.0, 0.0
            if d2 < 1e-6:
                d2 = 1e-6
            factor = self.masa * k2 / d2
            return dx * factor, dy * factor

        if self.lado2 < theta2 * d2:
            if d2 < 1e-6:
                d2 = 1e-6
            factor = self.masa * k2 / d2
            return dx * factor, dy * factor

        # Solo bajar a los hijos que realmente contienen nodos
        fx = 0.0
        fy = 0.0
        if self.no.masa:
            a, b = self.no.calcular_fuerza(px, py, k2, theta2)
            fx += a; fy += b
        if self.ne.masa:
            a, b = self.ne.calcular_fuerza(px, py, k2, theta2)
            fx += a; fy += b
        if self.so.masa:
            a, b = self.so.calcular_fuerza(px, py, k2, theta2)
            fx += a; fy += b
        if self.se.masa:
            a, b = self.se.calcular_fuerza(px, py, k2, theta2)
            fx += a; fy += b
        return fx, fy
