from flask import Flask, request, render_template
import mysql.connector

app = Flask(__name__)
    
@app.route('/')
def login():

    return """     
    <h2>Login Vulnerable Examen 2</h2>

    <form method="POST" action="/ingresar">

        Usuario: <input type="text" name="usuario"><br><br>
        Password: <input type="password" name="password"><br><br>

        <input type="submit" value="Ingresar">

    </form>
    """
@app.route('/ingresar', methods=['POST'])
def ingresar():

    usuario = request.form['usuario']
    password = request.form['password']

    conexion = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="examen2"
    )
#==============
#inyección SQL
#==============
    cursor = conexion.cursor()
    
    consulta = f"SELECT * FROM usuarios WHERE usuario='{usuario}' AND password='{password}'"
    
    cursor.execute(consulta)

    resultado = cursor.fetchone()
    
    cursor.close()
    
    conexion.close()

    if resultado:
        return """
        <h1>✅ Acceso concedido</h1>

        <br>

        <a href="/sugerencias">
            <button>Ir al módulo de sugerencias</button>
        </a>
        """
        
    else:
        return "<h1>❌ Acceso denegado</h1>"

#==============
# Ataque XSS
# =============    
@app.route("/sugerencias", methods=["GET", "POST"])
def sugerencias():

    conexion = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="examen2"
    )

    cursor = conexion.cursor()

    if request.method == "POST":

        mensaje = request.form["mensaje"]

        # Vulnerable a SQL Injection
        cursor.execute(
            f"INSERT INTO sugerencias (mensaje) VALUES('{mensaje}')"
        )
        conexion.commit()

    cursor.execute("SELECT mensaje FROM sugerencias")

    datos = cursor.fetchall()

    cursor.close()

    conexion.close()

    return render_template("sugerencias.html", datos=datos)

#============================
#Formulario vulnerable a CSRF
#============================
nombre_usuario = "Administrador"

@app.route("/perfil")
def perfil():

    return f"""
    <h2>Perfil de Usuario</h2>

    <p>Nombre actual: {nombre_usuario}</p>
    <form method="POST" action="/actualizar">
        
        Nuevo nombre:<input type="text" name="nombre">

        <button type="submit">Actualizar</button>

    </form>
    """

@app.route("/actualizar", methods=["POST"])
def actualizar():

    global nombre_usuario

    nombre_usuario = request.form["nombre"]

    return f"""
    <h2>Nombre actualizado</h2>

    <p>Nuevo nombre: {nombre_usuario}</p>

    <a href="/perfil">Volver al perfil</a>
    """

if __name__ == "__main__":
    app.run(debug=True)