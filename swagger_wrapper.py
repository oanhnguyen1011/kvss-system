from flask import Flask, request, jsonify, redirect
from flasgger import Swagger
from kv_store import create_app, put_key, get_key, delete_key, get_all_keys

app = create_app()
swagger = Swagger(app)

@app.route("/")
def index():
    return redirect("/apidocs")

@app.route("/users", methods=["POST"])
def create_item():
    """
    Create a new key-value
    ---
    parameters:
      - in: body
        name: body
        schema:
          type: object
          properties:
            key:
              type: string
            value:
              type: string
          required: [key, value]
    responses:
      201:
        description: Key-value created successfully
      400:
        description: Bad request, missing key or value
      409:
        description: Key already exists
    """
    body = request.get_json(force=True)
    if not body or "key" not in body or "value" not in body:
        return jsonify({"message": "BAD_REQUEST"}), 400
    created = put_key(body["key"], body["value"])
    return jsonify({"message": "CREATED"}), 201 if created else (jsonify({"message": "CONFLICT"}), 409)

@app.route("/users/<key>", methods=["PUT"])
def update_item(key):
    """
    Update an existing key-value
    ---
    parameters:
      - in: path
        name: key
        type: string
        required: true
      - in: body
        name: body
        schema:
          type: object
          properties:
            value:
              type: string
          required: [value]
    responses:
      200:
        description: Key-value updated or created
      400:
        description: Bad request, missing value
    """
    body = request.get_json(force=True)
    if not body or "value" not in body:
        return jsonify({"message": "BAD_REQUEST"}), 400
    updated = put_key(key, body["value"])
    return jsonify({"message": "UPDATED" if updated else "CREATED"}), 200

@app.route("/users/<key>", methods=["GET"])
def get_item(key):
    """
    Get a key-value pair by key
    ---
    parameters:
      - in: path
        name: key
        type: string
        required: true
    responses:
      200:
        description: Key-value pair found
        schema:
          type: object
          properties:
            key:
              type: string
            value:
              type: string
      404:
        description: Key not found
    """
    val = get_key(key)
    if val is None:
        return jsonify({"message": "NOT_FOUND"}), 404
    return jsonify({"key": key, "value": val}), 200

@app.route("/users/<key>", methods=["DELETE"])
def del_item(key):
    """
    Delete a key-value pair by key
    ---
    parameters:
      - in: path
        name: key
        type: string
        required: true
    responses:
      204:
        description: Key-value pair deleted successfully
      404:
        description: Key not found
    """
    ok = delete_key(key)
    return ("", 204) if ok else (jsonify({"message": "NOT_FOUND"}), 404)

@app.route("/users", methods=["GET"])
def stats():
    """
    Get all key-value pairs
    ---
    responses:
      200:
        description: List of all key-value pairs
        schema:
          type: array
          items:
            type: object
            properties:
              key:
                type: string
              value:
                type: string
    """
    return jsonify(get_all_keys()), 200

if __name__ == "__main__":
    app.run(debug=True, port=5000)