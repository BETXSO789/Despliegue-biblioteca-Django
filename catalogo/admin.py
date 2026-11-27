from django.contrib import admin
from .models import Autor, Editorial, Libro, Participacion, Prestamo, Perfil
# Register your models here.
admin.site.site_header = "Cabeza"
admin.site.register(Autor)

@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):
    list_display = ("titulo", "isbn", "precio", "disponible", "editorial")
    list_filter = ("disponible", "editorial")
    search_fields = ("titulo", "isbn", "autores__nombre")
    ordering = ("isbn",)
    list_per_page = 20

admin.site.register(Editorial)
admin.site.register(Participacion)
admin.site.register(Prestamo)
admin.site.register(Perfil)