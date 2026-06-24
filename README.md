# Guía Práctica Semana 12 - Desarrollo de Aplicaciones Web

**Asignatura:** Desarrollo de Aplicaciones Web (IS093A)
**Estudiante:** Ramos Mercado Vasco Qori
**Fecha:** 24.06.2026
**Tema:** Gestión de Formularios, Django Admin, Middleware, Sesiones, Autenticación y Autorización

---

## 1. Introducción

En este proyecto se ha desarrollado un sistema backend para una **Tienda Online**, utilizando el framework **Django 5.x**. El objetivo principal es poner en práctica los conocimientos adquiridos en la Unidad II sobre el desarrollo Fullstack. 

La aplicación permite la gestión de categorías y productos, implementando formularios, validaciones, panel de administración personalizado, middleware de auditoría y un sistema completo de autenticación y sesiones seguras.

---

## 2. Configuración y Pre-requisitos

Para la elaboración de este proyecto utilicé las siguientes herramientas:
- Python 3.11.9
- Django 5.2.15
- Entorno Virtual (venv)
- `django-extensions`

### Pasos iniciales
1. Creé el entorno virtual e instalé las dependencias.
2. Inicialicé el proyecto `tienda_online` y la aplicación `productos`.
3. Configuré los ajustes necesarios en `settings.py`.

*(Guarda tu captura en la carpeta "capturas" con el nombre "captura1.png")*
![Creación del entorno y proyecto](capturas/captura1.png)

---

## 3. Fase 1: Formularios y Plantillas

En esta fase me enfoqué en la creación de los modelos base (`Categoria` y `Producto`) y en sus respectivos formularios de captura de datos y búsqueda.

- **Modelos:** Se definieron campos con sus validaciones a nivel de base de datos (`CharField`, `DecimalField`, etc.) y relaciones (`ForeignKey` entre `Producto` y `Categoria`). Se añadió una propiedad calculada `valor_inventario`.
- **Formularios (`forms.py`):**
  - Creé un `ProductoForm` heredando de `ModelForm` para la gestión rápida de productos.
  - Creé un `BusquedaProductoForm` heredando de la clase clásica `Form` para la implementación de filtros en el catálogo.
- **Vistas y Plantillas:** Configuré una vista para renderizar los formularios, usando de forma segura el tag `{% csrf_token %}` y mostrando los errores de validación (`form.errors`) junto a los campos (`{{ form.as_p }}`).

*(Guarda tu captura en la carpeta "capturas" con el nombre "captura2.png")*
![Formulario de creación de producto](capturas/captura2.png)

---

## 4. Fase 2: Validación y Sanitización

Implementé validación a múltiples niveles para asegurar la integridad y limpieza de los datos que ingresan al sistema.

- **Sanitización:** Implementé en `utils.py` una función `sanitize_input` que limpia espacios y escapa etiquetas HTML (`html.escape()`) para mitigar inyecciones (XSS).
- **Validación a nivel de campo (`clean_<campo>`):** En `ProductoForm` verifiqué que el nombre tenga al menos 3 caracteres, el precio sea mayor a 0 y menor a 100000, y el stock no sea negativo.
- **Validación cruzada (Cross-field `clean()`):** Validé de forma cruzada que un producto marcado como "disponible" no pueda tener un stock de `0`. Además, en el formulario de búsqueda me aseguré de que `precio_min` siempre sea menor o igual a `precio_max`.

*(Guarda tu captura en la carpeta "capturas" con el nombre "captura3.png")*
![Errores de validación en el formulario](capturas/captura3.png)

---

## 5. Fase 3: Personalización de Django Admin

Para facilitar la administración operativa del negocio, sobreescribí el comportamiento por defecto de `ModelAdmin`.

- Modifiqué `list_display` para mostrar columnas útiles incluyendo campos calculados mediante el decorador `@admin.display` (ej. **Valor Inventario** y **Total Productos**).
- Agregué capacidades de filtrado por categoría y disponibilidad (`list_filter`) y barra de búsqueda (`search_fields`).
- Organicé la vista de edición usando `fieldsets` y protegí campos automáticos con `readonly_fields`.
- Implementé **acciones masivas** personalizadas (`marcar_como_disponible` y `marcar_como_no_disponible`).

*(Guarda tu captura en la carpeta "capturas" con el nombre "captura4.png")*
![Panel de administración de Django](capturas/captura4.png)

---

## 6. Fase 4: Middleware y Sesiones

Un requerimiento fundamental fue auditar y proteger el acceso.

- **AuditoriaMiddleware:** Implementé un middleware personalizado que registra con `logging` la IP, el usuario, la ruta y calcula el tiempo de respuesta (duración) de cada solicitud. Entendí que el middleware se ejecuta en orden LIFO y que siempre debe retornar el objeto `response`.
- **Sesiones y Seguridad:** Configuré el motor de sesiones, definí el tiempo de caducidad de cookies y ajusté parámetros como `CSRF_COOKIE_SECURE` para evitar vulnerabilidades.
- **Autenticación:** Implementé vistas protegidas con el decorador `@login_required` para operaciones como "crear", "editar" y "eliminar". También desarrollé el flujo de Registro, Login y Logout.

*(Guarda tu captura en la carpeta "capturas" con el nombre "captura5.png")*
![Logs del middleware de auditoría](capturas/captura5.png)

---

## 7. Fase 5: Integración y Auditoría

Finalmente, comprobé la integración de todas las partes:
1. Ciclo completo de vida de un request, desde el Middleware hasta la Vista, Modelo, Plantilla y de vuelta.
2. Navegación fluida restringiendo acceso anónimo al dashboard y a opciones administrativas.
3. Usé las *DevTools* del navegador para validar la creación de `sessionid` y `csrftoken`.
4. Ejecuté el chequeo de despliegue `python manage.py check --deploy`.

*(Guarda tu captura en la carpeta "capturas" con el nombre "captura6.png")*
![Cookies y seguridad](capturas/captura6.png)

---

## 8. Conclusiones y Enlace de GitHub

Durante la elaboración de esta práctica, logré comprender a fondo el manejo del Request/Response en Django 5.x. La correcta implementación del ciclo de validación de los formularios y la configuración robusta del Middleware son claves para construir aplicaciones seguras.

**Enlace del repositorio GitHub:**  
[Coloca aquí el enlace a tu repositorio]
