"""
Configuración de URLs del proyecto tienda_online.
Incluye las rutas de administración, autenticación (login/logout)
y las URLs de la aplicación productos.
"""

from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Panel de administración de Django
    path('admin/', admin.site.urls),

    # Vistas de autenticación (inicio y cierre de sesión)
    path('accounts/login/', auth_views.LoginView.as_view(), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),

    # URLs de la aplicación productos (raíz del sitio)
    path('', include('productos.urls')),
]
