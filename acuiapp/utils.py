class NodoEstanque:
    def __init__(self, estanque):
        self.estanque = estanque
        self.izquierda = None
        self.derecha = None

    def insertar(self, nuevo_estanque):
        if nuevo_estanque.nombre < self.estanque.nombre:
            if self.izquierda:
                self.izquierda = self.izquierda.insertar(nuevo_estanque)
            else:
                self.izquierda = NodoEstanque(nuevo_estanque)
        else:
            if self.derecha:
                self.derecha = self.derecha.insertar(nuevo_estanque)
            else:
                self.derecha = NodoEstanque(nuevo_estanque)
        return self 

    def recorrer(self):
        nodos = []
        if self.izquierda:
            nodos.extend(self.izquierda.recorrer())
        nodos.append(self.estanque)
        if self.derecha:
            nodos.extend(self.derecha.recorrer())
        return nodos
