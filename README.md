# CloudContacts

Aplicación web en Flask para gestionar contactos, desplegada en AWS con dos instancias EC2: Servidor Web (Flask) y Servidor de Base de Datos (MySQL).

---

## 1. Objetivo del Proyecto

CloudContacts permite agregar y listar contactos de manera segura y responsiva, siguiendo buenas prácticas de desarrollo y despliegue en la nube.

Funcionalidades principales:

* Página de inicio (`/`) con formulario para ingresar Nombre, Correo y Teléfono (opcional)
* Página de lista (`/contacts`) con todos los contactos y fecha/hora de registro
* Manejo de errores claros al usuario (correo duplicado, conexión a BD, campos obligatorios)

---

## 2. Arquitectura del Proyecto

El proyecto sigue una arquitectura de dos servidores en AWS:

* **EC2-WEB**: Servidor de aplicación Flask, expuesto a Internet mediante IP Elástica (`3.93.226.52`).
* **EC2-DB**: Servidor MySQL, no accesible desde Internet. Solo EC2-WEB puede conectarse mediante su IP privada.
* **Seguridad**:

  * EC2-WEB: HTTP (Puerto 80) abierto a Internet
  * EC2-DB: Puerto 3306 restringido únicamente al Grupo de Seguridad de EC2-WEB

---

## 3. Configuración de AWS y Grupos de Seguridad

### EC2-WEB

1. Crear una instancia Ubuntu/Debian.
2. Crear un Grupo de Seguridad con reglas:

   * HTTP (80) abierto a todo el mundo (`0.0.0.0/0`)
   * SSH (22) solo a tu IP para administración
3. Asociar una IP Elástica a la instancia.

### EC2-DB

1. Crear una instancia Ubuntu/Debian.
2. Crear un Grupo de Seguridad con reglas:

   * MySQL (3306) solo permitido desde el Grupo de Seguridad de EC2-WEB
   * SSH (22) solo a tu IP para administración

> ⚠️ No exponer EC2-DB directamente a Internet.

---

## 4. Instalación y Configuración de MySQL en EC2-DB

1. Actualizar paquetes:

```bash
sudo apt update && sudo apt upgrade -y
```

2. Instalar MySQL Server:

```bash
sudo apt install mysql-server -y
```

3. Configurar MySQL de manera segura:

```bash
sudo mysql_secure_installation
```

4. Crear base de datos y usuario para la aplicación:

```bash
sudo mysql -u root -p
CREATE DATABASE cloudcontacts;
CREATE USER 'usuario_web'@'IP_privada_EC2-WEB' IDENTIFIED BY 'tu_contraseña';
GRANT ALL PRIVILEGES ON cloudcontacts.* TO 'usuario_web'@'IP_privada_EC2-WEB';
FLUSH PRIVILEGES;
EXIT;
```

> Apunta la IP privada de EC2-DB, el usuario y la contraseña para configurar la aplicación Flask.

---

## 5. Clonar y Ejecutar la Aplicación en EC2-WEB

1. Conectarse a EC2-WEB vía SSH.
2. Clonar el repositorio:

```bash
git clone https://github.com/tu_usuario/cloudcontacts.git
cd cloudcontacts
```

3. Crear y activar entorno virtual:

```bash
python3 -m venv venv
source venv/bin/activate
```

4. Instalar dependencias:

```bash
pip install -r requirements.txt
```

5. Configurar variables de entorno:

```bash
export DB_HOST='IP_privada_EC2-DB'
export DB_USER='usuario_web'
export DB_PASSWORD='tu_contraseña'
export DB_NAME='cloudcontacts'
export FLASK_SECRET='cambiar_esta_clave'
```

6. Ejecutar la aplicación en modo prueba:

```bash
python app.py
```

7. Despliegue en producción con Gunicorn:

```bash
gunicorn --bind 0.0.0.0:80 app:app
```

8. Para iniciar automáticamente con Systemd, crear archivo `/etc/systemd/system/flaskapp.service`:

```bash
sudo nano /etc/systemd/system/flaskapp.service
```

Contenido del archivo:

```ini
[Unit]
Description=Gunicorn Flask App CloudContacts
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/home/ubuntu/cloudcontacts
Environment="DB_HOST=IP_privada_EC2-DB"
Environment="DB_USER=usuario_web"
Environment="DB_PASSWORD=tu_contraseña"
Environment="DB_NAME=cloudcontacts"
Environment="FLASK_SECRET=cambiar_esta_clave"
ExecStart=/home/ubuntu/cloudcontacts/venv/bin/gunicorn --workers 3 --bind 0.0.0.0:80 app:app

[Install]
WantedBy=multi-user.target
```

Activar y verificar el servicio:

```bash
sudo systemctl daemon-reload
sudo systemctl enable flaskapp
sudo systemctl start flaskapp
sudo systemctl status flaskapp
```

---

## 6. Base de Datos

Tabla `contacts`:

| Campo      | Tipo         | Restricciones              |
| ---------- | ------------ | -------------------------- |
| id         | INT          | AUTO_INCREMENT PRIMARY KEY |
| name       | VARCHAR(255) | NOT NULL                   |
| email      | VARCHAR(255) | NOT NULL, UNIQUE           |
| phone      | VARCHAR(50)  | NULL                       |
| created_at | DATETIME     | DEFAULT CURRENT_TIMESTAMP  |

---

## 7. Mejoras Futuras

* Validación avanzada de correos con regex
* Edición / eliminación de contactos
* Paginación de la lista
* CSS personalizado con Tailwind

---

## 8. IP Elástica de la Aplicación

Accede a la aplicación desde tu navegador:
**[http://3.93.226.52](http://3.93.226.52)**

```
```
