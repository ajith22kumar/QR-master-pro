"""
tests/test_qr.py
Tests for payload building, image generation, the generate/download routes,
and history search/filter/delete.
"""

import io
from app.qr.generator import build_payload, generate_qr_image
from app.models.qrcode import QRCode
from tests.conftest import register_user, login_user


# ---------------------------------------------------------------------
# Payload builders (pure functions - fast unit tests)
# ---------------------------------------------------------------------

def test_build_payload_url():
    assert build_payload("url", {"url": "https://example.com"}) == "https://example.com"


def test_build_payload_phone():
    assert build_payload("phone", {"phone": "+15551234567"}) == "tel:+15551234567"


def test_build_payload_wifi():
    payload = build_payload("wifi", {"ssid": "HomeNet", "password": "secret", "encryption": "WPA"})
    assert "S:HomeNet" in payload
    assert "P:secret" in payload
    assert payload.startswith("WIFI:")


def test_build_payload_vcard():
    payload = build_payload("vcard", {"name": "Jane Doe", "email": "jane@example.com"})
    assert "BEGIN:VCARD" in payload
    assert "FN:Jane Doe" in payload
    assert "END:VCARD" in payload


def test_build_payload_whatsapp():
    payload = build_payload("whatsapp", {"phone": "+1 555 111 2222", "message": "Hi"})
    assert payload.startswith("https://wa.me/15551112222")


# ---------------------------------------------------------------------
# Image generation (qrcode + Pillow)
# ---------------------------------------------------------------------

def test_generate_qr_image_returns_image():
    img = generate_qr_image("https://example.com", fg_color="#000000", bg_color="#FFFFFF")
    assert img.size[0] > 0 and img.size[1] > 0


def test_generate_qr_image_rounded():
    img = generate_qr_image("Hello", rounded=True)
    assert img.mode == "RGB"


# ---------------------------------------------------------------------
# Routes: generate / download / history
# ---------------------------------------------------------------------

def test_guest_can_generate_qr(client):
    resp = client.post(
        "/qr/generate",
        data={"qr_type": "url", "url": "https://example.com", "fg_color": "#000000",
              "bg_color": "#FFFFFF", "size": 10, "border": 4, "error_correction": "M",
              "download_format": "png"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Your QR Code is Ready" in resp.data


def test_guest_qr_not_saved_to_history(client, app):
    client.post(
        "/qr/generate",
        data={"qr_type": "text", "text": "hello world", "fg_color": "#000000",
              "bg_color": "#FFFFFF", "size": 10, "border": 4, "error_correction": "M",
              "download_format": "png"},
        follow_redirects=True,
    )
    with app.app_context():
        assert QRCode.query.count() == 0


def test_logged_in_user_qr_saved_to_history(client, app):
    register_user(client)
    login_user(client)
    client.post(
        "/qr/generate",
        data={"qr_type": "text", "text": "saved qr", "fg_color": "#000000",
              "bg_color": "#FFFFFF", "size": 10, "border": 4, "error_correction": "M",
              "download_format": "png", "save_to_history": "y"},
        follow_redirects=True,
    )
    with app.app_context():
        assert QRCode.query.count() == 1
        record = QRCode.query.first()
        assert record.data_payload == "saved qr"


def test_history_search_and_filter(client, app):
    register_user(client)
    login_user(client)
    client.post("/qr/generate", data={
        "qr_type": "text", "text": "first", "title": "Alpha", "fg_color": "#000000",
        "bg_color": "#FFFFFF", "size": 10, "border": 4, "error_correction": "M",
        "download_format": "png", "save_to_history": "y"}, follow_redirects=True)
    client.post("/qr/generate", data={
        "qr_type": "url", "url": "https://x.com", "title": "Beta", "fg_color": "#000000",
        "bg_color": "#FFFFFF", "size": 10, "border": 4, "error_correction": "M",
        "download_format": "png", "save_to_history": "y"}, follow_redirects=True)

    resp = client.get("/qr/history?q=Alpha")
    assert b"Alpha" in resp.data
    assert b"Beta" not in resp.data

    resp = client.get("/qr/history?type=url")
    assert b"Beta" in resp.data
    assert b"Alpha" not in resp.data


def test_delete_qr_removes_record(client, app):
    register_user(client)
    login_user(client)
    client.post("/qr/generate", data={
        "qr_type": "text", "text": "to delete", "fg_color": "#000000",
        "bg_color": "#FFFFFF", "size": 10, "border": 4, "error_correction": "M",
        "download_format": "png", "save_to_history": "y"}, follow_redirects=True)

    with app.app_context():
        record = QRCode.query.first()
        qr_id = record.id

    resp = client.post(f"/qr/history/{qr_id}/delete", follow_redirects=True)
    assert resp.status_code == 200
    with app.app_context():
        assert QRCode.query.get(qr_id) is None


def test_cannot_delete_other_users_qr(client, app):
    register_user(client, username="alice", email="alice@example.com")
    login_user(client, email="alice@example.com")
    client.post("/qr/generate", data={
        "qr_type": "text", "text": "alice qr", "fg_color": "#000000",
        "bg_color": "#FFFFFF", "size": 10, "border": 4, "error_correction": "M",
        "download_format": "png", "save_to_history": "y"}, follow_redirects=True)
    with app.app_context():
        qr_id = QRCode.query.first().id
    client.get("/auth/logout")

    register_user(client, username="bob", email="bob@example.com")
    login_user(client, email="bob@example.com")
    resp = client.post(f"/qr/history/{qr_id}/delete")
    assert resp.status_code == 404
