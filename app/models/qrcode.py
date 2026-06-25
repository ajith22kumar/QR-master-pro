"""
app/models/qrcode.py
QRCode  -> one row per generated/saved QR code.
Download -> one row per download event (for analytics / activity log).
"""

from datetime import datetime
from app.extensions import db


class QRCode(db.Model):
    __tablename__ = "qr_codes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)

    title = db.Column(db.String(150), nullable=False, default="Untitled QR")
    qr_type = db.Column(db.String(30), nullable=False, index=True)  # url, text, phone, email, whatsapp, wifi, vcard, social, business_card
    data_payload = db.Column(db.Text, nullable=False)  # raw text encoded into the QR

    # Customization
    fg_color = db.Column(db.String(20), default="#000000")
    bg_color = db.Column(db.String(20), default="#FFFFFF")
    size = db.Column(db.Integer, default=10)        # box_size for qrcode lib
    border = db.Column(db.Integer, default=4)
    rounded = db.Column(db.Boolean, default=False)
    error_correction = db.Column(db.String(1), default="M")  # L, M, Q, H
    logo_filename = db.Column(db.String(255), nullable=True)

    image_filename = db.Column(db.String(255), nullable=False)

    download_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    downloads = db.relationship(
        "Download", backref="qr_code", lazy="dynamic", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<QRCode {self.id} {self.qr_type}>"


class Download(db.Model):
    __tablename__ = "downloads"

    id = db.Column(db.Integer, primary_key=True)
    qr_code_id = db.Column(db.Integer, db.ForeignKey("qr_codes.id"), nullable=False, index=True)
    file_format = db.Column(db.String(10), default="png")  # png, jpg, svg
    downloaded_at = db.Column(db.DateTime, default=datetime.utcnow)


class ActivityLog(db.Model):
    __tablename__ = "activity_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
