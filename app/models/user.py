"""
app/models/user.py
Registered-user model. Passwords are never stored in plain text -
werkzeug's generate_password_hash/check_password_hash (PBKDF2-SHA256) is used.
"""

from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120))
    is_active_account = db.Column(db.Boolean, default=True)
    is_admin = db.Column(db.Boolean, default=False)
    email_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    qr_codes = db.relationship(
        "QRCode", backref="owner", lazy="dynamic", cascade="all, delete-orphan"
    )

    # --- password helpers ---
    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    # Flask-Login required property override (account can be disabled by admin)
    @property
    def is_active(self):
        return self.is_active_account

    def __repr__(self):
        return f"<User {self.username}>"
