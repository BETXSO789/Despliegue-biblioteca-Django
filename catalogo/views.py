from django.shortcuts import render, get_object_or_404
from django.db.models import Count, Avg, Max, Min, Sum
from .models import Autor, Editorial, Libro, Prestamo, Participacion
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
    return render(request, 'catalogo/edito riales.html', {'editoriales': editoriales})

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


# Parte C. Operaciones CRUD
from datetime import date
from django.db.models.deletion import ProtectedError

# 1. Crear una editorial y dos autores
def crear_editorial_y_autores():
    editorial, _ = Editorial.objects.get_or_create(
        nombre="Editorial Virgulilla",
        defaults={
            "email": "Alexis@virgulilla.es",
            "sitio_web": "https://www.virgulilla.es",
            "activa": True,
        },
    )

    autor1, _ = Autor.objects.get_or_create(
        nombre="Federico",
        apellidos="García Lorca",
        defaults={
            "fecha_nacimiento": date(1909, 3, 6),
            "nacionalidad": "Esp",
        },
    )

    autor2, _ = Autor.objects.get_or_create(
        nombre="Carmen",
        apellidos="Martín Gaite",
        defaults={
            "fecha_nacimiento": date(1960, 8, 2),
            "nacionalidad": "Esp",
        },
    )

    return editorial, autor1, autor2


# 2. Crear tres libros y asignarles sus autores
def crear_libros_con_autores(editorial, autor1, autor2):
    libro1, _ = Libro.objects.get_or_create(
        isbn="9781234567890",
        defaults={
            "titulo": "La bola negra",
            "sinopsis": "Hoy es martes, noches de casino",
            "fecha_publicacion": date(2026, 10, 10),
            "paginas": 127,
            "precio": 22.5,
            "disponible": True,
            "genero": Libro.Genero.NOVELA,
            "dificultad": Libro.Dificultad.INTERMEDIA,
            "editorial": editorial,
        },
    )

    libro2, _ = Libro.objects.get_or_create(
        isbn="9780987654321",
        defaults={
            "titulo": "El cuarto de atrás",
            "sinopsis": "La autora sufre de esquizofrenia severa",
            "fecha_publicacion": date(1980, 1, 1),
            "paginas": 111,
            "precio": 20.7,
            "disponible": True,
            "genero": Libro.Genero.NOVELA,
            "dificultad": Libro.Dificultad.BASICA,
            "editorial": editorial,
        },
    )

    libro3, _ = Libro.objects.get_or_create(
        isbn="9787777777777",
        defaults={
            "titulo": "Poeta en Nueva York",
            "sinopsis": "Pues digo yo, que será de un poeta en Nueva York.",
            "fecha_publicacion": date(1944, 9, 5),
            "paginas": 99,
            "precio": 19.5,
            "disponible": True,
            "genero": Libro.Genero.NOVELA,
            "dificultad": Libro.Dificultad.INTERMEDIA,
            "editorial": editorial,
        },
    )

    # Asignar autores
    Participacion.objects.get_or_create(
        libro=libro1,
        autor=autor1,
        defaults={"funcion": Participacion.Funcion.PRINCIPAL},
    )
    Participacion.objects.get_or_create(
        libro=libro1,
        autor=autor2,
        defaults={"funcion": Participacion.Funcion.COAUTOR},
    )
    Participacion.objects.get_or_create(
        libro=libro2,
        autor=autor2,
        defaults={"funcion": Participacion.Funcion.PRINCIPAL},
    )
    Participacion.objects.get_or_create(
        libro=libro3,
        autor=autor1,
        defaults={"funcion": Participacion.Funcion.PRINCIPAL},
    )
    

    return [libro1, libro2, libro3]


# 3. Recuperar un libro por su ISBN
def obtener_libro_por_isbn(isbn):
    try:
        return Libro.objects.get(isbn=isbn)
    except Libro.DoesNotExist:
        return None


# 4. Modificar el precio de un libro
def modificar_precio_libro(isbn, nuevo_precio):
    libro = obtener_libro_por_isbn(isbn)
    if libro is None:
        return None
    libro.precio = nuevo_precio
    libro.save(update_fields=["precio"])
    return libro


# 5. Eliminar un libro que no tenga préstamos asociados
def eliminar_libro_sin_prestamos(isbn):
    libro = obtener_libro_por_isbn(isbn)
    if libro is None:
        return False, "No existe ningún libro con ese ISBN."

    if libro.prestamos.exists():
        return False, f"No se puede eliminar '{libro.titulo}' porque tiene préstamos asociados."

    try:
        titulo = libro.titulo
        libro.delete()
        return True, f"Libro '{titulo}' eliminado correctamente."
    except ProtectedError:
        return False, "No se puede eliminar el libro por protección de clave foránea."

'''
    #CRUD PARA LA SHELL
from catalogo.views import (
    crear_editorial_y_autores,
    crear_libros_con_autores,
    obtener_libro_por_isbn,
    modificar_precio_libro,
    eliminar_libro_sin_prestamos,
)

# 1. Crear editorial y autores
editorial, autor1, autor2 = crear_editorial_y_autores()

# 2. Crear los 3 libros y vincular sus autores
libros = crear_libros_con_autores(editorial, autor1, autor2)

# 3. Buscar un libro por ISBN
libro = obtener_libro_por_isbn("9787777777777")
print(libro, "-> Autores:", list(libro.autores.all()))

# 4. Actualizar su precio
libro_actualizado = modificar_precio_libro("9787777777777", 25)
print("Nuevo precio:", libro_actualizado.precio)

# 5. Eliminar un libro sin préstamos
exito, mensaje = eliminar_libro_sin_prestamos("9781234567890")
print(mensaje)
'''

# Parte D. Consultas ORM
def consultas_orm(request): 
    # 1. Libros disponibles ordenados por título 
    libros_disponibles = Libro.objects.filter(disponible=True).order_by("titulo") 
    # 2. Búsqueda por título
    busqueda = request.GET.get('q', '') 
    libros_buscados = None 
    if busqueda: libros_buscados = Libro.objects.filter(titulo__icontains=busqueda) 
    # 3. Libros de una editorial concreta (ejemplo con la primera editorial registrada) 
    editorial_seleccionada = Editorial.objects.first() 
    libros_editorial = Libro.objects.filter(editorial=editorial_seleccionada) if editorial_seleccionada else [] 
    # 4. Libros escritos por un autor determinado (ejemplo con el primer autor) 
    autor_seleccionado = Autor.objects.first() 
    libros_autor = Libro.objects.filter(autores=autor_seleccionado) if autor_seleccionado else []
    # 5. Precio medio global (aggregate devuelve un diccionario)
    stats_precio = Libro.objects.aggregate(media=Avg("precio")) 
    # 6. Número de libros por editorial (annotate añade 'num_libros' a cada fila) 
    editoriales_con_conteo = Editorial.objects.annotate(num_libros=Count("libros")) 
    # 7. Préstamos activos (sin fecha de devolución) 
    prestamos_activos = Prestamo.objects.filter(fecha_devolucion__isnull=True) 
    context = {
        'libros_disponibles': libros_disponibles, 
        'busqueda': busqueda, 
        'libros_buscados': libros_buscados, 
        'editorial_seleccionada': editorial_seleccionada, 
        'libros_editorial': libros_editorial, 
        'autor_seleccionado': autor_seleccionado, 
        'libros_autor': libros_autor, 
        'precio_medio': stats_precio['media'], 
        'editoriales': editoriales_con_conteo, 
        'prestamos_activos': prestamos_activos, 
        }
    return render(request, 'catalogo/consultas.html', context)