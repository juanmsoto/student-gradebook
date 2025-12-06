# Student Gradebook - Sistema de Gestión de Calificaciones

Sistema de gestión de calificaciones estudiantiles desarrollado para la Universidad Politécnica Taiwan Paraguay (UPTP). Permite a estudiantes ver sus calificaciones y a administradores gestionar estudiantes, cursos e inscripciones.

## Características Principales

### Para Estudiantes:
- ✅ Visualización de calificaciones por semestre
- ✅ Cálculo automático de GPA (Grade Point Average)
- ✅ Gráficos de GPA por semestre
- ✅ Exportación de calificaciones a PDF
- ✅ Cambio de contraseña

### Para Administradores:
- ✅ Registro de nuevos estudiantes
- ✅ Gestión de cursos (agregar, modificar, eliminar)
- ✅ Gestión de inscripciones y calificaciones
- ✅ Modificación de datos de estudiantes
- ✅ Eliminación de estudiantes
- ✅ Cambio de contraseña de administrador

## Arquitectura

El proyecto ha sido refactorizado siguiendo principios de arquitectura limpia:

```
student_gradebook/
├── backend/              # Lógica de negocio
│   ├── models/          # Modelos de datos
│   ├── repositories/    # Acceso a datos (SQLite)
│   ├── services/        # Lógica de negocio
│   ├── utils/           # Utilidades (validación, contraseñas)
│   └── migration/       # Scripts de migración
├── frontend/            # Interfaz de usuario
│   ├── views/           # Vistas (pantallas)
│   ├── components/      # Componentes reutilizables
│   └── controllers/     # Controladores
├── config/              # Configuración
│   ├── settings.py      # Configuración centralizada
│   └── logging_config.py # Configuración de logging
├── utils/               # Utilidades generales
│   ├── gpa_ploting.py   # Generación de gráficos
│   └── pdf_generator.py # Generación de PDFs
├── data/                # Datos (CSV y SQLite)
├── images/              # Imágenes y recursos
├── logs/                # Archivos de log
└── tests/               # Tests (futuro)
```

## Instalación

### Requisitos Previos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### Pasos de Instalación

1. **Clonar o descargar el proyecto**

2. **Crear un entorno virtual (recomendado)**
   ```bash
   python -m venv venv
   
   # En Windows:
   venv\Scripts\activate
   
   # En Mac/Linux:
   source venv/bin/activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar la aplicación**
   ```bash
   python main.py
   ```

## Dependencias

- **bcrypt**: Para el hash seguro de contraseñas
- **reportlab**: Para la generación de PDFs
- **matplotlib**: Para la generación de gráficos
- **pillow**: Para el manejo de imágenes
- **tkinter**: Para la interfaz gráfica (incluido en Python)

## Base de Datos

El sistema utiliza **SQLite** como base de datos. La primera vez que ejecutes la aplicación, si existen archivos CSV en la carpeta `data/`, se migrarán automáticamente a SQLite.

### Estructura de la Base de Datos

- **users**: Almacena credenciales de usuarios (ID y contraseña hasheada)
- **user_data**: Almacena información adicional de usuarios (nombre, apellido, major, email)
- **courses**: Almacena información de cursos (ID, nombre, instructor)
- **enrollments**: Almacena inscripciones y calificaciones (usuario, curso, calificación)

## Seguridad

- Las contraseñas se almacenan usando **bcrypt** (hash seguro)
- Validación de entrada en todos los formularios
- ID de administrador configurable (por defecto: '01010100')
- Logging de eventos de seguridad

## Uso

### Inicio de Sesión

1. Ejecuta la aplicación con `python main.py`
2. Haz clic en "Log In"
3. Ingresa tu ID y contraseña
4. Si eres administrador (ID: 01010100), tendrás acceso a funciones adicionales

### Como Estudiante

1. **Ver Calificaciones**: Accede a "See my grades" para ver tus calificaciones por semestre
2. **Ver GPA**: Haz clic en "Show GPA plot" para ver un gráfico de tu GPA por semestre
3. **Descargar PDF**: Usa "Download my grades pdf" para exportar tus calificaciones
4. **Cambiar Contraseña**: Accede a "Change password" para actualizar tu contraseña

### Como Administrador

1. **Registrar Estudiante**: Crea nuevas cuentas de estudiantes
2. **Gestionar Cursos**: Agrega, modifica o elimina cursos
3. **Gestionar Inscripciones**: Agrega, modifica o elimina calificaciones de estudiantes
4. **Modificar Datos**: Actualiza información de estudiantes
5. **Eliminar Estudiante**: Elimina estudiantes y todos sus datos

## Migración de Datos

Si tienes datos en formato CSV y quieres migrarlos a SQLite:

```bash
python -m backend.migration.csv_to_sqlite
```

O simplemente ejecuta la aplicación - la migración se realizará automáticamente si detecta archivos CSV y no existe la base de datos.

## Configuración

La configuración se encuentra en `config/settings.py`. Puedes modificar:

- **ADMIN_USER_ID**: ID del usuario administrador (por defecto: '01010100')
- **VALID_MAJORS**: Carreras válidas
- **VALID_GRADES**: Calificaciones válidas
- **WINDOW_SIZE**: Tamaño de la ventana
- **COLORS**: Colores de la interfaz

## Testing

Los tests se encuentran en la carpeta `tests/`. Para ejecutarlos (cuando estén implementados):

```bash
pytest tests/
```

## 📊 Logging

El sistema genera logs en la carpeta `logs/`:

- **app.log**: Logs generales de la aplicación
- **security.log**: Logs de eventos de seguridad (intentos de login, etc.)

## 🛠️ Desarrollo

### Estructura del Código

- **Backend**: Contiene toda la lógica de negocio, separada de la interfaz
- **Frontend**: Contiene la interfaz gráfica y controladores
- **Repositorios**: Manejan el acceso a datos (abstracción de la base de datos)
- **Servicios**: Contienen la lógica de negocio y validaciones

### Agregar Nuevas Funcionalidades

1. **Nuevo Repositorio**: Crea en `backend/repositories/`
2. **Nuevo Servicio**: Crea en `backend/services/` usando el repositorio
3. **Nueva Vista**: Crea en `frontend/views/` o agrega al GUI principal
4. **Actualizar Controlador**: Agrega métodos en `frontend/controllers/`

## Solución de Problemas

### La aplicación no inicia

1. Verifica que todas las dependencias estén instaladas: `pip install -r requirements.txt`
2. Verifica que Python sea 3.8 o superior: `python --version`
3. Revisa los logs en `logs/app.log`

### Error de base de datos

1. Elimina `data/gradebook.db` y vuelve a ejecutar (se recreará automáticamente)
2. Verifica permisos de escritura en la carpeta `data/`

### Problemas con imágenes

1. Verifica que la carpeta `images/` contenga:
   - `logo.ico`
   - `uptplogo.png`
   - `logo_homepage.png`
