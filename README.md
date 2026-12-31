# Plataforma de cursos online con exámenes

Aplicación web hecha con Django en la que los usuarios se registran, se inscriben en cursos, leen lecciones, rinden un examen y ven su nota.

Es un proyecto de un curso de IBM. La [plantilla de IBM](https://github.com/ibm-developer-skills-network/tfjzl-final-cloud-app-with-database) incluía usuarios, cursos, lecciones e inscripciones. **La parte desarrollada en este repositorio es el sistema de exámenes:** modelos, administración, envío de respuestas, cálculo de la nota y pantalla de resultados.

## Tecnologías

| Parte | Tecnologías |
|---|---|
| Backend | Python, Django 4.2 |
| Base de datos | SQLite, mediante el ORM de Django |
| Frontend | Plantillas HTML de Django, Bootstrap 4, jQuery |
| Imágenes | Pillow |
| Servidor de producción | Gunicorn, con `Procfile` y `manifest.yml` para la nube |

## Cómo se conecta todo

Es una sola aplicación: Django recibe el pedido, consulta la base de datos y devuelve la página ya armada.

```mermaid
flowchart LR
    N[Navegador] -->|pedido| U[urls.py]
    U --> V[views.py]
    V <--> M[models.py]
    M <--> B[(SQLite)]
    V --> T[Plantillas HTML]
    T -->|página| N
```

**Recorrido de un examen**

1. El usuario abre un curso y pulsa *Start Exam*. La plantilla muestra las preguntas con sus opciones.
2. Al enviar, `submit` busca su inscripción y guarda las opciones marcadas en una entrega (`Submission`).
3. Django lo redirige a `show_exam_result`, que compara lo marcado con las opciones correctas.
4. La página muestra la nota y, en cada pregunta, los aciertos, los errores y lo que faltó marcar.

## Cómo funciona cada parte

### Modelos (`onlinecourse/models.py`)

```mermaid
erDiagram
    User ||--o{ Enrollment : tiene
    Course ||--o{ Enrollment : recibe
    Course }o--o{ Instructor : "dictado por"
    Course ||--o{ Lesson : contiene
    Course ||--o{ Question : contiene
    Question ||--o{ Choice : ofrece
    Enrollment ||--o{ Submission : genera
    Submission }o--o{ Choice : marca
```

- **`Course`, `Lesson`, `Instructor`, `Learner`:** cursos, su contenido y las personas.
- **`Enrollment`:** une a un usuario con un curso.
- **`Question`:** pregunta de un curso, con el puntaje que vale (50 por defecto).
- **`Choice`:** opción de una pregunta, marcada como correcta o incorrecta.
- **`Submission`:** opciones que marcó un alumno en un intento. Puede haber varios intentos.

### Cálculo de la nota

- Una pregunta suma su puntaje solo si se marcan **todas** las opciones correctas y **ninguna** incorrecta. No hay puntaje parcial.
- Se aprueba con **más de 80** puntos.
- La nota se muestra sobre 100, así que los puntajes de las preguntas de un curso deben sumar 100.

### Rutas (`onlinecourse/urls.py`)

Todas llevan el prefijo `/onlinecourse/`.

| Ruta | Qué hace |
|---|---|
| `/` | Lista hasta 10 cursos, primero los de más inscritos |
| `registration/`, `login/`, `logout/` | Cuentas de usuario |
| `<id>/` | Lecciones y examen de un curso |
| `<id>/enroll/` | Inscribe al usuario |
| `<id>/submit/` | Guarda las respuestas |
| `course/<id>/submission/<id>/result/` | Muestra el resultado |

### Otras partes

- `onlinecourse/admin.py`: panel para cargar cursos con sus lecciones y preguntas con sus opciones.
- `onlinecourse/templates/`: las páginas HTML.
- `myproject/`: configuración y rutas generales.
- `static/`: estilos e imágenes.

## Ejecutarlo en local

Requisito: **Python 3.10**. Con Python 3.13, las versiones fijadas en `requirements.txt` no se instalan. Los comandos son para PowerShell.

```powershell
py -3.10 -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

La base de datos empieza vacía. Para probarlo:

1. Entra a <http://localhost:8000/admin/> y crea un curso con lecciones.
2. Crea dos preguntas de 50 puntos para ese curso, con sus opciones.
3. Abre <http://localhost:8000/onlinecourse/>, inscríbete y rinde el examen.

## Limitaciones conocidas

- El examen se muestra a cualquier usuario con sesión iniciada. Si no está inscrito en el curso, enviarlo produce un error.
- La página de resultados no comprueba que la entrega pertenezca a quien la abre.
- La configuración es de desarrollo (`DEBUG = True` y clave secreta en el código). No está lista para producción.
