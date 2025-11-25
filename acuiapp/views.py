import os, json
from datetime import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from django.utils.timezone import now
from .forms import ReasignacionForm
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import (
    Pez, Estanque, PezMuerto, RegistroExportacion,
    HistorialExportacion, MOTIVOS_MUERTE_DICT
)
from .forms import FormularioPez, FormularioEstanque, FormularioEditarPez
from acuiapp.utils import NodoEstanque
from django.urls import reverse_lazy
from django.views.generic.edit import CreateView
from .forms import RegistroForm 



# Vistas generales
def index(request):
    return HttpResponse("¡Funciona la vista!")
@login_required
def menuPrincipal(request):
    return render(request, 'acuiapp/menu.html')

# CRUD de peces
@login_required
def crearPez(request):
    mensaje = None
    if request.method == 'POST':
        form = FormularioPez(request.POST)
        if form.is_valid():
            pez = form.save(commit=False)
            pez.estado = 'Vivo'
            pez.save()
            mensaje = f"Pez registrado exitosamente con ID {pez.id}."
            form = FormularioPez()
    else:
        form = FormularioPez()
    return render(request, 'acuiapp/crearPez.html', {'form': form, 'mensaje': mensaje})
@login_required
def listar_peces(request):
    peces = Pez.objects.select_related('estanque').filter(estado__in=["Vivo", "Listo para exportar", "Exportado"]).order_by('prioridad')
    return render(request, 'acuiapp/listarPeces.html', {'peces': peces})


def editarPez(request, pez_id):
    pez = get_object_or_404(Pez, id=pez_id)
    if request.method == 'POST':
        form = FormularioEditarPez(request.POST, instance=pez)
        if form.is_valid():
            form.save()
            return redirect('listarPeces')
    else:
        form = FormularioEditarPez(instance=pez)
    return render(request, 'acuiapp/editarPez.html', {'form': form})

def eliminarPez(request, pez_id):
    pez = get_object_or_404(Pez, id=pez_id)
    especie = pez.especie
    pez.delete()
    messages.success(request, f"El pez '{especie}' fue eliminado correctamente.")
    return redirect('listarPeces')

# Clasificación de estanques
@login_required
def clasificarPorAgua(request):
    dulce_tree = None
    salada_tree = None
    estanques = Estanque.objects.all()

    for estanque in estanques:
        if estanque.tipoAgua == 'Dulce':
            dulce_tree = dulce_tree.insertar(estanque) if dulce_tree else NodoEstanque(estanque)
        elif estanque.tipoAgua == 'Salada':
            salada_tree = salada_tree.insertar(estanque) if salada_tree else NodoEstanque(estanque)

    dulce_ordenados = dulce_tree.recorrer() if dulce_tree else []
    salada_ordenados = salada_tree.recorrer() if salada_tree else []

    if request.method == 'POST':
        form = FormularioEstanque(request.POST)
        if form.is_valid():
            nombre = form.cleaned_data['nombre']
            tipoAgua = form.cleaned_data['tipoAgua']

            if Estanque.objects.filter(nombre=nombre, tipoAgua=tipoAgua).exists():
                messages.error(request, "Ya existe un estanque con ese nombre y tipo.")
            else:
                form.save()
                messages.success(request, 'Estanque registrado correctamente.')
            return redirect('clasificarPorAgua')
    else:
        form = FormularioEstanque()

    return render(request, 'acuiapp/clasificarEstanques.html', {
        'form': form,
        'dulce': dulce_ordenados,
        'salada': salada_ordenados,
    })

def eliminar_estanque(request, estanque_id):
    estanque = get_object_or_404(Estanque, id=estanque_id)
    estanque.delete()
    messages.success(request, f"Estanque '{estanque.nombre}' eliminado correctamente.")
    return redirect('clasificarPorAgua')

# Registro de muerte con motivo
def registrar_muerte(request):
    peces = Pez.objects.filter(estado='Vivo')
    muertos = PezMuerto.objects.select_related('pez').order_by('-fechaMuerte')
    error = None

    if request.method == 'POST':
        pez_id = request.POST.get('pezId')
        motivo = request.POST.get('motivo')

        if not pez_id or not motivo:
            error = "Debes seleccionar un pez y un motivo."
        else:
            pez = get_object_or_404(Pez, id=pez_id)
            pez.estado = 'Muerto'
            pez.motivo_muerte = motivo
            pez.save()
            PezMuerto.objects.create(pez=pez, motivo=motivo)
            return redirect('registrar_muerte')

    return render(request, 'acuiapp/registrar_muerte.html', {
        'peces': peces,
        'motivos': MOTIVOS_MUERTE_DICT,
        'muertos': muertos,
        'error': error
    })

def listarPecesMuertos(request):
    pilaMuertos = PezMuerto.objects.select_related('pez').order_by('-fechaMuerte')
    return render(request, 'acuiapp/listarMuertos.html', {'pilaMuertos': pilaMuertos})

def registrarMotivoMuerte(request):
    error = None
    peces_muertos = Pez.objects.filter(estado='Muerto').exclude(pezmuerte__isnull=False)

    if request.method == 'POST':
        pez_id = request.POST.get('pezId')
        motivo = request.POST.get('motivo')

        if pez_id and motivo:
            pez = get_object_or_404(Pez, id=pez_id)
            if not PezMuerto.objects.filter(pez=pez).exists():
                PezMuerto.objects.create(pez=pez, motivo=motivo)
                return redirect('historialMuertes')
            else:
                error = 'Este pez ya fue registrado como muerto.'
        else:
            error = 'Completa todos los campos.'

    return render(request, 'acuiapp/registrarMotivo.html', {
        'peces': peces_muertos,
        'motivos': MOTIVOS_MUERTE_DICT,
        'error': error
    })

def historialMuertes(request):
    pila = PezMuerto.objects.select_related('pez').order_by('-fechaMuerte')
    return render(request, 'acuiapp/historialMuertes.html', {'pilaMuertos': pila})

# Exportación
def colaExportacion(request):
    # Filtra los peces que están listos para exportar y los ordena por prioridad y peso
    peces_en_cola = Pez.objects.filter(estado='Listo para exportar').order_by('prioridad', '-peso')

    return render(request, 'acuiapp/colaExportacion.html', {
        'cola': peces_en_cola
    })

def marcar_para_exportacion(request, pez_id):
    pez = get_object_or_404(Pez, id=pez_id)
    pez.estado = 'Listo para exportar'
    pez.save()
    messages.success(request, f'El pez "{pez.especie}" fue marcado para exportación.')
    return redirect('listarPeces')

def historialExportaciones(request):
    # Obtener todos los registros ordenados por fecha descendente
    historial = RegistroExportacion.objects.all().order_by('-fecha')

    return render(request, 'acuiapp/historialExportaciones.html', {
        'historial': historial
    })

def exportar_peces(request):
    if request.method == 'POST':
        especie = request.POST['especie']
        cantidad = int(request.POST['cantidad'])
        destino = request.POST['destino']
        fecha = datetime.now()

        # Filtrar peces que están listos para exportar y no están muertos
        peces_exportables = Pez.objects.filter(especie=especie, estado="Listo para exportar")[:cantidad]

        if not peces_exportables or len(peces_exportables) < cantidad:
            messages.error(request, "No hay suficientes peces vivos y listos para exportar.")
            return redirect('cola_exportacion')

        # Actualizar estado de los peces exportados
        for pez in peces_exportables:
            pez.estado = "Exportado"
            pez.save()

        # Registrar en el historial
        HistorialExportacion.objects.create(
            especie=especie,
            cantidad=cantidad,
            destino=destino,
            fecha=fecha
        )

        # Guardar en archivo JSON
        try:
            with open("datos/historial_exportacion.json", "r", encoding="utf-8") as f:
                datos = json.load(f)
        except FileNotFoundError:
            datos = []

        nuevo = {
            "especie": especie,
            "cantidad": cantidad,
            "destino": destino,
            "fecha": fecha.strftime("%Y-%m-%d %H:%M:%S")
        }
        datos.insert(0, nuevo)

        with open("datos/historial_exportacion.json", "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)

        messages.success(request, f"{cantidad} peces exportados correctamente.")
        return redirect('historial_exportacion')

    return render(request, 'acuiapp/cola_exportacion.html')

def cola_exportacion_view(request):
    cola = Pez.objects.filter(estado='Listo para exportar').order_by('prioridad', '-peso', 'especie')
    return render(request, 'acuiapp/cola_exportacion.html', {'cola': cola})

def exportar_pez(request, pez_id):
    if request.method == "POST":
        pez = get_object_or_404(Pez, id=pez_id)
        destino = request.POST.get("destino", "Desconocido")

        # Actualizar estado del pez
        pez.estado = "Exportado"
        pez.save()

        # Crear registro para JSON
        registro = {
            "especie": pez.especie,
            "cantidad": 1,
            "destino": destino,
            "fecha": now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # Guardar en archivo JSON
        json_path = os.path.join(settings.BASE_DIR, 'datos', 'historial_exportacion.json')
        os.makedirs(os.path.dirname(json_path), exist_ok=True)

        if os.path.exists(json_path):
            with open(json_path, 'r', encoding='utf-8') as f:
                historial = json.load(f)
        else:
            historial = []

        historial.insert(0, registro)

        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(historial, f, indent=4, ensure_ascii=False)

        #Guardar también en el modelo RegistroExportacion
        RegistroExportacion.objects.create(
            especie=pez.especie,
            cantidad=1,
            destino=destino
        )

        return redirect('confirmacion_exportacion')

    return redirect("menuPrincipal")


def confirmacion_exportacion(request):
    return render(request, 'acuiapp/confirmacion_exportacion.html')

# Control de temperatura de estanques
def controlTemperatura(request):
    estanques = Estanque.objects.all()
    datos = []
    for estanque in estanques:
        alerta = estanque.temperatura < estanque.minimoIdeal or estanque.temperatura > estanque.maximoIdeal
        datos.append({
            'nombre': estanque.nombre,
            'actual': estanque.temperatura,
            'rango': f"{estanque.minimoIdeal} - {estanque.maximoIdeal}",
            'alerta': alerta
        })
    return render(request, 'acuiapp/temperaturaEstanques.html', {'datos': datos})

# Vista alternativa para agregar estanques (si no usas clasificarPorAgua directamente)
def agregar_estanque(request):
    if request.method == 'POST':
        form = FormularioEstanque(request.POST)
        if form.is_valid():
            nombre = form.cleaned_data['nombre']
            tipoAgua = form.cleaned_data['tipoAgua']

            if Estanque.objects.filter(nombre=nombre, tipoAgua=tipoAgua).exists():
                messages.error(request, "Ya existe un estanque con ese nombre y tipo.")
            else:
                form.save()
                messages.success(request, "Estanque agregado correctamente.")
            return redirect('clasificarPorAgua')
    else:
        form = FormularioEstanque()
    return render(request, 'acuiapp/agregar_estanque.html', {'form': form})

def distribucion_estanques(request):
    estanques_dulce = Estanque.objects.filter(tipoAgua='Dulce')
    estanques_salada = Estanque.objects.filter(tipoAgua='Salada')

    agrupacion_dulce = {
        estanque: Pez.objects.filter(estanque=estanque, estado__in=["Vivo", "Listo para exportar"])
        for estanque in estanques_dulce
    }

    agrupacion_salada = {
        estanque: Pez.objects.filter(estanque=estanque, estado__in=["Vivo", "Listo para exportar"])
        for estanque in estanques_salada
    }

    return render(request, 'acuiapp/distribucionEstanques.html', {
        'agrupacion_dulce': agrupacion_dulce,
        'agrupacion_salada': agrupacion_salada
    })


def reasignacion_estanques(request):
    especie = request.GET.get('especie')
    tamano = request.GET.get('tamano')

    if request.method == 'POST':
        form = ReasignacionForm(request.POST)
        if form.is_valid():
            pez = form.cleaned_data['pez']
            nuevo_estanque = form.cleaned_data['nuevo_estanque']
            pez.estanque = nuevo_estanque
            pez.destino = nuevo_estanque.nombre 
            pez.save()
            return redirect('reasignacionEstanque')

    else:
        form = ReasignacionForm(especie=especie, tamano=tamano)

    peces = Pez.objects.filter(estado='Vivo')
    estanques = Estanque.objects.all()

    return render(request, 'acuiapp/reasignarEstanque.html', {

        'form': form,
        'peces': peces,
        'estanques': estanques,
        'especie': especie,
        'tamano': tamano
    })
# --- Vista de Registro de Usuarios ---
class SignUpView(CreateView):
    form_class = RegistroForm
    success_url = reverse_lazy('login') # Al terminar, redirigir al login
    template_name = 'registration/signup.html'

    def form_valid(self, form):
        # Opcional: Aquí podrías añadir lógica extra antes de guardar,
        # como asignar un grupo de permisos por defecto.
        response = super().form_valid(form)
        # Podrías loguear al usuario directamente aquí si quisieras,
        # pero por seguridad es mejor que se logueen manualmente después.
        return response
