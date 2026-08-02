import hashlib
import hmac
import json

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.catalog.models import MenuItem, Restaurant
from apps.identity.models import Role, User
from apps.ordering.models import Order, OrderStatus
from apps.payments.models import PaymentIntent


@pytest.fixture
def api():
    return APIClient()


def make_user(username, role, password="password123"):
    return User.objects.create_user(username=username, password=password, role=role)


@pytest.mark.django_db
def test_health(api):
    resp = api.get("/health/")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.django_db
def test_register_login_me(api):
    r = api.post(
        "/v1/auth/register",
        {"username": "alice", "email": "a@ex.com", "password": "password123", "role": "customer"},
        format="json",
    )
    assert r.status_code == 201
    token = api.post(
        "/v1/auth/login",
        {"username": "alice", "password": "password123"},
        format="json",
    ).json()
    api.credentials(HTTP_AUTHORIZATION=f"Bearer {token['access']}")
    me = api.get("/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["username"] == "alice"


@pytest.mark.django_db
def test_order_idempotency_and_payment_webhook(api):
    customer = make_user("cust1", Role.CUSTOMER)
    owner = make_user("rest1", Role.RESTAURANT)
    restaurant = Restaurant.objects.create(owner_id=owner.id, name="Pizza Place")
    item = MenuItem.objects.create(
        restaurant=restaurant, name="Margherita", price_cents=1200, is_available=True
    )

    api.force_authenticate(user=customer)
    api.post("/v1/carts/me", {"menu_item_id": item.id, "quantity": 2}, format="json")
    r1 = api.post("/v1/orders", {}, format="json", HTTP_IDEMPOTENCY_KEY="key-1")
    r2 = api.post("/v1/orders", {}, format="json", HTTP_IDEMPOTENCY_KEY="key-1")
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["id"] == r2.json()["id"]
    assert Order.objects.count() == 1

    order = Order.objects.get()
    intent = PaymentIntent.objects.get(order_id=order.id)
    assert order.status == OrderStatus.PAYMENT_PENDING

    body = {
        "id": "evt_1",
        "type": "payment_intent.succeeded",
        "data": {"provider_intent_id": intent.provider_intent_id},
    }
    raw = json.dumps(body).encode()
    sig = hmac.new(b"test-webhook-secret", raw, hashlib.sha256).hexdigest()
    api.credentials()
    wh = api.post(
        "/v1/webhooks/payments",
        data=raw,
        content_type="application/json",
        HTTP_X_PAYMENT_SIGNATURE=sig,
    )
    assert wh.status_code == 200
    order.refresh_from_db()
    assert order.status == OrderStatus.PAID

    # Replay webhook — no double transition / duplicate effect
    wh2 = api.post(
        "/v1/webhooks/payments",
        data=raw,
        content_type="application/json",
        HTTP_X_PAYMENT_SIGNATURE=sig,
    )
    assert wh2.json()["status"] == "duplicate"


@pytest.mark.django_db
def test_dispatch_claim(api):
    customer = make_user("cust2", Role.CUSTOMER)
    owner = make_user("rest2", Role.RESTAURANT)
    driver = make_user("drv1", Role.DRIVER)
    restaurant = Restaurant.objects.create(owner_id=owner.id, name="Burger Co")
    item = MenuItem.objects.create(
        restaurant=restaurant, name="Burger", price_cents=900, is_available=True
    )

    api.force_authenticate(user=customer)
    api.post("/v1/carts/me", {"menu_item_id": item.id, "quantity": 1}, format="json")
    order_id = api.post("/v1/orders", {}, format="json", HTTP_IDEMPOTENCY_KEY="k2").json()["id"]
    intent = PaymentIntent.objects.get(order_id=order_id)
    body = {
        "id": "evt_2",
        "type": "payment_intent.succeeded",
        "data": {"provider_intent_id": intent.provider_intent_id},
    }
    raw = json.dumps(body).encode()
    sig = hmac.new(b"test-webhook-secret", raw, hashlib.sha256).hexdigest()
    api.credentials()
    api.post(
        "/v1/webhooks/payments",
        data=raw,
        content_type="application/json",
        HTTP_X_PAYMENT_SIGNATURE=sig,
    )

    api.force_authenticate(user=owner)
    for st in ("accepted", "preparing", "ready"):
        resp = api.post(f"/v1/orders/{order_id}/restaurant-status", {"status": st}, format="json")
        assert resp.status_code == 200, resp.content

    api.force_authenticate(user=driver)
    api.post(
        "/v1/drivers/location",
        {"latitude": "40.712800", "longitude": "-74.006000", "is_available": True},
        format="json",
    )
    claim = api.post(f"/v1/deliveries/{order_id}/claim", {}, format="json")
    assert claim.status_code == 201
    complete = api.post(f"/v1/deliveries/{order_id}/complete", {}, format="json")
    assert complete.status_code == 200
    order = Order.objects.get(pk=order_id)
    assert order.status == OrderStatus.DELIVERED
