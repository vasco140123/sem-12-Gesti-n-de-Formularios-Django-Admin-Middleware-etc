"""
Modelos de la aplicación 'productos'.

Define las entidades principales de la tienda en línea:
- Categoria: agrupa los productos por tipo.
- Producto: representa un artículo en venta con precio, stock y disponibilidad.
"""

from django.db import models


class Categoria(models.Model):
    """
    Modelo que representa una categoría de productos.

    Cada categoría agrupa productos relacionados y puede estar
    activa o inactiva para controlar su visibilidad en la tienda.
    """

    # Nombre único de la categoría
    nombre = models.CharField(max_length=100, unique=True)

    # Descripción opcional de la categoría
    descripcion = models.TextField(blank=True)

    # Indica si la categoría está activa en la tienda
    activa = models.BooleanField(default=True)

    # Fecha de creación automática (no editable)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']

    def __str__(self):
        """Retorna el nombre de la categoría como representación en texto."""
        return self.nombre


class Producto(models.Model):
    """
    Modelo que representa un producto en venta.

    Contiene la información principal del artículo: nombre, descripción,
    precio en soles (S/.), stock disponible y su categoría asociada.
    """

    # Nombre del producto
    nombre = models.CharField(max_length=200)

    # Descripción detallada del producto
    descripcion = models.TextField()

    # Precio en soles peruanos (S/.)
    precio = models.DecimalField(max_digits=10, decimal_places=2)

    # Cantidad disponible en inventario
    stock = models.PositiveIntegerField(default=0)

    # Relación con la categoría a la que pertenece el producto
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.CASCADE,
        related_name='productos',
    )

    # Indica si el producto está disponible para la venta
    disponible = models.BooleanField(default=True)

    # Fecha de creación automática (no editable)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    # Fecha de última actualización automática
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['-fecha_creacion']

    def __str__(self):
        """Retorna el nombre y precio del producto como representación en texto."""
        return f'{self.nombre} - S/. {self.precio}'

    @property
    def valor_inventario(self):
        """
        Calcula el valor total del inventario para este producto.

        Retorna el resultado de multiplicar el precio unitario
        por la cantidad en stock.
        """
        return self.precio * self.stock
