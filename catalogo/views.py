from django.shortcuts import render, get_object_or_404
from django.db.models import Count, Avg, Max, Min, Sum
from .models import Autor, Editorial, Libro, Prestamo
from django.db import transaction
from django.contrib.auth import get_user_model
from django.http import HttpResponse
from django.utils import timezone

def principal(request):
    libros = Libro.objects.all()
    context = {
        'libros': libros,
    }
    return render(request, 'catalogo/principal.html', context)

def estadisticas(request):
    #Añadir aggregate -->Dict para todos los libros
    resumen_general = Libro.objects.aggregate(
        total_libros=Count('id'),
        precio_promedio=Avg('precio'),
        precio_maximo=Max('precio'),
        precio_minimo=Min('precio'),
        total_paginas=Sum('paginas')
    )

    #Añadir annotate para el precio medio de libros por autor
    autores_stats = Autor.objects.annotate(
        num_libros=Count('libros'),
        media_precio=Avg('libros__precio')
    )

    context = {
        'resumen': resumen_general,
        'autores': autores_stats,
    }
    return render(request, 'catalogo/estadisticas.html', context)

def editoriales(request):
    editoriales= Editorial.objects.annotate(total_libros=Count("libros"))
    return render(request, 'catalogo/editoriales.html', {'editoriales': editoriales})

def editorial(request, pk):
    editorial=  get_object_or_404(Editorial, pk=pk)

    return render(request, 'catalogo/editorial.html', {'editorial': editorial})

def libro(request, pk):
    libro=  get_object_or_404(Libro, pk=pk)
    
    return render(request, 'catalogo/libro.html', {'libro': libro})

def autor(request, pk):
    autor=  get_object_or_404(Autor, pk=pk)
    
    return render(request, 'catalogo/autor.html', {'autor': autor})

def libroeditorial(request):
    libros_editorial= Libro.objects.select_related("editorial")
    libros_autores= Libro.objects.prefetch_related("autores")
    return render(request, 'catalogo/libroeditorial.html', {'libros_editorial': libros_editorial, 'libros_autores': libros_autores})

def lista_editoriales(request): #ej15 apartado 06
    pass

def prestar_libro(request, libro_id, usuario):
    with transaction.atomic():
        libro= Libro.objects.select_for_update().get(pk=libro_id)
        if not libro.disponible:
            raise ValueError("El libro no está disponible")

        usuario= get_user_model().objects.get(pk=usuario)
        prestamo= Prestamo.objects.create(
            libro= libro, 
            usuario= usuario,
        )

        libro.disponible= False
        libro.save(update_fields=["disponible"])
        return render(request, 'catalogo/prestamo.html', {'prestamo':prestamo})

def devolver_libro(request, prestamo_id):
    with transaction.atomic():
        prestamo = Prestamo.objects.select_for_update().get(pk=prestamo_id)
        if prestamo.fecha_devolucion is not None:
            raise ValueError("El préstamo ya fue devuelto")

        prestamo.fecha_devolucion = timezone.now()
        prestamo.save(update_fields=["fecha_devolucion"])
        prestamo.libro.disponible = True
        prestamo.libro.save(update_fields=["disponible"])
        return render(request, 'catalogo/devolver.html', {'prestamo':prestamo})
