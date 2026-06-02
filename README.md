# Sistema de Autenticación y Control de Acceso en Django

Proyecto educativo que implementa un sistema completo de autenticación (Login/Logout manual) y autorización basada en permisos utilizando Django.

## Estructura del Proyecto

```
seguridad_acceso_django/
├── manage.py                          # CLI de Django
├── README.md                          # Esta guía
├── seguridad_acceso_django/
│   ├── __init__.py
│   ├── settings.py                    # Configuración global
│   ├── urls.py                        # URLs raíz
│   ├── wsgi.py
│   └── asgi.py
├── accounts/                          # App de autenticación
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py                      # UserProfile + permisos personalizados
│   ├── views.py                       # Login, Logout, SignUp, Dashboard, AdminDashboard
│   ├── urls.py                        # Rutas de accounts
│   ├── tests.py
│   ├── management/
│   │   └── commands/
│   │       └── creategroups.py        # Comando para crear grupos y permisos
│   └── templates/
│       ├── base.html                  # Template base con CSS y navbar
│       ├── home.html                  # Página principal pública
│       ├── dashboard.html             # Panel protegido (cualquier autenticado)
│       ├── admin_dashboard.html       # Panel protegido (solo con permiso)
│       ├── 403.html                   # Página de acceso denegado
│       └── registration/
│           ├── login.html             # Formulario de inicio de sesión
│           └── signup.html            # Formulario de registro
└── venv/                              # Entorno virtual
```

---

## 1. Configuración del Entorno

### Crear entorno virtual e instalar Django

```bash
python -m venv venv
source venv/bin/activate          # Linux/Mac
# venv\Scripts\activate           # Windows
pip install django
```

### Crear proyecto y app

```bash
django-admin startproject seguridad_acceso_django .
python manage.py startapp accounts
```

### Migrar base de datos inicial

```bash
python manage.py migrate
```

---

## 2. Configuración de settings.py

Agregar la app `accounts` a `INSTALLED_APPS` y definir las variables de redirección de autenticación:

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",                              # <-- agregar
]

LOGIN_URL = '/accounts/login/'               # URL a la que redirigir si no hay sesión
LOGIN_REDIRECT_URL = '/dashboard/'           # URL después de login exitoso
LOGOUT_REDIRECT_URL = '/accounts/login/'     # URL después de logout
```

**Propósito de cada variable:**
- `LOGIN_URL`: Django redirige aquí automáticamente cuando un usuario no autenticado intenta acceder a una vista protegida con `@login_required` o `LoginRequiredMixin`.
- `LOGIN_REDIRECT_URL`: Destino predeterminado tras un login exitoso (a menos que la vista de login especifique otro).
- `LOGOUT_REDIRECT_URL`: Destino tras cerrar sesión.

---

## 3. Modelos y Permisos Personalizados

### `accounts/models.py`

Se define un modelo `UserProfile` vinculado 1:1 con el `User` de Django, y se agrega un permiso personalizado:

```python
from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True, null=True)

    class Meta:
        permissions = [
            ('can_view_admin', 'Puede ver el panel de administración'),
        ]
```

**Concepto importante:** Los permisos personalizados se definen en el `Meta` de un modelo. Al ejecutar `makemigrations` y `migrate`, Django crea automáticamente las entradas en la tabla `auth_permission`.

### Migrar

```bash
python manage.py makemigrations
python manage.py migrate
```

---

## 4. URLs del Proyecto

### `seguridad_acceso_django/urls.py`

Conecta las rutas de la app `accounts` y define la raíz:

```python
from django.contrib import admin
from django.urls import path, include
from accounts import views as accounts_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('', accounts_views.home, name='home'),
]
```

### `accounts/urls.py`

Define todas las rutas de autenticación:

```python
from django.urls import path
from . import views

urlpatterns = [
    path('login/',          views.login_view,             name='login'),
    path('logout/',         views.logout_view,            name='logout'),
    path('signup/',         views.signup_view,            name='signup'),
    path('home/',           views.home,                   name='home'),
    path('dashboard/',      views.DashboardView.as_view(),   name='dashboard'),
    path('dashboard-fbv/',  views.dashboard_fbv,          name='dashboard_fbv'),
    path('admin-dashboard/', views.AdminDashboardView.as_view(), name='admin_dashboard'),
    path('acceso-denegado/', views.acceso_denegado,       name='acceso_denegado'),
]
```

---

## 5. Vistas: Implementación Manual de Login/Logout

### `accounts/views.py`

#### 5.1 Login manual

**No se usan** las vistas genéricas `LoginView` ni `LogoutView` de Django. Se implementan a mano con `authenticate()` y `login()`:

```python
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import User
from django.views.generic import TemplateView


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'registration/login.html', {
                'error': 'Usuario o contraseña incorrectos.'
            })
    return render(request, 'registration/login.html')
```

**Explicación:**
- `authenticate()` verifica las credenciales contra la base de datos. Retorna un objeto `User` si son válidas, o `None` si no.
- `login()` crea la sesión para el usuario en el servidor y adjunta el usuario al request (`request.user`).
- Si las credenciales son inválidas, se renderiza el mismo formulario con un mensaje de error.

#### 5.2 Logout manual

```python
def logout_view(request):
    logout(request)
    return redirect('login')
```

**Explicación:**
- `logout()` elimina la sesión actual del usuario y limpia `request.user`.
- Luego redirige a la página de login.

#### 5.3 SignUp (registro)

```python
def signup_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        password_confirm = request.POST['password_confirm']
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        email = request.POST.get('email', '')

        if password != password_confirm:
            return render(request, 'registration/signup.html', {
                'error': 'Las contraseñas no coinciden.'
            })

        if User.objects.filter(username=username).exists():
            return render(request, 'registration/signup.html', {
                'error': 'El nombre de usuario ya existe.'
            })

        User.objects.create_user(
            username=username, password=password,
            first_name=first_name, last_name=last_name, email=email,
        )
        return redirect('login')

    return render(request, 'registration/signup.html')
```

#### 5.4 Vista protegida con `@login_required` (FBV)

```python
from django.contrib.auth.decorators import login_required

@login_required
def dashboard_fbv(request):
    return render(request, 'dashboard.html')
```

**`@login_required`:** Si el usuario no está autenticado, redirige a `LOGIN_URL` (`/accounts/login/`).

#### 5.5 Vista protegida con `LoginRequiredMixin` (CBV)

```python
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard.html'
```

**`LoginRequiredMixin`:** Equivalente a `@login_required` pero para vistas basadas en clases. Si el usuario no está autenticado, redirige a `LOGIN_URL`.

#### 5.6 Vista protegida con `LoginRequiredMixin` + `PermissionRequiredMixin`

```python
class AdminDashboardView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    template_name = 'admin_dashboard.html'
    permission_required = 'accounts.can_view_admin'
    raise_exception = False

    def handle_no_permission(self):
        return redirect('acceso_denegado')
```

**`PermissionRequiredMixin`:**
- Verifica que el usuario tenga el permiso especificado en `permission_required` (formato: `app_label.codename`).
- Si `raise_exception = False`, llama a `handle_no_permission()`.
- Se sobrescribe `handle_no_permission()` para redirigir a una página personalizada de "acceso denegado" en lugar de mostrar un 403 por defecto.

#### 5.7 Página de acceso denegado

```python
def acceso_denegado(request):
    return render(request, '403.html')
```

### Resumen de protección de vistas

| Vista | Tipo | Mecanismo | ¿Qué pasa si no está autenticado? | ¿Qué pasa si no tiene permiso? |
|---|---|---|---|---|
| `home` | FBV | Ninguno | Accede igual | N/A |
| `login_view` | FBV | Ninguno | Accede igual | N/A |
| `signup_view` | FBV | Ninguno | Accede igual | N/A |
| `logout_view` | FBV | Ninguno | Accede igual | N/A |
| `DashboardView` | CBV | `LoginRequiredMixin` | Redirige a login | N/A |
| `dashboard_fbv` | FBV | `@login_required` | Redirige a login | N/A |
| `AdminDashboardView` | CBV | `LoginRequiredMixin` + `PermissionRequiredMixin` | Redirige a login | Redirige a `/acceso-denegado/` |

---

## 6. Templates con Diseño Visual

### Sistema de template base

Todas las páginas extienden de `base.html`, que proporciona:
- **Barra de navegación** superior con links contextuales (cambia si el usuario está autenticado o no)
- **Tarjetas** centradas con sombra y bordes redondeados para el contenido
- **Formularios estilizados** con inputs, labels y botones con color primario
- **Grid de información** con etiquetas y badges para grupos/permisos
- **Alertas** de error (rojo) y éxito (verde)
- **Diseño responsivo** adaptable a móvil
- **Footer** informativo

```html
{% extends 'base.html' %}
{% block title %}Título de la Página{% endblock %}
{% block content %}
    <div class="card">
        <!-- Contenido específico de cada página -->
    </div>
{% endblock %}
```

### `accounts/templates/base.html`

Template base con CSS interno y estructura completa:

```html
<nav class="navbar">
    <div class="brand"><a href="{% url 'home' %}">Seguridad Django</a></div>
    <div>
        {% if user.is_authenticated %}
            <span class="user-info">{{ user.username }}</span>
            <span class="nav-links">
                <a href="{% url 'dashboard' %}">Dashboard</a>
                <a href="{% url 'logout' %}">Cerrar Sesión</a>
            </span>
        {% else %}
            <span class="nav-links">
                <a href="{% url 'login' %}">Iniciar Sesión</a>
                <a href="{% url 'signup' %}">Registrarse</a>
            </span>
        {% endif %}
    </div>
</nav>
<div class="container">
    {% block content %}{% endblock %}
</div>
```

### `accounts/templates/registration/login.html`

Formulario HTML manual con estilo:

```html
{% extends 'base.html' %}
{% block content %}
<div class="card">
    <h1>Iniciar Sesión</h1>
    {% if error %}<div class="alert">{{ error }}</div>{% endif %}
    <form method="post">
        {% csrf_token %}
        <label for="username">Usuario</label>
        <input type="text" name="username" id="username" required autofocus>
        <label for="password">Contraseña</label>
        <input type="password" name="password" id="password" required>
        <button type="submit" class="btn btn-primary" style="width:100%">Ingresar</button>
    </form>
    <div class="links">
        <a href="{% url 'signup' %}">¿No tienes cuenta? Regístrate</a>
        <span class="sep">|</span>
        <a href="{% url 'home' %}">Volver al inicio</a>
    </div>
</div>
{% endblock %}
```

### `accounts/templates/home.html`

Página pública con contenido condicional según `user.is_authenticated`:

```html
{% if user.is_authenticated %}
    <div class="alert alert-success">Hola, <strong>{{ user.username }}</strong></div>
    <a href="{% url 'dashboard' %}" class="btn btn-primary">Dashboard</a>
{% else %}
    <p>No has iniciado sesión.</p>
{% endif %}
```

### `accounts/templates/dashboard.html`

Panel protegido que muestra datos del usuario en un grid:

```html
<div class="info-grid">
    <div class="info-item"><span class="label">Username:</span> {{ user.username }}</div>
    <div class="info-item"><span class="label">Nombre:</span> {{ user.first_name|default:"—" }}</div>
    <div class="info-item"><span class="label">Grupos:</span>
        {% for g in user.groups.all %}<span class="badge">{{ g.name }}</span> {% endfor %}
    </div>
    <div class="info-item"><span class="label">Permiso admin:</span>
        {% if perms.accounts.can_view_admin %}
            <span class="badge badge-admin">Concedido</span>
        {% else %} No tiene {% endif %}
    </div>
</div>
```

**`perms`** es un context processor que Django inyecta en todas las templates. Permite consultar permisos del usuario actual con `perms.<app_label>.<codename>`.

### `accounts/templates/admin_dashboard.html`

Solo accesible para usuarios con el permiso `accounts.can_view_admin`.

### `accounts/templates/403.html`

Página personalizada de acceso denegado con enlaces de navegación.

---

## 7. Grupos y Permisos con Management Command

### `accounts/management/commands/creategroups.py`

Comando personalizado de Django para crear grupos y asignar permisos desde la terminal:

```python
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from accounts.models import UserProfile

class Command(BaseCommand):
    help = 'Crea grupos y asigna permisos'

    def handle(self, *args, **options):
        # Crear grupos
        grupo_editores, _ = Group.objects.get_or_create(name='Editores')
        grupo_admin, _ = Group.objects.get_or_create(name='Administradores')

        # Obtener content type del modelo UserProfile
        content_type = ContentType.objects.get_for_model(UserProfile)

        # Crear permiso personalizado si no existe
        permiso, _ = Permission.objects.get_or_create(
            codename='can_view_admin',
            defaults={
                'name': 'Puede ver el panel de administración',
                'content_type': content_type,
            }
        )

        # Asignar permiso al grupo Administradores
        grupo_admin.permissions.add(permiso)
```

**Ejecución:**
```bash
python manage.py creategroups
```

**¿Por qué se necesita `ContentType`?** Los permisos en Django están asociados a un modelo específico a través de `ContentType`. `ContentType.objects.get_for_model(UserProfile)` obtiene el tipo de contenido del modelo donde se definió el permiso.

---

## 8. Admin de Django Personalizado

### `accounts/admin.py`

Se personaliza el panel de administración para gestionar usuarios, grupos y permisos visualmente:

```python
from django.contrib import admin
from django.contrib.auth.models import User, Group
from .models import UserProfile


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False


class UserAdmin(admin.ModelAdmin):
    inlines = [UserProfileInline]
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_staff']
    list_filter = ['groups', 'is_staff', 'is_superuser']


admin.site.unregister(User)
admin.site.register(User, UserAdmin)


class GroupAdmin(admin.ModelAdmin):
    list_display = ['name']
    filter_horizontal = ['permissions']


admin.site.unregister(Group)
admin.site.register(Group, GroupAdmin)
```

**Características del admin:**
- Listado de usuarios con columnas: username, email, nombre, apellido, staff
- Filtros por grupo, staff y superuser
- `UserProfile` embebido como inline en cada usuario
- Grupos con asignación visual de permisos mediante `filter_horizontal`

Acceder en: **`/admin/`** con credenciales de superusuario.

---

## 9. Crear Superusuario y Usuarios de Prueba

### Superusuario

```bash
python manage.py createsuperuser
# Usuario: admin, Email: admin@example.com, Contraseña: admin123
```

Asignar el superusuario al grupo Administradores:

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User, Group
admin = User.objects.get(username='admin')
grupo = Group.objects.get(name='Administradores')
admin.groups.add(grupo)
admin.save()
```

### Usuario de prueba normal

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User
User.objects.create_user(
    username='testuser',
    password='testpass123',
    first_name='Usuario',
    last_name='Prueba',
    email='test@example.com'
)
```

### Credenciales disponibles

| Usuario | Contraseña | Grupo | Acceso admin-dashboard |
|---|---|---|---|
| `admin` | `admin123` | Administradores | ✅ Sí |
| `testuser` | `testpass123` | Ninguno | ❌ No (redirige a 403) |

---

## 10. Mapa de Navegación

```
/                          → Home (público)
/accounts/login/           → Login (público)
/accounts/signup/          → Registro (público)
/accounts/logout/          → Cerrar sesión
/accounts/dashboard/       → Dashboard (solo autenticados)      [LoginRequiredMixin]
/accounts/admin-dashboard/ → Admin Dashboard (autenticados + permiso can_view_admin) [LoginRequiredMixin + PermissionRequiredMixin]
/accounts/acceso-denegado/ → 403 personalizado
/admin/                    → Admin de Django
```

### Flujo de navegación esperado:

1. Usuario visita `/` → ve página pública con enlaces a Login y Registro
2. Usuario visita `/accounts/dashboard/` sin estar autenticado → **redirigido a `/accounts/login/`** (por `LoginRequiredMixin`)
3. Usuario ingresa credenciales → `authenticate()` + `login()` → redirige a `/dashboard/`
4. Usuario visita `/accounts/admin-dashboard/` sin permiso → **redirigido a `/accounts/acceso-denegado/`** (por `PermissionRequiredMixin.handle_no_permission()`)
5. Usuario cierra sesión → `logout()` → redirige a `/accounts/login/`

---

## 11. Ejecutar el Proyecto

```bash
source venv/bin/activate
python manage.py runserver
```

Luego abrir http://127.0.0.1:8000/ en el navegador.

---

## 12. Conceptos Cubiertos

| Concepto | Dónde se implementa |
|---|---|
| **Login manual** | `accounts/views.py:14` — función `login_view()` |
| **Logout manual** | `accounts/views.py:29` — función `logout_view()` |
| **Registro de usuarios** | `accounts/views.py:52` — función `signup_view()` |
| **Modelo Auth de Django** | Tablas `auth_user`, `auth_group`, `auth_permission`, `auth_user_groups`, `auth_group_permissions` |
| **Permisos personalizados** | `accounts/models.py:9` — `Meta.permissions` en `UserProfile` |
| **Control de acceso** | Redirección automática a `LOGIN_URL` cuando no hay sesión |
| **`@login_required`** | `accounts/views.py:34` — decorador en `dashboard_fbv` |
| **`LoginRequiredMixin`** | `accounts/views.py:39` — `DashboardView` lo hereda |
| **`PermissionRequiredMixin`** | `accounts/views.py:43` — `AdminDashboardView` con `permission_required = 'accounts.can_view_admin'` |
| **Redirección de no autorizados** | `accounts/views.py:48-49` — `handle_no_permission()` → `acceso_denegado` |
| **Grupos** | `creategroups.py` — grupos Editores y Administradores |
| **Management commands** | `accounts/management/commands/creategroups.py` |
| **Admin personalizado** | `accounts/admin.py` — UserAdmin con inline de UserProfile |
| **Template base con CSS** | `accounts/templates/base.html` — navbar, cards, diseño responsivo |
| **Estilo visual** | CSS integrado en `base.html` con botones, alertas, badges, grid |

---

## 13. Referencia de Funciones Clave de Django

| Función/Clase | Propósito |
|---|---|
| `authenticate(request, username, password)` | Verifica credenciales. Retorna `User` o `None`. |
| `login(request, user)` | Crea sesión para el usuario en el servidor. |
| `logout(request)` | Elimina la sesión actual. |
| `User.objects.create_user(username, password, ...)` | Crea un nuevo usuario con contraseña hasheada. |
| `@login_required` | Decorador que protege una vista función. Redirige a `LOGIN_URL` si no hay sesión. |
| `LoginRequiredMixin` | Mixin equivalente a `@login_required` para vistas basadas en clases. |
| `PermissionRequiredMixin` | Mixin que verifica que el usuario tenga un permiso específico. |
| `user.has_perm('app.codename')` | Verifica si un usuario tiene un permiso (desde Python). |
| `perms.app.codename` | Verifica permisos desde templates. |


# enlace git
https://github.com/kandylorena/seguridad_acceso_django.git