"""
app/qr/generator.py
Core QR-generation engine. Builds the raw string payload for each
supported QR type, then renders a customized PNG using the `qrcode`
library (with StyledPilImage for rounded modules) and Pillow (for
logo overlay).
"""

import os
import uuid
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
from PIL import Image

ERROR_LEVELS = {
    "L": ERROR_CORRECT_L,
    "M": ERROR_CORRECT_M,
    "Q": ERROR_CORRECT_Q,
    "H": ERROR_CORRECT_H,
}


# ---------------------------------------------------------------------------
# Payload builders: turn structured form input into the raw string that
# actually gets encoded into the QR code.
# ---------------------------------------------------------------------------

def build_payload(qr_type, fields):
    """
    fields: dict of form values relevant to the chosen qr_type.
    Returns the raw text/string to encode.
    """
    qr_type = qr_type.lower()

    if qr_type == "url" or qr_type == "social":
        return fields.get("url", "").strip()

    if qr_type == "text":
        return fields.get("text", "").strip()

    if qr_type == "phone":
        return f"tel:{fields.get('phone', '').strip()}"

    if qr_type == "email":
        subject = fields.get("subject", "")
        body = fields.get("body", "")
        return f"mailto:{fields.get('email', '').strip()}?subject={subject}&body={body}"

    if qr_type == "whatsapp":
        phone = fields.get("phone", "").strip().replace("+", "").replace(" ", "")
        message = fields.get("message", "")
        return f"https://wa.me/{phone}?text={message}"

    if qr_type == "wifi":
        ssid = fields.get("ssid", "")
        password = fields.get("password", "")
        encryption = fields.get("encryption", "WPA")  # WPA, WEP, nopass
        hidden = "true" if fields.get("hidden") else "false"
        return f"WIFI:T:{encryption};S:{ssid};P:{password};H:{hidden};;"

    if qr_type in ("vcard", "business_card"):
        name = fields.get("name", "")
        org = fields.get("organization", "")
        title = fields.get("job_title", "")
        phone = fields.get("phone", "")
        email = fields.get("email", "")
        website = fields.get("website", "")
        address = fields.get("address", "")
        return (
            "BEGIN:VCARD\nVERSION:3.0\n"
            f"N:{name}\nFN:{name}\nORG:{org}\nTITLE:{title}\n"
            f"TEL:{phone}\nEMAIL:{email}\nURL:{website}\nADR:;;{address}\n"
            "END:VCARD"
        )

    # fallback: treat unknown types as plain text
    return fields.get("text", "") or fields.get("data", "")


# ---------------------------------------------------------------------------
# Image rendering
# ---------------------------------------------------------------------------

def generate_qr_image(
    data,
    fg_color="#000000",
    bg_color="#FFFFFF",
    box_size=10,
    border=4,
    error_correction="M",
    rounded=False,
    logo_path=None,
):
    """
    Renders a customized QR code and returns a PIL.Image instance.
    """
    qr = qrcode.QRCode(
        version=None,  # auto-fit
        error_correction=ERROR_LEVELS.get(error_correction.upper(), ERROR_CORRECT_M),
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)

    if rounded:
        img = qr.make_image(
            image_factory=StyledPilImage,
            module_drawer=RoundedModuleDrawer(),
            fill_color=fg_color,
            back_color=bg_color,
        )
    else:
        img = qr.make_image(fill_color=fg_color, back_color=bg_color)

    img = img.convert("RGB")

    if logo_path and os.path.exists(logo_path):
        img = _overlay_logo(img, logo_path)

    return img


def _overlay_logo(qr_img, logo_path):
    """Pastes a logo in the center of the QR code, sized to ~22% of the QR width
    so error correction (recommended level H when using a logo) can still recover data."""
    qr_img = qr_img.copy()
    logo = Image.open(logo_path).convert("RGBA")

    qr_w, qr_h = qr_img.size
    logo_size = int(qr_w * 0.22)
    logo = logo.resize((logo_size, logo_size), Image.LANCZOS)

    # White rounded backing so the logo is legible against any fg color
    backing = Image.new("RGBA", (logo_size + 16, logo_size + 16), (255, 255, 255, 255))
    backing.paste(logo, (8, 8), mask=logo)

    pos = ((qr_w - backing.width) // 2, (qr_h - backing.height) // 2)
    qr_img.paste(backing, pos, mask=backing)
    return qr_img.convert("RGB")


def save_image(img, folder, fmt="PNG"):
    """Saves a PIL image to disk with a unique filename and returns the filename."""
    ext = fmt.lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(folder, filename)
    save_fmt = "JPEG" if ext in ("jpg", "jpeg") else fmt.upper()
    if save_fmt == "JPEG":
        img = img.convert("RGB")
    img.save(path, save_fmt)
    return filename
