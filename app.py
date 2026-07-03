import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

# Mock Database resembling OpenFoodFacts structure
inventory = [
    {
        "id": "1",
        "status": 1,
        "product": {
            "product_name": "Organic Almond Milk",
            "brands": "Silk",
            "ingredients_text": "Filtered water, almonds, cane sugar, sea salt",
            "quantity": 10,
            "price": 3.99
        }
    },
    {
        "id": "2",
        "status": 1,
        "product": {
            "product_name": "Crunchy Peanut Butter",
            "brands": "Skippy",
            "ingredients_text": "Roasted peanuts, sugar, hydrogenated vegetable oil, salt",
            "quantity": 5,
            "price": 4.50
        }
    }
]

# --- Step 3: Fetch Data from OpenFoodFacts API ---
def fetch_from_openfoodfacts(barcode):
    """Queries the external OpenFoodFacts API using a barcode."""
    url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
    try:
        response = requests.get(url, headers={"User-Agent": "FoodInventoryApp - Web - Version 1.0"}, timeout=5)
        if response.status_code == 200:
            return response.json()
    except requests.RequestException:
        return None
    return None

# --- Step 2: RESTful API Endpoints ---

@app.route('/inventory', methods=['GET'])
def get_inventory():
    """Fetch all items"""
    return jsonify(inventory), 200

@app.route('/inventory/<string:item_id>', methods=['GET'])
def get_item(item_id):
    """Fetch a single item"""
    item = next((item for item in inventory if item["id"] == item_id), None)
    if item:
        return jsonify(item), 200
    return jsonify({"error": "Item not found"}), 404

@app.route('/inventory', methods=['POST'])
def add_item():
    """Add a new item (Manually or via Barcode lookup)"""
    data = request.json
    barcode = data.get("barcode")
    
    # Generate a unique ID (simplistic string conversion for mock array)
    new_id = str(len(inventory) + 1)
    
    # If a barcode is passed, try enriching it via OpenFoodFacts
    if barcode:
        external_data = fetch_from_openfoodfacts(barcode)
        if external_data and external_data.get("status") == 1:
            ext_prod = external_data.get("product", {})
            new_item = {
                "id": new_id,
                "status": 1,
                "product": {
                    "product_name": ext_prod.get("product_name", "Unknown Product"),
                    "brands": ext_prod.get("brands", "Unknown Brand"),
                    "ingredients_text": ext_prod.get("ingredients_text", "No ingredients listed"),
                    "quantity": data.get("quantity", 1),
                    "price": data.get("price", 0.0)
                }
            }
            inventory.append(new_item)
            return jsonify(new_item), 201

    # Fallback to manual entry if no barcode or barcode lookup fails
    new_item = {
        "id": new_id,
        "status": 1,
        "product": {
            "product_name": data.get("product_name", "Unknown Product"),
            "brands": data.get("brands", "Unknown Brand"),
            "ingredients_text": data.get("ingredients_text", "N/A"),
            "quantity": data.get("quantity", 0),
            "price": data.get("price", 0.0)
        }
    }
    inventory.append(new_item)
    return jsonify(new_item), 201

@app.route('/inventory/<string:item_id>', methods=['PATCH'])
def update_item(item_id):
    """Update an item's price or stock levels"""
    item = next((item for item in inventory if item["id"] == item_id), None)
    if not item:
        return jsonify({"error": "Item not found"}), 404
    
    data = request.json
    if "price" in data:
        item["product"]["price"] = float(data["price"])
    if "quantity" in data:
        item["product"]["quantity"] = int(data["quantity"])
        
    return jsonify(item), 200

@app.route('/inventory/<string:item_id>', methods=['DELETE'])
def delete_item(item_id):
    """Remove an item from inventory"""
    global inventory
    item = next((item for item in inventory if item["id"] == item_id), None)
    if not item:
        return jsonify({"error": "Item not found"}), 404
        
    inventory = [i for i in inventory if i["id"] != item_id]
    return jsonify({"message": f"Item {item_id} successfully deleted"}), 200

if __name__ == '__main__':
    # Run in Debug mode for easier validation
    app.run(debug=True, port=5000)