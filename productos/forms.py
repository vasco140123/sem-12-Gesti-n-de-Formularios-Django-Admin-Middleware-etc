"""
Formularios de la aplicación 'productos'.

Contiene dos formularios:
- ProductoForm: formulario basado en modelo (ModelForm) para crear y
  editar productos con validaciones personalizadas.
- BusquedaProductoForm: formulario clásico (Form) para búsqueda y
  filtrado avanzado de productos en la tienda.
"""

from decimal import Decimal

from django import forms
from django.core.exceptions import ValidationError

from .models import Categoria, Producto
from .utils import sanitize_input


class CategoriaForm(forms.ModelForm):
    """
    Formulario basado en modelo para crear categorías.
    """
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion', 'activa']
        labels = {
            'nombre': 'Nombre de la categoría',
            'descripcion': 'Descripción (opcional)',
            'activa': 'Categoría activa',
        }
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Electrónica'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'activa': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class ProductoForm(forms.ModelForm):
    """
    Formulario basado en modelo para crear y editar productos.

    Incluye validaciones personalizadas para nombre, precio y stock,
    además de validación cruzada entre campos (disponible vs stock).
    Aplica saneamiento de entrada para prevenir XSS.
    """

    class Meta:
        model = Producto
        fields = ['nombre', 'descripcion', 'precio', 'stock', 'categoria', 'disponible']

        # Etiquetas en español para cada campo
        labels = {
            'nombre': 'Nombre del producto',
            'descripcion': 'Descripción',
            'precio': 'Precio (S/.)',
            'stock': 'Cantidad en stock',
            'categoria': 'Categoría',
            'disponible': 'Disponible para la venta',
        }

        # Widgets con clases CSS de Bootstrap para el estilo visual
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre del producto',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describa el producto',
            }),
            'precio': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': '0.00',
            }),
            'stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0',
            }),
            'categoria': forms.Select(attrs={
                'class': 'form-control',
            }),
            'disponible': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def clean_nombre(self):
        """
        Valida y sanea el nombre del producto.

        - Debe tener al menos 3 caracteres.
        - Se aplica sanitize_input() para prevenir XSS.
        """
        nombre = self.cleaned_data.get('nombre', '')

        # Sanear la entrada del usuario
        nombre = sanitize_input(nombre)

        # Validar longitud mínima
        if len(nombre) < 3:
            raise ValidationError(
                'El nombre del producto debe tener al menos 3 caracteres.'
            )

        return nombre

    def clean_precio(self):
        """
        Valida que el precio sea positivo y no exceda el máximo permitido.

        - Debe ser mayor a 0.
        - No debe superar S/. 99,999.99.
        """
        precio = self.cleaned_data.get('precio')

        if precio is not None:
            if precio <= 0:
                raise ValidationError(
                    'El precio debe ser mayor a S/. 0.00.'
                )
            if precio > Decimal('99999.99'):
                raise ValidationError(
                    'El precio no puede superar S/. 99,999.99.'
                )

        return precio

    def clean_stock(self):
        """
        Valida que el stock no sea negativo.

        Aunque PositiveIntegerField ya lo controla a nivel de modelo,
        esta validación ofrece un mensaje de error más amigable.
        """
        stock = self.cleaned_data.get('stock')

        if stock is not None and stock < 0:
            raise ValidationError(
                'El stock no puede ser un valor negativo.'
            )

        return stock

    def clean(self):
        """
        Validación cruzada entre campos.

        Si el producto está marcado como disponible, debe tener
        stock mayor a 0 para poder venderse.
        """
        cleaned_data = super().clean()
        disponible = cleaned_data.get('disponible')
        stock = cleaned_data.get('stock')

        # Validación cruzada: disponible requiere stock > 0
        if disponible and stock is not None and stock == 0:
            raise ValidationError(
                'Un producto disponible debe tener stock mayor a 0.'
            )

        return cleaned_data


class BusquedaProductoForm(forms.Form):
    """
    Formulario clásico (no basado en modelo) para buscar y filtrar productos.

    Permite filtrar por término de búsqueda, categoría, rango de precio
    y disponibilidad. Este es el formulario clásico requerido por la práctica.
    """

    # Término de búsqueda libre
    termino = forms.CharField(
        max_length=100,
        required=False,
        label='Buscar producto',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por nombre o descripción...',
        }),
    )

    # Filtro por categoría (desplegable)
    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.all(),
        required=False,
        empty_label='Todas las categorías',
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
    )

    # Filtro por precio mínimo
    precio_min = forms.DecimalField(
        required=False,
        min_value=0,
        label='Precio mínimo',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': '0.00',
        }),
    )

    # Filtro por precio máximo
    precio_max = forms.DecimalField(
        required=False,
        min_value=0,
        label='Precio máximo',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': '99999.99',
        }),
    )

    # Mostrar solo productos disponibles
    solo_disponibles = forms.BooleanField(
        required=False,
        initial=True,
        label='Solo productos disponibles',
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
        }),
    )

    def clean(self):
        """
        Validación cruzada de rango de precios.

        Verifica que el precio mínimo no sea mayor al precio máximo
        cuando ambos valores están proporcionados.
        """
        cleaned_data = super().clean()
        precio_min = cleaned_data.get('precio_min')
        precio_max = cleaned_data.get('precio_max')

        # Validar coherencia del rango de precios
        if precio_min is not None and precio_max is not None:
            if precio_min > precio_max:
                raise ValidationError(
                    'El precio mínimo no puede ser mayor al precio máximo.'
                )

        return cleaned_data
