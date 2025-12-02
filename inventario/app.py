from flask import Flask, request, jsonify
import logging
from db import crear_db, actualizar_stock, obtener_stock

app = Flask(__name__)
crear_db()

logging.basicConfig(filename='inventario.log', level=logging.INFO)
TOKEN_SECRETO = "token123"

def validar_token(request):
    auth_header = request.headers.get('Authorization')
    if auth_header != f"Bearer {TOKEN_SECRETO}":
        logging.warning("Acceso denegado por token inválido")
        return False
    return True

@app.route("/inventario/<int:producto_id>", methods=["GET"])
def get_stock(producto_id): #permite consultar el stock de un producto
    if not validar_token(request):
        return jsonify({"error": "No autorizado"}), 401
    stock = obtener_stock(producto_id)
    return jsonify({"producto_id": producto_id, "stock": stock}), 200

@app.route("/inventario", methods=["POST"])
def post_stock(): #endpoint para actualizar o agregar stock
    if not validar_token(request):
        return jsonify({"error": "No autorizado"}), 401
    try:
        data = request.get_json()
        actualizar_stock(data['producto_id'], data['cantidad'])
        logging.info(f"Stock actualizado: {data}")
        return jsonify({"mensaje": "Stock actualizado"}), 201
    except Exception as e:
        logging.error(f"Error al actualizar stock: {e}")
        return jsonify({"error": "No se pudo actualizar stock"}), 500

if __name__ == "__main__":
    puerto = 5002
    print(f"🚀 Microservicio Inventario corriendo en http://127.0.0.1:{puerto}")
    app.run(port=puerto, debug=True)