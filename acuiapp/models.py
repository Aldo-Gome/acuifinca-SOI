from django.db import models

# Tipos de agua
TIPOS_AGUA = [
    ('Dulce', 'Dulce'),
    ('Salada', 'Salada'),
]

# Estados posibles del pez (simplificados)
ESTADOS = [
    ("Vivo", "Vivo"),
    ("Muerto", "Muerto"),
    ("Listo para exportar", "Listo para exportar"),
]

# Motivos de muerte (para modelos)
MOTIVOS_MUERTE = [
    ('Enfermedad', 'Enfermedad'),
    ('Temperatura extrema', 'Temperatura extrema'),
    ('Falta de oxígeno', 'Falta de oxígeno'),
    ('Contaminación del agua', 'Contaminación del agua'),
    ('Edad avanzada', 'Edad avanzada'),
    ('Desconocido', 'Desconocido'),
]

# Motivos de muerte como diccionario (para vistas/templates)
MOTIVOS_MUERTE_DICT = dict(MOTIVOS_MUERTE)

# Modelo de estanque
class Estanque(models.Model):
    nombre = models.CharField(max_length=50)
    tipoAgua = models.CharField(max_length=10, choices=TIPOS_AGUA)  
    temperatura = models.FloatField()
    minimoIdeal = models.FloatField()
    maximoIdeal = models.FloatField()

    def __str__(self):
        return f"{self.nombre} ({self.tipoAgua})"

    def es_dulce(self):
        return self.tipoAgua == 'Dulce'

    def es_salada(self):
        return self.tipoAgua == 'Salada'


# Modelo de pez
class Pez(models.Model):
    id = models.IntegerField(primary_key=True)  # editable por el usuario
    especie = models.CharField(max_length=50)
    edad = models.IntegerField()
    peso = models.FloatField()
    estanque = models.ForeignKey(Estanque, on_delete=models.CASCADE)
    estado = models.CharField(max_length=30, choices=ESTADOS, default="Vivo")
    motivo_muerte = models.CharField(max_length=100, choices=MOTIVOS_MUERTE, blank=True, null=True)
    prioridad = models.IntegerField(default=5)
    destino = models.CharField(max_length=100, blank=True, null=True)

    #Clasificación automática por tamaño
    def clasificacion_tamano(self):
        if self.peso < 1:
            return "Pequeño"
        elif self.peso < 5:
            return "Mediano"
        else:
            return "Grande"

    #Clasificación automática por edad
    def clasificacion_edad(self):
        if self.edad <= 1:
            return "Juvenil"
        elif self.edad <= 5:
            return "Adulto"
        else:
            return "Viejo"

    #Prioridad basada en especie, peso y edad
    def calcular_prioridad(self):
        prioridad = 5  # base

        especies_raras = ['Arapaima', 'Pez León', 'Esturión']
        if self.especie in especies_raras:
            prioridad -= 2

        if self.peso > 10:
            prioridad -= 1

        if self.edad > 5:
            prioridad -= 1

        return max(prioridad, 1)

    def save(self, *args, **kwargs):
        self.prioridad = self.calcular_prioridad()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.id} - {self.especie} ({self.edad} años, {self.peso} kg, {self.estado})"


# Modelo para registrar muerte
class PezMuerto(models.Model):
    pez = models.ForeignKey(Pez, null=True, blank=True, on_delete=models.SET_NULL)
    motivo = models.TextField(blank=True)
    fechaMuerte = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fechaMuerte']

    def __str__(self):
        especie = self.pez.especie if self.pez else "Pez eliminado"
        return f"{especie} - {self.motivo[:30]}"

# Modelo para exportaciones
class RegistroExportacion(models.Model):
    especie = models.CharField(max_length=100)
    cantidad = models.PositiveIntegerField()
    destino = models.CharField(max_length=100)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.especie} - {self.cantidad} - {self.destino} - {self.fecha}"


# Historial de exportaciones
class HistorialExportacion(models.Model):
    especie = models.CharField(max_length=100)
    cantidad = models.IntegerField()
    destino = models.CharField(max_length=100)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.especie} - {self.destino} ({self.fecha.date()})"
