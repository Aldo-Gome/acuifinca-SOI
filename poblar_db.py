import os
import django
import random

# Configurar el entorno de Django para que el script pueda usar tus modelos
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'acuifinca.settings')
django.setup()

from acuiapp.models import Estanque, Pez, PezMuerto

def poblar():
    print("Iniciando poblacion de la base de datos Acuifinca...")

    # 1. Crear Estanques (2 Dulces, 2 Salados)
    estanques_data = [
        {'nombre': 'Estanque Norte', 'tipoAgua': 'Dulce', 'temperatura': 24.5, 'minimoIdeal': 20.0, 'maximoIdeal': 28.0},
        {'nombre': 'Estanque Sur', 'tipoAgua': 'Salada', 'temperatura': 22.0, 'minimoIdeal': 18.0, 'maximoIdeal': 26.0},
        {'nombre': 'Estanque Este', 'tipoAgua': 'Dulce', 'temperatura': 29.5, 'minimoIdeal': 22.0, 'maximoIdeal': 29.0}, # Este saldrá con alerta de temperatura alta
        {'nombre': 'Estanque Oeste', 'tipoAgua': 'Salada', 'temperatura': 23.0, 'minimoIdeal': 19.0, 'maximoIdeal': 27.0},
    ]

    estanques_objs = []
    for data in estanques_data:
        estanque, created = Estanque.objects.get_or_create(nombre=data['nombre'], defaults=data)
        estanques_objs.append(estanque)
        if created:
            print(f"Estanque creado: {estanque.nombre} ({estanque.tipoAgua})")
        else:
            print(f"Estanque ya existente: {estanque.nombre}")

    # 2. Listas de especies para variedad
    especies_dulce = ['Tilapia', 'Bagre', 'Carpa', 'Trucha']
    especies_salada = ['Salmon', 'Atun', 'Corvina', 'Pargo', 'Arapaima'] 

    # 3. Generar 50 Peces
    print("\nGenerando peces...")
    for i in range(1, 51):
        # Elegir un estanque al azar
        estanque = random.choice(estanques_objs)
        
        # Elegir especie correcta según el agua
        if estanque.tipoAgua == 'Dulce':
            especie = random.choice(especies_dulce)
        else:
            especie = random.choice(especies_salada)

        # Datos aleatorios
        edad = random.randint(1, 36) # Entre 1 mes y 3 años
        peso = round(random.uniform(0.5, 12.0), 2) # Entre 0.5kg y 12kg
        
        # Estado aleatorio (80% prob de estar vivo)
        opciones_estado = ['Vivo', 'Vivo', 'Vivo', 'Vivo', 'Listo para exportar', 'Muerto']
        estado = random.choice(opciones_estado)
        
        motivo_muerte = None
        if estado == 'Muerto':
            motivo_muerte = random.choice(['Enfermedad', 'Falta de oxigeno', 'Temperatura extrema', 'Desconocido'])

        # ID manual (comenzando en 1000 para no chocar con los que ya creaste)
        pez_id = 1000 + i
        
        # Crear el pez
        pez, created = Pez.objects.update_or_create(
            id=pez_id,
            defaults={
                'especie': especie,
                'edad': edad,
                'peso': peso,
                'estanque': estanque,
                'estado': estado,
                'motivo_muerte': motivo_muerte
            }
        )
        
        pez.save()

        if created:
            # Si el pez nació muerto, registrarlo en la tabla PezMuerto también
            if estado == 'Muerto':
                PezMuerto.objects.create(pez=pez, motivo=motivo_muerte)
                print(f"   Pez ID {pez.id} ({pez.especie}) registrado como MUERTO.")
            else:
                print(f"   Pez ID {pez.id} ({pez.especie}) creado en {estanque.nombre}.")

    print("\nBase de datos poblada exitosamente!")

if __name__ == '__main__':
    poblar()
