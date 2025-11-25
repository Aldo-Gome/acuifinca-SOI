from django import forms
from .models import Pez, Estanque
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class FormularioPez(forms.ModelForm):
    class Meta:
        model = Pez
        fields = ['id', 'especie', 'edad', 'peso', 'estanque']  # ← sin 'estado'
        labels = {
            'id': 'ID del pez',
            'especie': 'Especie',
            'edad': 'Edad',
            'peso': 'Peso',
            'estanque': 'Estanque asociado',
        }
        widgets = {
            'id': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ej. 101'}),
            'especie': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Tilapia'}),
            'edad': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Edad en meses'}),
            'peso': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Peso en kg'}),
            'estanque': forms.Select(attrs={'class': 'form-control'}),
        }

class FormularioEditarPez(forms.ModelForm):
    class Meta:
        model = Pez
        fields = ['edad', 'peso']  # Solo estos dos campos serán editables
        labels = {
            'edad': 'Edad',
            'peso': 'Peso',
        }
        widgets = {
            'edad': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Edad en meses'}),
            'peso': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Peso en kg'}),
        }

class FormularioEstanque(forms.ModelForm):
    class Meta:
        model = Estanque
        fields = ['nombre', 'tipoAgua', 'temperatura', 'minimoIdeal', 'maximoIdeal']
        labels = {
            'nombre': 'Nombre del estanque',
            'tipoAgua': 'Tipo de agua',
            'temperatura': 'Temperatura actual',
            'minimoIdeal': 'Temperatura mínima ideal',
            'maximoIdeal': 'Temperatura máxima ideal',
        }
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Estanque A'}),
            'tipoAgua': forms.Select(attrs={'class': 'form-control'}),
            'temperatura': forms.NumberInput(attrs={'class': 'form-control'}),
            'minimoIdeal': forms.NumberInput(attrs={'class': 'form-control'}),
            'maximoIdeal': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class FormularioMuertePez(forms.ModelForm):
    class Meta:
        model = Pez
        fields = ['motivo_muerte']
        labels = {
            'motivo_muerte': 'Motivo de la muerte',
        }
        widgets = {
            'motivo_muerte': forms.Select(attrs={'class': 'form-control'}),
        }

class FormularioRegistroMuerte(forms.ModelForm):
    class Meta:
        model = Pez
        fields = ['motivo_muerte']
        labels = {
            'motivo_muerte': 'Motivo de la muerte',
        }
        widgets = {
            'motivo_muerte': forms.Select(attrs={'class': 'form-select'}),
        }

class ReasignacionForm(forms.Form):
    pez = forms.ModelChoiceField(
        queryset=Pez.objects.none(),  # se define dinámicamente
        label="Selecciona el pez",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    nuevo_estanque = forms.ModelChoiceField(
        queryset=Estanque.objects.all(),
        label="Nuevo estanque",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        especie = kwargs.pop('especie', None)
        tamano = kwargs.pop('tamano', None)
        super().__init__(*args, **kwargs)

        peces = Pez.objects.filter(estado='Vivo')

        if especie:
            peces = peces.filter(especie=especie)

        if tamano:
            if tamano == 'Pequeño':
                peces = peces.filter(peso__lt=1)
            elif tamano == 'Mediano':
                peces = peces.filter(peso__gte=1, peso__lt=5)
            elif tamano == 'Grande':
                peces = peces.filter(peso__gte=5)

        self.fields['pez'].queryset = peces


class RegistroForm(UserCreationForm):
    email = forms.EmailField(label="Correo Electrónico", required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ['username', 'email']
        labels = {
            'username': 'Nombre de Usuario',
        }
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'autofocus': True}),
        }

    # Traducir los mensajes de ayuda de las contraseñas
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field.help_text:
                field.help_text = field.help_text.replace('Your password must contain at least 8 characters.', 'La contraseña debe tener al menos 8 caracteres.')
                field.help_text = field.help_text.replace('The password can’t be too similar to your other personal information.', 'No puede ser muy similar a tu otra información personal.')
                field.help_text = field.help_text.replace('Your password must contain a mix of upper and lower case letters.', 'Debe contener letras mayúsculas y minúsculas.')
                field.help_text = field.help_text.replace('Your password must contain at least one number.', 'Debe contener al menos un número.')
                field.help_text = field.help_text.replace("Your password can't be a common password.", "No puede ser una contraseña común.")
