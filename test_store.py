from jsonschema import validate
import pytest
import schemas
import api_helpers
from hamcrest import assert_that, contains_string, is_
import time
import random


@pytest.fixture
def new_pet_and_order():
    pet_id = int(time.time() * 1000) % 100000 + random.randint(1000, 9999)
    
    pet_data = {
        "id": pet_id,
        "name": f"test_pet_{pet_id}",
        "type": "dog",
        "status": "available"
    }
    
    response = api_helpers.post_api_data("/pets", pet_data)
    assert response.status_code == 201
    
    order_data = {"pet_id": pet_id}
    order_response = api_helpers.post_api_data("/store/order", order_data)
    assert order_response.status_code == 201
    
    order_id = order_response.json()["id"]
    
    yield {"pet_id": pet_id, "order_id": order_id}


@pytest.mark.parametrize("status", ["pending", "sold", "available"])
def test_patch_order_by_id(new_pet_and_order, status):
    order_id = new_pet_and_order["order_id"]
    endpoint = f"/store/order/{order_id}"
    
    response = api_helpers.patch_api_data(endpoint, {"status": status})
    
    assert response.status_code == 200
    response_data = response.json()
    
    assert_that(response_data.get("message"), is_("Order and pet status updated successfully"))
    assert response_data["message"] == "Order and pet status updated successfully"


def test_patch_order_not_found():
    fake_order_id = "nonexistent-order-id-12345"
    endpoint = f"/store/order/{fake_order_id}"
    
    response = api_helpers.patch_api_data(endpoint, {"status": "sold"})
    
    assert response.status_code == 404
    response_data = response.json()
    assert_that(response_data.get("message"), contains_string("not found"))
