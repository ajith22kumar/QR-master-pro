"""
app/qr/forms.py
A single form handles every QR type. Type-specific fields are all
declared as Optional() at the WTForms level and shown/hidden in the
template via JavaScript based on the selected `qr_type`; build_payload()
in generator.py picks out only the fields relevant to that type.
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField, TextAreaField, SelectField, IntegerField, BooleanField, SubmitField
)
from wtforms.validators import DataRequired, Optional, Length, NumberRange

QR_TYPE_CHOICES = [
    ("url", "Website URL"),
    ("text", "Plain Text"),
    ("phone", "Phone Number"),
    ("email", "Email Address"),
    ("whatsapp", "WhatsApp Link"),
    ("wifi", "WiFi Credentials"),
    ("vcard", "Contact (vCard)"),
    ("social", "Social Media Link"),
    ("business_card", "Business Card"),
]

ERROR_CORRECTION_CHOICES = [
    ("L", "L - Low (~7%)"),
    ("M", "M - Medium (~15%)"),
    ("Q", "Q - Quartile (~25%)"),
    ("H", "H - High (~30%, best with logos)"),
]


class QRGenerateForm(FlaskForm):
    title = StringField("Title", validators=[Optional(), Length(max=150)])
    qr_type = SelectField("QR Type", choices=QR_TYPE_CHOICES, validators=[DataRequired()])

    # --- type-specific fields (all optional at form level; validated in route) ---
    url = StringField("URL", validators=[Optional(), Length(max=2000)])
    text = TextAreaField("Text", validators=[Optional(), Length(max=2000)])
    phone = StringField("Phone Number", validators=[Optional(), Length(max=30)])
    email = StringField("Email", validators=[Optional(), Length(max=120)])
    subject = StringField("Subject", validators=[Optional(), Length(max=200)])
    body = TextAreaField("Message Body", validators=[Optional(), Length(max=1000)])
    message = TextAreaField("WhatsApp Message", validators=[Optional(), Length(max=1000)])
    ssid = StringField("WiFi Network Name (SSID)", validators=[Optional(), Length(max=100)])
    password = StringField("WiFi Password", validators=[Optional(), Length(max=100)])
    encryption = SelectField(
        "Encryption", choices=[("WPA", "WPA/WPA2"), ("WEP", "WEP"), ("nopass", "None")],
        validators=[Optional()],
    )
    hidden = BooleanField("Hidden Network")
    name = StringField("Full Name", validators=[Optional(), Length(max=120)])
    organization = StringField("Organization", validators=[Optional(), Length(max=120)])
    job_title = StringField("Job Title", validators=[Optional(), Length(max=120)])
    website = StringField("Website", validators=[Optional(), Length(max=200)])
    address = StringField("Address", validators=[Optional(), Length(max=300)])

    # --- customization ---
    fg_color = StringField("Foreground Color", default="#000000")
    bg_color = StringField("Background Color", default="#FFFFFF")
    size = IntegerField("Box Size", default=10, validators=[NumberRange(min=4, max=30)])
    border = IntegerField("Border", default=4, validators=[NumberRange(min=0, max=10)])
    rounded = BooleanField("Rounded Corners")
    error_correction = SelectField(
        "Error Correction", choices=ERROR_CORRECTION_CHOICES, default="M"
    )
    logo = FileField(
        "Logo (optional)", validators=[FileAllowed(["png", "jpg", "jpeg"], "Images only.")]
    )
    download_format = SelectField(
        "Download Format", choices=[("png", "PNG"), ("jpg", "JPG"), ("svg", "SVG")], default="png"
    )
    save_to_history = BooleanField("Save to my history", default=True)

    submit = SubmitField("Generate QR Code")
