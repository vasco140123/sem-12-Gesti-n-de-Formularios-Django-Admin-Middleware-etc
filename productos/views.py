"""
Vistas de la aplicación productos.
Incluye vistas públicas (listado, detalle), vistas protegidas (crear, editar, eliminar),
registro de usuario con inicio de sesión automático y panel de usuario.
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages

from .models import Producto, Categoria
from .forms import BusquedaProductoForm, ProductoForm, CategoriaForm


def lista_productos(request):
    """
    Vista pública que muestra el listado de productos.
    Permite filtrar mediante el formulario de búsqueda (parámetros GET).
    """
    form = BusquedaProductoForm(request.GET or None)
    productos = Producto.objects.all()

    if form.is_valid():
        # Filtrar por nombre si se proporcionó
        nombre = form.cleaned_data.get('nombre')
        if nombre:
            productos = productos.filter(nombre__icontains=nombre)

        # Filtrar por categoría si se seleccionó
        categoria = form.cleaned_data.get('categoria')
        if categoria:
            productos = productos.filter(categoria=categoria)

        # Filtrar por precio mínimo si se proporcionó
        precio_min = form.cleaned_data.get('precio_min')
        if precio_min is not None:
            productos = productos.filter(precio__gte=precio_min)

        # Filtrar por precio máximo si se proporcionó
        precio_max = form.cleaned_data.get('precio_max')
        if precio_max is not None:
            productos = productos.filter(precio__lte=precio_max)

    contexto = {
        'productos': productos,
        'form': form,
    }
    return render(request, 'productos/lista_productos.html', contexto)


def detalle_producto(request, pk):
    """
    Vista pública que muestra el detalle de un producto específico.
    Retorna 404 si el producto no existe.
    """
    producto = get_object_or_404(Producto, pk=pk)
    contexto = {
        'producto': producto,
    }
    return render(request, 'productos/detalle_producto.html', contexto)


@login_required
def crear_producto(request):
    """
    Vista protegida para crear un nuevo producto.
    GET: muestra el formulario vacío.
    POST: valida y guarda el producto; redirige al listado con mensaje de éxito.
    """
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, '¡Producto creado exitosamente!')
            return redirect('productos:lista')
        else:
            messages.error(request, 'Error al crear el producto. Revisa los datos ingresados.')
    else:
        form = ProductoForm()

    contexto = {
        'form': form,
    }
    return render(request, 'productos/crear_producto.html', contexto)


@login_required
def editar_producto(request, pk):
    """
    Vista protegida para editar un producto existente.
    GET: muestra el formulario con los datos actuales del producto.
    POST: valida y actualiza el producto; redirige al listado con mensaje de éxito.
    """
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, '¡Producto actualizado exitosamente!')
            return redirect('productos:lista')
        else:
            messages.error(request, 'Error al actualizar el producto. Revisa los datos ingresados.')
    else:
        form = ProductoForm(instance=producto)

    contexto = {
        'form': form,
        'producto': producto,
    }
    return render(request, 'productos/editar_producto.html', contexto)


@login_required
def eliminar_producto(request, pk):
    """
    Vista protegida para eliminar un producto.
    GET: muestra la página de confirmación.
    POST: elimina el producto y redirige al listado con mensaje de éxito.
    """
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'POST':
        nombre_producto = producto.nombre
        producto.delete()
        messages.success(request, f'El producto "{nombre_producto}" fue eliminado correctamente.')
        return redirect('productos:lista')

    contexto = {
        'producto': producto,
    }
    return render(request, 'productos/eliminar_producto.html', contexto)


def registro_usuario(request):
    """
    Vista para registrar un nuevo usuario.
    GET: muestra el formulario de registro vacío.
    POST: valida, crea el usuario, inicia sesión automáticamente
          y redirige al listado de productos.
    """
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            # Iniciar sesión automáticamente después del registro
            login(request, usuario)
            messages.success(request, f'¡Bienvenido/a, {usuario.username}! Tu cuenta fue creada exitosamente.')
            return redirect('productos:lista')
        else:
            messages.error(request, 'Error en el registro. Por favor, corrige los errores indicados.')
    else:
        form = UserCreationForm()

    contexto = {
        'form': form,
    }
    return render(request, 'registration/registro.html', contexto)


@login_required
def panel_usuario(request):
    """
    Vista del panel de usuario (Dashboard).
    
    Muestra estadísticas generales y últimos productos agregados.
    """
    total_productos = Producto.objects.count()
    total_categorias = Categoria.objects.count()
    productos_disponibles = Producto.objects.filter(disponible=True).count()
    productos_sin_stock = Producto.objects.filter(stock=0).count()
    
    ultimos_productos = Producto.objects.select_related('categoria').order_by('-fecha_creacion')[:5]
    
    context = {
        'total_productos': total_productos,
        'total_categorias': total_categorias,
        'productos_disponibles': productos_disponibles,
        'productos_sin_stock': productos_sin_stock,
        'ultimos_productos': ultimos_productos,
        'usuario': request.user,
    }
    
    return render(request, 'productos/panel_usuario.html', context)


@login_required
def crear_categoria(request):
    """
    Vista protegida para crear una nueva categoría.
    """
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            categoria = form.save()
            messages.success(request, f'¡La categoría "{categoria.nombre}" fue creada con éxito!')
            return redirect('productos:panel')
        else:
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
    else:
        form = CategoriaForm()
        
    return render(request, 'productos/crear_categoria.html', {'form': form})
