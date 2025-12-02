from flask import Flask, request, jsonify #flask = microframework que permite crear aplicaciones web
import logging #registro de actividad
from db import crear_db, agregar_producto, listar_productos #importo funciones del archivo db.py(productos)

app = Flask(__name__) #inicializo flask // _name_ buscar
crear_db()  #crea la base de datos si no existe

#configuración de logs, todo lo que registremos se guarda en productos.log
logging.basicConfig(filename='productos.log', level=logging.INFO)

#token simple para autenticación entre microservicios
TOKEN_SECRETO = "token123"

def validar_token(request):
    auth_header = request.headers.get('Authorization')
    if auth_header != f"Bearer {TOKEN_SECRETO}":
        logging.warning("Acceso denegado por token inválido")
        return False
    return True
\
#decorador= si se hace una peticion http a esta ruta, se ejecuta la funcion // endpoint investigar
@app.route("/productos", methods=["GET"]) #uso GET para obtener informacion
def get_productos():
    if not validar_token(request):
        return jsonify({"error": "No autorizado"}), 401 #no autorizado
    productos = listar_productos()
    return jsonify(productos), 200 #todo ok
#la funcion retorna un diccionario JSON con el contenido de la respuesta y un codigo de estado

@app.route("/productos", methods=["POST"]) #uso POST para crear o enviar informacion
def post_producto():
    if not validar_token(request):
        return jsonify({"error": "No autorizado"}), 401
    try:
        data = request.get_json()
        agregar_producto(data['nombre'], data['precio'])
        logging.info(f"Producto agregado: {data['nombre']}")
        return jsonify({"mensaje": "Producto agregado"}), 201 #creado
    except Exception as e:
        logging.error(f"Error al agregar producto: {e}") #si algo falla, se registra en los logs
        return jsonify({"error": "No se pudo agregar el producto"}), 500 #internal server error

if __name__ == "__main__": #asegura que el servidor solo se inicie cuando ejecuto el archivo directamente
    puerto = 5001
    print(f"🚀 Microservicio Productos corriendo en http://127.0.0.1:{puerto}")
    app.run(port=puerto, debug=True) #inicia el servidor web y escucha en el puerto elegido
    #debug=True reinicia automáticamente el servidor y muestra errores detallados