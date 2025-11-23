from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
import os


app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = os.environ.get('FLASK_SECRET', 'dev-secret-change-me')


def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get('DB_HOST', '98.90.208.166'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '60182635'),
        database=os.environ.get('DB_NAME', 'CloudContacts'),
    )


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS contacts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            email VARCHAR(255) NOT NULL UNIQUE,
            phone VARCHAR(50),
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB;
        """
    )
    conn.commit()
    cursor.close()
    conn.close()


@app.route('/', methods=['GET', 'POST'])
def inicio():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()

        if not name or not email:
            flash('El nombre y el correo son obligatorios.', 'error')
            return redirect(url_for('inicio'))

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            # Verificar duplicado por email
            cursor.execute('SELECT COUNT(*) FROM contacts WHERE email = %s', (email,))
            (count,) = cursor.fetchone()
            if count > 0:
                flash('El correo ya está registrado.', 'error')
                cursor.close()
                conn.close()
                return redirect(url_for('inicio'))

            cursor.execute(
                'INSERT INTO contacts (name, email, phone) VALUES (%s, %s, %s)',
                (name, email, phone if phone else None),
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash('Contacto agregado correctamente.', 'success')
            return redirect(url_for('contacts_list'))

        except mysql.connector.Error as e:
            flash(f'Error de base de datos: {e}', 'error')
            return redirect(url_for('inicio'))

    return render_template('inicio.html')


@app.route('/contacts')
def contacts_list():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT id, name, email, phone, created_at FROM contacts ORDER BY created_at DESC')
        usuarios = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('lista.html', usuarios=usuarios)

    except mysql.connector.Error as e:
        flash(f'No se puede conectar a la base de datos: {e}', 'error')
        return render_template('lista.html', usuarios=[])


if __name__ == '__main__':
    if os.environ.get('SKIP_DB_INIT', '0') != '1':
        try:
            init_db()
        except mysql.connector.Error as e:
            print('WARNING: no se pudo inicializar la base de datos:', e)
    else:
        print('SKIP_DB_INIT=1 -> salto inicialización de la tabla contacts (asumiendo que ya existe).')

    app.run(debug=True)