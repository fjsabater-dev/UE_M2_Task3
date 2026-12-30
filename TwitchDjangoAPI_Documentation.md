# API de usuarios y preferencias de Twitch con Django

**Autor:** Fran Sabater Estellés

**Curso académico:** 2026-2027

**Formación:** Máster en Desarrollo de Aplicaciones Web

**Repositorio:** https://github.com/fjsabater-dev/UE_M2_Task3

## Índice

1. [Introducción](#1-introducción)
2. [Enfoque y tecnologías](#2-enfoque-y-tecnologías)
3. [Flujo de Git y plan de ramas](#3-flujo-de-git-y-plan-de-ramas)
4. [Desarrollo rama a rama](#4-desarrollo-rama-a-rama)
5. [Pruebas](#5-pruebas)
6. [Conclusiones y observaciones](#6-conclusiones-y-observaciones)
7. [Declaración de uso de IA](#7-declaración-de-uso-de-ia)
8. [Bibliografía](#8-bibliografía)

## 1. Introducción

Esta tarea consiste en rehacer con Django la API de Twitch que desarrollé con FastAPI. La API gestiona usuarios, guarda sus streamers y juegos favoritos en MySQL y consulta la API de Twitch para obtener información de los streamers y de su contenido.

**Objetivos:**

1. Crear una API RESTful con Django.
2. Usar JSON para el intercambio de datos.
3. Integrar la API de Twitch.
4. Validar los datos y manejar los errores.
5. Documentar y probar la API con herramientas interactivas.

## 2. Enfoque y tecnologías

He partido de las funcionalidades de la tarea anterior, manteniendo sus URL y reutilizando el servicio de Twitch, y he adaptado el resto a la forma de trabajar de Django.

| FastAPI (tarea anterior) | Django (esta tarea) |
|---|---|
| Scripts `.sql` | Modelos y migraciones |
| Consultas SQL a mano | ORM |
| Schemas de Pydantic | Serializers |
| Routers | Vistas y `urls.py` |
| `connections.py` | `DATABASES` en `settings.py` |

### Decisiones principales

He usado Django 5.2 porque es una versión estable y funciona con el MySQL 8.0 que ya tenía instalado; la última versión me obligaba a actualizarlo. Para hacer la API he añadido Django REST Framework, que es de donde salen los `APIView` y `ViewSet` que vimos en clase. También he creado una base de datos nueva, para no tocar la de la tarea anterior, y mi propio modelo de usuario, porque el que trae Django está pensado para hacer login y aquí no hacía falta. Por último, he usado `drf-spectacular` para tener la página de Swagger, como en FastAPI, y `pytest` para los tests, porque ya lo conocía de la tarea anterior.

## 3. Flujo de Git y plan de ramas

`main` contiene la entrega final y `develop` integra el trabajo. Cada parte se desarrolla en una rama `feature/` que vuelve a `develop` mediante Pull Request.

| # | Rama | Contenido |
|---|---|---|
| 1 | `feature/InitialEnv` | Entorno virtual y dependencias |
| 2 | `feature/ProjectStructure` | Proyecto Django, MySQL, health, Swagger y primeros tests |
| 3 | `feature/UsersCrud` | CRUD de usuarios y códigos de error |
| 4 | `feature/UserPreferences` | Favoritos de cada usuario |
| 5 | `feature/TwitchIntegration` | Conexión con Twitch |
| 6 | `feature/Documentation` | Bruno, documentación y versión `1.0.0` |

## 4. Desarrollo rama a rama

### 4.1 `feature/InitialEnv`

**Decisión.** Crear un entorno virtual con Python 3.14 y un `requirements.txt` escrito a mano.

**Justificación.** El fichero solo contiene dependencias directas con la versión fijada, siguiendo los comentarios del profesor en tareas anteriores. Las variables de entorno se añaden en la rama que las utiliza, no todas al principio.

**Conclusión.** El entorno se puede reproducir con unos pocos comandos y sin paquetes innecesarios.

### 4.2 `feature/ProjectStructure`

**Decisión.** Generar el proyecto en la carpeta `config` y crear la app `core` para lo general.

**Justificación.** Las credenciales y la clave secreta se leen de un fichero `.env` que no se sube a GitHub:

```python
load_dotenv(BASE_DIR / ".env")
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
```

Los endpoints `/` y `/health` usan `APIView`, donde cada método de la clase atiende un verbo HTTP. `drf-spectacular` genera la documentación en `/docs`. Las URL no llevan barra final para mantener las de la tarea anterior.

![Swagger inicial](docs/img/01-swagger-initial.png)

**Conclusión.** Quedó una base conectada a MySQL, documentada y con sus primeros tests.

### 4.3 `feature/UsersCrud`

**Decisión.** Crear el modelo `User` y usar `ModelViewSet` para el CRUD.

**Justificación.** El modelo describe la tabla y sus reglas:

```python
class User(models.Model):
    username = models.CharField(max_length=50, unique=True)
    email = models.EmailField(max_length=50, unique=True)
    age = models.PositiveSmallIntegerField(validators=[MaxValueValidator(120)])
```

A partir de él, `makemigrations` genera el fichero de migración y `migrate` crea la tabla. `ModelSerializer` reutiliza las mismas reglas para validar el JSON, sin repetirlas.

![Tabla users en Workbench](docs/img/02-workbench-users-table.png)

`ModelViewSet` incluye las operaciones de un CRUD estándar y el router genera sus URL. `PUT` exige todos los campos y `PATCH` permite cambiar solo algunos; en la tarea anterior `PUT` hacía las dos cosas.

![Usuario creado](docs/img/03-post-user-201.png)

DRF responde `400` a cualquier dato no válido. Un manejador de errores propio distingue los casos: `409` si todos los errores son duplicados y `422` en los demás.

```python
response.status_code = 409 if all(code == "unique" for code in codes) else 422
```

![Usuario duplicado](docs/img/04-post-user-409.png)

![Datos no válidos](docs/img/05-post-user-422.png)

**Conclusión.** El CRUD completo necesita muy poco código y los errores indican con claridad qué ha pasado.

### 4.4 `feature/UserPreferences`

**Decisión.** Crear el modelo `Preference`, relacionado con `User`, y usar `APIView` en sus endpoints.

**Justificación.** `ForeignKey` relaciona cada favorito con su usuario, y `UniqueConstraint` impide que un usuario guarde dos veces el mismo:

```python
user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="preferences")
```

Al borrar un usuario se borran sus favoritos. Django realiza ese borrado desde Python, por lo que en MySQL la clave foránea no muestra `ON DELETE CASCADE`.

![Tabla preferences en Workbench](docs/img/06-workbench-preferences-table.png)

Elegí `APIView` porque las URL están anidadas dentro de un usuario y no hay un CRUD completo. Un favorito solo se puede borrar desde la URL de su propietario.

![Favorito creado](docs/img/07-post-preference-201.png)

![Favorito duplicado](docs/img/08-post-preference-409.png)

**Conclusión.** El proyecto usa los dos tipos de vista explicados en clase, cada uno donde encaja mejor.

### 4.5 `feature/TwitchIntegration`

**Decisión.** Adaptar el servicio de Twitch de la tarea anterior y validar los favoritos contra Twitch antes de guardarlos.

**Justificación.** El servicio obtiene un token, lo guarda en memoria y lo renueva si Twitch lo rechaza. Estos son los cambios respecto a la versión anterior:

| Cambio | Motivo |
|---|---|
| `TwitchError` en lugar de `HTTPException` | `HTTPException` pertenece a FastAPI |
| Consultas en lote | Hace dos llamadas por cada 100 streamers, no dos por cada uno |
| Se devuelve el directo (`stream`) | Antes se calculaba, pero no se incluía en la respuesta |
| `500` si faltan las credenciales | Es un error interno, no un servicio no disponible |

![Consulta de un streamer](docs/img/09-twitch-streamer-200.png)

`GET /users/{user_id}/streamers` combina los favoritos guardados en MySQL con los datos en vivo de Twitch:

![Streamers favoritos de un usuario](docs/img/10-user-streamers-200.png)

**Conclusión.** Solo se guardan streamers y juegos que existen, y los fallos de Twitch se traducen a códigos HTTP concretos.

### 4.6 `feature/Documentation`

**Decisión.** Añadir la colección de Bruno, este documento y la versión `1.0.0`.

**Justificación.** La colección está dentro del repositorio para que cualquiera pueda repetir las pruebas. Usa variables para la dirección y los identificadores, y no contiene credenciales.

**Conclusión.** El proyecto queda documentado y listo para entregar.

## 5. Pruebas

### Tests automáticos

Hay 39 tests con `pytest`, que se ejecutan con:

```powershell
python -m pytest
```

Usan una base de datos temporal y respuestas simuladas de Twitch, así que no dependen de internet ni modifican los datos reales. Cubren el CRUD, los favoritos, las consultas a Twitch y los errores.

### Pruebas manuales

He probado los endpoints con Swagger y con Bruno.

![Colección de Bruno](docs/img/11-bruno-collection.png)

![Swagger final](docs/img/12-swagger-final.png)

### Códigos de error

| Código | Significado |
|---|---|
| 400 | JSON mal formado |
| 404 | Usuario, favorito, streamer o juego no encontrado |
| 409 | Usuario, email o favorito ya registrado |
| 422 | Datos no válidos o incompletos |
| 500 | Credenciales de Twitch sin configurar |
| 502 | Twitch ha fallado o rechaza las credenciales |
| 504 | Twitch no ha respondido a tiempo |

## 6. Conclusiones y observaciones

### Conclusiones

La API cumple los objetivos de la tarea: gestiona usuarios y favoritos en MySQL, usa JSON, consulta Twitch, valida los datos y se puede probar con herramientas interactivas.

Lo que me ha resultado más difícil ha sido la parte de crear el entorno, porque era nuevo para mí.

### Observaciones

- **Menos código repetido.** El ORM y `ModelViewSet` sustituyen las conexiones y consultas SQL que en la tarea anterior se repetían en cada endpoint.
- **Token en memoria.** Se pierde al reiniciar la API, que entonces solicita uno nuevo.
- **Peticiones simultáneas.** Si dos peticiones idénticas llegan a la vez, la base de datos impide el duplicado, pero la segunda podría recibir un `500` en lugar de un `409`.
- **Configuración de desarrollo.** `DEBUG` está activado; habría que desactivarlo antes de publicar la API.

### Mejoras futuras

- Añadir autenticación, porque ahora cualquiera puede modificar los datos.
- Usar Docker para reproducir también MySQL.

## 7. Declaración de uso de IA

He utilizado **Claude Code**, de Anthropic, como apoyo durante toda la tarea:

- **Planificación:** propuso la estructura y el plan de ramas, que yo revisé y aprobé.
- **Tests y README:** propuso el contenido de los tests y del archivo README y me explicó cada bloque. Yo lo incorporé al proyecto, ejecuté los comandos y comprobé los resultados.
- **Revisión:** revisó en modo lectura parte de mi trabajo y me ayudó a resolver errores.

**No visto en clase e incorporado con su apoyo:** `mysqlclient`, el manejador de errores propio, `drf-spectacular`, `pytest-django`, la simulación de Twitch en los tests, `UniqueConstraint` y las consultas en lote.

## 8. Bibliografía

- Material de clase de la unidad 4, Universidad Europea.
- [Documentación de Django 5.2](https://docs.djangoproject.com/en/5.2/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [drf-spectacular](https://drf-spectacular.readthedocs.io/)
- [pytest-django](https://pytest-django.readthedocs.io/)
- [API de Twitch](https://dev.twitch.tv/docs/api/)
- [Bruno](https://www.usebruno.com/)
