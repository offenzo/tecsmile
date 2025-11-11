from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# --- Criação do banco de dados ---
def init_db():
    conn = sqlite3.connect('agendamentos.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS agendamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL,
            data TEXT NOT NULL,
            hora TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- Rotas principais ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/inicio', methods=['GET', 'POST'])
def inicio():
    if request.method == 'POST':
        nome = request.form.get('nome')
        email = request.form.get('email')
        return render_template('inicio.html', nome=nome, email=email)
    return render_template('inicio.html')

@app.route('/contato', methods=['GET', 'POST'])
def contato():
    if request.method == 'POST':
        mensagem = request.form.get('mensagem')
        return render_template('contato.html', mensagem=mensagem)
    return render_template('contato.html')

@app.route('/perfil')
def perfil():
    conn = sqlite3.connect('agendamentos.db')
    cursor = conn.cursor()
    cursor.execute('SELECT nome, email, data, hora FROM agendamentos ORDER BY data, hora')
    agendamentos = cursor.fetchall()
    conn.close()
    return render_template('perfil.html', agendamentos=agendamentos)

@app.route('/agendamento', methods=['GET', 'POST'])
def agendamento():
    conn = sqlite3.connect('agendamentos.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        nome = request.form['nome']
        email = request.form['email']
        data = request.form['data']
        hora = request.form['hora']

        cursor.execute('SELECT * FROM agendamentos WHERE data=? AND hora=?', (data, hora))
        ocupado = cursor.fetchone()

        if ocupado:
            conn.close()
            return "Horário indisponível. Volte e escolha outro."

        cursor.execute('INSERT INTO agendamentos (nome, email, data, hora) VALUES (?, ?, ?, ?)',
                       (nome, email, data, hora))
        conn.commit()
        conn.close()
        return redirect(url_for('perfil'))

    cursor.execute('SELECT data, hora FROM agendamentos')
    ocupados = cursor.fetchall()
    conn.close()
    return render_template('agendamento.html', ocupados=ocupados)


if __name__ == '__main__':
    app.run(debug=True)
