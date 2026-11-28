"""
URL configuration for Biblioteca project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.principal, name='principal'),
    path('estadisticas/', views.estadisticas, name='estadisticas'), #Para los annotate y aggregate añadidos
    path('editoriales', views.editoriales, name='editoriales'),
    path('editorial/<int:pk>', views.editorial, name='editorial'),
    path('libro/<int:pk>', views.libro, name='libro'),
    path('autor/<int:pk>', views.autor, name='autor'),
    path('libroeditorial/', views.libroeditorial, name='libroeditorial'),
    path('prestamo/<int:libro_id>/<int:usuario>', views.prestar_libro, name='prestar_libro'),
    path('devolver/<int:prestamo_id>', views.devolver_libro, name='devolver_libro'),
    path('consultas/', views.consultas_orm, name='consultas_orm'),
]