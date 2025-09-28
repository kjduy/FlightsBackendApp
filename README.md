# Backend - Django + Celery + PostgreSQL + Redis

Este proyecto es el backend para la aplicación de gestión de vuelos. Utiliza Django, Celery para tareas asíncronas, PostgreSQL como base de datos y Redis para caché y cola de tareas.

## Requisitos

- Docker y Docker Compose

## Instrucciones para levantar y ejecutar el proyecto

1. **Clonar el repositorio:**

   ```sh
   git clone https://github.com/kjduy/FlightsBackendApp.git
   ```

2. **Copiar el archivo `.env.example` a `.env` y ajustar los valores según el entorno:**

   ```sh
   cp .env.example .env
   ```

3. **Construir y levantar los servicios con Docker:**

   ```sh
   docker-compose up --build -d
   ```

   Esto iniciará:
   - Base de datos PostgreSQL
   - Redis
   - Django (web)
   - Celery worker
   - Celery beat (tareas programadas)

4. **Ejecutar las migraciones de la base de datos:**

   ```sh
   docker-compose exec web python manage.py migrate
   ```

   Después de ejecutar las migraciones, puede acceder con los siguientes usuarios por defecto en el frontend:

   - **Administrador**
     - Usuario: `admin`
     - Contraseña: `adminpassword123`
   - **Operador**
     - Usuario: `operador`
     - Contraseña: `operatorpassword123`
   - **Cliente**
     - Usuario: `cliente`
     - Contraseña: `clientpassword123`

5. **Repositorio del frontend:**  
   [Ir al repositorio del frontend](https://github.com/kjduy/FlightsFrontendApp)

6. **Extras:**

   - **Ejecución de pruebas:**

     ```sh
     docker-compose exec web pytest
     ```

   - **Ejecutar una tarea de Celery manualmente:**

     1. Acceder al contenedor web:

        ```sh
        docker-compose exec web bash
        ```

     2. Abrir el intérprete de Python:

        ```sh
        python manage.py shell
        ```

     3. Ejecutar la tarea:

        ```python
        from flights.tasks import notify_upcoming_flights
        notify_upcoming_flights.delay()
        ```

   - **Verificar los logs del worker en Docker Desktop:**

     Después de ejecutar la tarea manualmente, abrir Docker Desktop, seleccionar el contenedor `flights-celery-worker` y revisar los logs.

     - Si no hay vuelos pendientes, habrá un mensaje similar a este:

      ![alt text](images/without_flight.png)

     - Si se envía una notificación porque faltan 2 días para un vuelo, habrá un mensaje similar a este:

      ![alt text](images/mail_sent.png)
