from flask import Flask, request, jsonify
import logging
import requests  # para hacer llamadas HTTP a Inventario
from db import crear_db, agregar_pedido, listar_pedidos

app = Flask(__name__)
crear_db()

logging.basicConfig(filename='pedidos.log', level=logging.INFO) #los logs se guardan en pedidos.log
TOKEN_SECRETO = "token123"

#URL del microservicio Inventario
INVENTARIO_URL = "http://127.0.0.1:5002/inventario"

def validar_token(request):
    auth_header = request.headers.get('Authorization')
    if auth_header != f"Bearer {TOKEN_SECRETO}":
        logging.warning("Acceso denegado por token inválido")
        return False
    return True

def verificar_stock(producto_id, cantidad): #consulta el microservicio Inventario para validar stock
    headers = {"Authorization": f"Bearer {TOKEN_SECRETO}"}
    try:
        response = requests.get(f"{INVENTARIO_URL}/{producto_id}", headers=headers)
        if response.status_code != 200:
            return False, "Error al consultar Inventario"
        stock_info = response.json()
        stock_actual = stock_info.get("stock", 0)
        if stock_actual >= cantidad:
            return True, stock_actual
        else:
            return False, "Stock insuficiente"
    except Exception as e:
        logging.error(f"Error al contactar Inventario: {e}")
        return False, "Error de comunicación con Inventario"

def actualizar_stock(producto_id, cantidad): #actualiza el stock en Inventario luego de crear un pedido
    headers = {"Authorization": f"Bearer {TOKEN_SECRETO}"}
    try:
        #obtener stock actual
        response = requests.get(f"{INVENTARIO_URL}/{producto_id}", headers=headers)
        if response.status_code != 200:
            return False
        stock_actual = response.json().get("stock", 0)
        nuevo_stock = stock_actual - cantidad
        #actualizar stock
        data = {"producto_id": producto_id, "cantidad": nuevo_stock}
        response_post = requests.post(INVENTARIO_URL, headers=headers, json=data)
        return response_post.status_code == 201
    except Exception as e:
        logging.error(f"Error al actualizar Inventario: {e}")
        return False

@app.route("/pedidos", methods=["GET"]) #metodo GET para ver pedidos
def get_pedidos():
    if not validar_token(request):
        return jsonify({"error": "No autorizado"}), 401
    pedidos = listar_pedidos()
    return jsonify(pedidos), 200

@app.route("/pedidos", methods=["POST"]) #metodo POST para hacer pedidos
def post_pedido():
    if not validar_token(request):
        return jsonify({"error": "No autorizado"}), 401
    try:
        data = request.get_json()
        producto_id = data['producto_id']
        cantidad = data['cantidad']

        #verificar stock
        ok, mensaje = verificar_stock(producto_id, cantidad)
        if not ok:
            logging.warning(f"Pedido rechazado: {mensaje}")
            return jsonify({"error": mensaje}), 400

        #crear pedido
        agregar_pedido(producto_id, cantidad)
        logging.info(f"Pedido agregado: {data}")

        #actualizar stock en Inventario
        if not actualizar_stock(producto_id, cantidad):
            logging.warning("No se pudo actualizar el stock después del pedido")

        return jsonify({"mensaje": "Pedido agregado"}), 201
    except Exception as e:
        logging.error(f"Error al agregar pedido: {e}")
        return jsonify({"error": "No se pudo agregar el pedido"}), 500

if __name__ == "__main__":
    puerto = 5003
    print(f"🚀 Microservicio Pedidos corriendo en http://127.0.0.1:{puerto}")
    app.run(port=puerto, debug=True)