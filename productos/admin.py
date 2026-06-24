# Configuración del panel de administración de Django
# Este módulo personaliza la interfaz de administración para los modelos
# Categoria y Producto, incluyendo campos calculados, filtros y acciones masivas.

from django.contrib import admin
from .models import Categoria, Producto


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    """
    Configuración de administración para el modelo Categoria.

    Personaliza la vista de lista con campos relevantes, filtros
    por estado y fecha, y búsqueda por nombre y descripción.
    Incluye un campo calculado que muestra el total de productos
    asociados a cada categoría.
    """

    # Columnas visibles en la lista de categorías
    list_display = ('nombre', 'descripcion', 'activa', 'total_productos', 'fecha_creacion')

    # Filtros laterales para refinar la búsqueda
    list_filter = ('activa', 'fecha_creacion')

    # Campos habilitados para la barra de búsqueda
    search_fields = ('nombre', 'descripcion')

    @admin.display(description='Total Productos')
    def total_productos(self, obj):
        """
        Campo calculado que retorna la cantidad de productos
        asociados a esta categoría mediante la relación inversa.
        """
        return obj.productos.count()


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    """
    Configuración de administración para el modelo Producto.

    Organiza los campos en secciones lógicas (información del producto,
    inventario y fechas), incluye campos calculados como el valor del
    inventario, y provee acciones masivas para cambiar la disponibilidad
    de los productos seleccionados.
    """

    # Columnas visibles en la lista de productos
    list_display = (
        'nombre',
        'categoria',
        'precio',
        'stock',
        'disponible',
        'valor_inventario_display',
        'fecha_creacion',
    )

    # Filtros laterales para refinar la búsqueda
    list_filter = ('disponible', 'categoria', 'fecha_creacion')

    # Campos habilitados para la barra de búsqueda
    search_fields = ('nombre', 'descripcion')

    # Campos de solo lectura (no editables desde el admin)
    readonly_fields = ('fecha_creacion', 'fecha_actualizacion')

    # Optimización de consultas: precarga la categoría relacionada
    # para evitar consultas N+1 al mostrar la lista
    list_select_related = ('categoria',)

    # Organización de campos en secciones dentro del formulario de edición
    fieldsets = (
        ('Información del Producto', {
            'fields': ('nombre', 'descripcion', 'categoria', 'imagen'),
        }),
        ('Inventario', {
            'fields': ('precio', 'stock', 'disponible'),
        }),
        ('Fechas', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',),  # Sección colapsable por defecto
        }),
    )

    # Acciones masivas disponibles para los productos seleccionados
    actions = ['marcar_como_disponible', 'marcar_como_no_disponible']

    @admin.display(description='Valor Inventario', ordering='precio')
    def valor_inventario_display(self, obj):
        """
        Campo calculado que muestra el valor total del inventario
        para este producto (precio × stock) en formato de moneda.
        """
        return f'S/. {obj.precio * obj.stock}'

    @admin.action(description='Marcar como disponible')
    def marcar_como_disponible(self, request, queryset):
        """
        Acción masiva que marca todos los productos seleccionados
        como disponibles (disponible=True).
        """
        cantidad = queryset.update(disponible=True)
        self.message_user(
            request,
            f'{cantidad} producto(s) marcado(s) como disponible(s).'
        )

    @admin.action(description='Marcar como no disponible')
    def marcar_como_no_disponible(self, request, queryset):
        """
        Acción masiva que marca todos los productos seleccionados
        como no disponibles (disponible=False).
        """
        cantidad = queryset.update(disponible=False)
        self.message_user(
            request,
            f'{cantidad} producto(s) marcado(s) como no disponible(s).'
        )
