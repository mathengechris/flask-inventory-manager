# test_app.py
from unittest.mock import patch
import pytest
from app import app, inventory

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_get_inventory(client):
    """Test reading entire database state"""
    response = client.get('/inventory')
    assert response.status_code == 200
    assert len(response.json) >= 2

def test_get_single_item(client):
    """Test reading an individual element by ID"""
    response = client.get('/inventory/1')
    assert response.status_code == 200
    assert response.json['product']['product_name'] == "Organic Almond Milk"

def test_add_manual_item(client):
    """Test explicit manual POST payloads"""
    payload = {"product_name": "Greek Yogurt", "brands": "Chobani", "quantity": 12, "price": 1.20}
    response = client.post('/inventory', json=payload)
    assert response.status_code == 201
    assert response.json['product']['product_name'] == "Greek Yogurt"

@patch('app.requests.get')
def test_add_barcode_item_mocked(mock_get, client):
    """Test barcode route with mocked external API responses"""
    # Setup mock dictionary structure conforming to OpenFoodFacts
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {
        "status": 1,
        "product": {
            "product_name": "Mocked Soda Pop",
            "brands": "Mocked Brand Corp",
            "ingredients_text": "Carbonated water, high fructose syrup"
        }
    }
    
    payload = {"barcode": "123456789", "quantity": 2, "price": 1.99}
    response = client.post('/inventory', json=payload)
    
    assert response.status_code == 201
    assert response.json['product']['product_name'] == "Mocked Soda Pop"

def test_patch_item(client):
    """Test selective data adjustment update paths"""
    payload = {"quantity": 99, "price": 5.99}
    response = client.patch('/inventory/1', json=payload)
    assert response.status_code == 200
    assert response.json['product']['quantity'] == 99
    assert response.json['product']['price'] == 5.99

def test_delete_item(client):
    """Test system purge capability"""
    response = client.delete('/inventory/2')
    assert response.status_code == 200
    
    # Assert it was dropped out of local storage tracking
    check_response = client.get('/inventory/2')
    assert check_response.status_code == 404