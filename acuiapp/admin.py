from django.contrib import admin
from .models import Pez, Estanque, PezMuerto, RegistroExportacion

admin.site.register(Pez)
admin.site.register(Estanque)
admin.site.register(PezMuerto)
admin.site.register(RegistroExportacion)