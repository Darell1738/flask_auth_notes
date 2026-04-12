from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# In-memory "database"
inventory = []
next_id = 1

# Helper to find item by id
def find_item(item_id):
    return next((item for item in inventory if item['id'] == item_id), None)

# ---------------------- CRUD Endpoints ----------------------
@app.route('/items', methods=['GET'])
def get_items():
    """Return all inventory items."""
    return jsonify(inventory), 200

@app.route('/items/<int:item_id>', methods=['GET'])
def get_item(item_id):
    """Return a single item by id."""
    item = find_item(item_id)
    if item:
        return jsonify(item), 200
    return jsonify({'error': 'Item not found'}), 404

@app.route('/items', methods=['POST'])
def create_item():
    """Create a new inventory item."""
    global next_id
    data = request.get_json()
    if not data or 'name' not in data or 'price' not in data or 'quantity' not in data:
        return jsonify({'error': 'Missing required fields: name, price, quantity'}), 400
    new_item = {
        'id': next_id,
        'name': data['name'],
        'price': data['price'],
        'quantity': data['quantity'],
        'barcode': data.get('barcode', '')
    }
    inventory.append(new_item)
    next_id += 1
    return jsonify(new_item), 201

@app.route('/items/<int:item_id>', methods=['PUT'])
def update_item(item_id):
    """Fully replace an item."""
    item = find_item(item_id)
    if not item:
        return jsonify({'error': 'Item not found'}), 404
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    item.update({
        'name': data.get('name', item['name']),
        'price': data.get('price', item['price']),
        'quantity': data.get('quantity', item['quantity']),
        'barcode': data.get('barcode', item['barcode'])
    })
    return jsonify(item), 200

@app.route('/items/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    """Delete an item."""
    global inventory
    item = find_item(item_id)
    if not item:
        return jsonify({'error': 'Item not found'}), 404
    inventory = [i for i in inventory if i['id'] != item_id]
    return jsonify({'message': 'Item deleted'}), 200

# ---------------------- External API Integration ----------------------
@app.route('/fetch/<barcode>', methods=['GET'])
def fetch_product(barcode):
    """Fetch product details from OpenFoodFacts by barcode."""
    url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        if data.get('status') == 1:
            product = data['product']
            product_info = {
                'name': product.get('product_name', 'Unknown'),
                'barcode': barcode,
                'brand': product.get('brands', 'Unknown'),
                'quantity': product.get('quantity', 'N/A')
            }
            return jsonify(product_info), 200
        else:
            return jsonify({'error': 'Product not found'}), 404
    except requests.RequestException as e:
        return jsonify({'error': f'API request failed: {str(e)}'}), 500

@app.route('/items/fetch', methods=['POST'])
def fetch_and_add():
    """Fetch product by barcode and automatically add it to inventory."""
    data = request.get_json()
    if not data or 'barcode' not in data:
        return jsonify({'error': 'Barcode required'}), 400
    barcode = data['barcode']
    # Fetch from external API
    fetch_url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
    try:
        resp = requests.get(fetch_url, timeout=5)
        resp.raise_for_status()
        api_data = resp.json()
        if api_data.get('status') != 1:
            return jsonify({'error': 'Product not found in OpenFoodFacts'}), 404
        product = api_data['product']
        name = product.get('product_name', 'Unknown Product')
        # Default price/quantity; user can update later via PUT
        new_item = {
            'name': name,
            'price': 0.0,
            'quantity': 0,
            'barcode': barcode
        }
        # Use the existing POST /items logic
        global next_id
        created_item = {
            'id': next_id,
            **new_item
        }
        inventory.append(created_item)
        next_id += 1
        return jsonify(created_item), 201
    except requests.RequestException as e:
        return jsonify({'error': f'API error: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)# Added comment for feature branch
