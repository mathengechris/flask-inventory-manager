# cli.py
import sys
import requests

BASE_URL = "http://127.0.0.1:5000/inventory"

def print_menu():
    print("\n=== FOOD INVENTORY CLI ===")
    print("1. View All Inventory")
    print("2. View Single Item Details")
    print("3. Add Item Manually")
    print("4. Find & Add Item via OpenFoodFacts Barcode")
    print("5. Update Stock/Price")
    print("6. Delete Product")
    print("7. Exit")

def view_all():
    try:
        res = requests.get(BASE_URL)
        if res.status_code == 200:
            items = res.json()
            print(f"\n{'ID':<5} | {'Product Name':<25} | {'Brand':<15} | {'Stock':<6} | {'Price':<6}")
            print("-" * 65)
            for item in items:
                prod = item["product"]
                print(f"{item['id']:<5} | {prod['product_name'][:24]:<25} | {prod['brands'][:14]:<15} | {prod['quantity']:<6} | ${prod['price']:<5.2f}")
    except requests.RequestException:
        print("[Error] Failed to connect to the Flask API Server.")

def view_single():
    item_id = input("Enter Item ID: ")
    res = requests.get(f"{BASE_URL}/{item_id}")
    if res.status_code == 200:
        data = res.json()["product"]
        print(f"\nName: {data['product_name']}\nBrand: {data['brands']}\nPrice: ${data['price']}\nStock: {data['quantity']}\nIngredients: {data['ingredients_text']}")
    else:
        print("[Error] Item not found.")

def add_manual():
    name = input("Product Name: ")
    brand = input("Brand: ")
    try:
        qty = int(input("Initial Stock Quantity: "))
        price = float(input("Price ($): "))
    except ValueError:
        print("[Error] Invalid input types for stock or price.")
        return

    payload = {"product_name": name, "brands": brand, "quantity": qty, "price": price}
    res = requests.post(BASE_URL, json=payload)
    if res.status_code == 201:
        print("Success: Item added manually!")

def add_barcode():
    barcode = input("Enter barcode (e.g., 0049000000443 for Coke): ")
    try:
        qty = int(input("Initial Stock Quantity: "))
        price = float(input("Price ($): "))
    except ValueError:
        print("[Error] Invalid inputs.")
        return

    payload = {"barcode": barcode, "quantity": qty, "price": price}
    res = requests.post(BASE_URL, json=payload)
    if res.status_code == 201:
        print(f"Success: Dynamic OpenFoodFacts match added! Named: {res.json()['product']['product_name']}")
    else:
        print("[Error] Failed to look up or save item.")

def update_item():
    item_id = input("Enter Item ID to update: ")
    print("Leave field blank if you don't want to change it.")
    qty = input("New Stock Quantity: ")
    price = input("New Price ($): ")
    
    payload = {}
    if qty: payload["quantity"] = int(qty)
    if price: payload["price"] = float(price)

    res = requests.patch(f"{BASE_URL}/{item_id}", json=payload)
    if res.status_code == 200:
        print("Success: Item updated successfully.")
    else:
        print("[Error] Update failed.")

def delete_item():
    item_id = input("Enter Item ID to delete: ")
    res = requests.delete(f"{BASE_URL}/{item_id}")
    if res.status_code == 200:
        print("Success: Item removed from database.")
    else:
        print("[Error] Item deletion failed.")

def main():
    while True:
        print_menu()
        choice = input("\nSelect an option (1-7): ")
        if choice == "1": view_all()
        elif choice == "2": view_single()
        elif choice == "3": add_manual()
        elif choice == "4": add_barcode()
        elif choice == "5": update_item()
        elif choice == "6": delete_item()
        elif choice == "7":
            print("Goodbye!")
            sys.exit(0)
        else:
            print("Invalid option. Try again.")

if __name__ == "__main__":
    main()