"""
Configuración de URLs de la aplicación productos.
Define las rutas para listado, detalle, creación, edición,
eliminación de productos, registro de usuario y panel de usuario.
"""

from django.urls import path
from . import views

# Espacio de nombres para evitar conflictos con otras aplicaciones
app_name = 'productos'

urlpatterns = [
    # --- Vistas públicas ---
    path('', views.lista_productos, name='lista'),
    path('<int:pk>/', views.detalle_producto, name='detalle'),

    # --- Vistas protegidas (requieren autenticación) ---
    path('crear/', views.crear_producto, name='crear'),
    path('categoria/crear/', views.crear_categoria, name='crear_categoria'),
    path('<int:pk>/editar/', views.editar_producto, name='editar'),
    path('<int:pk>/eliminar/', views.eliminar_producto, name='eliminar'),

    # --- Registro y panel de usuario ---
    path('registro/', views.registro_usuario, name='registro'),
    path('panel/', views.panel_usuario, name='panel'),
]
