"""
app/qr/routes.py
Generation (guest + registered), download, and history management.
Guests can generate and download QR codes but cannot save them to history.
"""

import os
from flask import (
    Blueprint, render_template, redirect, url_for, flash, request,
    send_from_directory, current_app, abort
)
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename

import qrcode
from qrcode.image.svg import SvgPathImage

from app.extensions import db
from app.models.qrcode import QRCode, Download, ActivityLog
from app.qr.forms import QRGenerateForm
from app.qr.generator import build_payload, generate_qr_image, save_image

qr_bp = Blueprint("qr", __name__, template_folder="../templates/qr")

FORM_FIELDS = [
    "url", "text", "phone", "email", "subject", "body", "message", "ssid",
    "password", "encryption", "hidden", "name", "organization", "job_title",
    "website", "address",
]


@qr_bp.route("/qr/generate", methods=["GET", "POST"])
def generate():
    form = QRGenerateForm()

    if form.validate_on_submit():
        qr_type = form.qr_type.data
        fields = {key: getattr(form, key).data for key in FORM_FIELDS}
        payload = build_payload(qr_type, fields)

        if not payload or not payload.strip():
            flash("Please fill in the required field(s) for the selected QR type.", "warning")
            return render_template("qr/generate.html", form=form)

        # Handle optional logo upload
        logo_path = None
        logo_filename_stored = None
        if form.logo.data:
            filename = secure_filename(form.logo.data.filename)
            ext = filename.rsplit(".", 1)[-1].lower()
            logo_filename_stored = f"{os.urandom(8).hex()}.{ext}"
            logo_path = os.path.join(current_app.config["LOGO_FOLDER"], logo_filename_stored)
            form.logo.data.save(logo_path)

        img = generate_qr_image(
            data=payload,
            fg_color=form.fg_color.data or "#000000",
            bg_color=form.bg_color.data or "#FFFFFF",
            box_size=form.size.data,
            border=form.border.data,
            error_correction=form.error_correction.data,
            rounded=form.rounded.data,
            logo_path=logo_path,
        )

        image_filename = save_image(img, current_app.config["QR_FOLDER"], fmt="PNG")

        qr_record = None
        if current_user.is_authenticated and form.save_to_history.data:
            qr_record = QRCode(
                user_id=current_user.id,
                title=form.title.data or f"{qr_type.title()} QR Code",
                qr_type=qr_type,
                data_payload=payload,
                fg_color=form.fg_color.data,
                bg_color=form.bg_color.data,
                size=form.size.data,
                border=form.border.data,
                rounded=form.rounded.data,
                error_correction=form.error_correction.data,
                logo_filename=logo_filename_stored,
                image_filename=image_filename,
            )
            db.session.add(qr_record)
            db.session.add(ActivityLog(
                user_id=current_user.id, action="generate_qr", details=f"type={qr_type}"
            ))
            db.session.commit()

        return render_template(
            "qr/result.html",
            image_filename=image_filename,
            qr_record=qr_record,
            qr_type=qr_type,
            saved=bool(qr_record),
        )

    return render_template("qr/generate.html", form=form)


@qr_bp.route("/qr/download/<filename>")
def download(filename):
    fmt = request.args.get("fmt", "png").lower()
    folder = current_app.config["QR_FOLDER"]
    full_path = os.path.join(folder, filename)
    if not os.path.exists(full_path):
        abort(404)

    record = QRCode.query.filter_by(image_filename=filename).first()
    if record:
        record.download_count = (record.download_count or 0) + 1
        db.session.add(Download(qr_code_id=record.id, file_format=fmt))
        db.session.commit()

    if fmt == "svg":
        # Re-render as SVG (path-based) using the same payload/colors.
        svg_filename = filename.rsplit(".", 1)[0] + ".svg"
        svg_path = os.path.join(folder, svg_filename)
        if not os.path.exists(svg_path) and record:
            img = qrcode.make(
                record.data_payload, image_factory=SvgPathImage,
                error_correction=4,
            )
            img.save(svg_path)
        if os.path.exists(svg_path):
            return send_from_directory(folder, svg_filename, as_attachment=True)
        abort(404)

    if fmt == "jpg":
        from PIL import Image
        jpg_filename = filename.rsplit(".", 1)[0] + ".jpg"
        jpg_path = os.path.join(folder, jpg_filename)
        if not os.path.exists(jpg_path):
            Image.open(full_path).convert("RGB").save(jpg_path, "JPEG")
        return send_from_directory(folder, jpg_filename, as_attachment=True)

    return send_from_directory(folder, filename, as_attachment=True)


@qr_bp.route("/qr/history")
@login_required
def history():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("q", "", type=str).strip()
    qr_type_filter = request.args.get("type", "", type=str)
    sort = request.args.get("sort", "newest")

    query = QRCode.query.filter_by(user_id=current_user.id)

    if search:
        query = query.filter(QRCode.title.ilike(f"%{search}%"))
    if qr_type_filter:
        query = query.filter_by(qr_type=qr_type_filter)

    if sort == "oldest":
        query = query.order_by(QRCode.created_at.asc())
    elif sort == "most_downloaded":
        query = query.order_by(QRCode.download_count.desc())
    else:
        query = query.order_by(QRCode.created_at.desc())

    pagination = query.paginate(page=page, per_page=10, error_out=False)

    return render_template(
        "qr/history.html",
        pagination=pagination,
        items=pagination.items,
        search=search,
        qr_type_filter=qr_type_filter,
        sort=sort,
    )


@qr_bp.route("/qr/history/<int:qr_id>")
@login_required
def view_detail(qr_id):
    record = QRCode.query.filter_by(id=qr_id, user_id=current_user.id).first_or_404()
    return render_template("qr/detail.html", record=record)


@qr_bp.route("/qr/history/<int:qr_id>/delete", methods=["POST"])
@login_required
def delete(qr_id):
    record = QRCode.query.filter_by(id=qr_id, user_id=current_user.id).first_or_404()

    folder = current_app.config["QR_FOLDER"]
    for fname in [record.image_filename]:
        path = os.path.join(folder, fname)
        if os.path.exists(path):
            os.remove(path)

    db.session.delete(record)
    db.session.add(ActivityLog(user_id=current_user.id, action="delete_qr", details=f"id={qr_id}"))
    db.session.commit()
    flash("QR code deleted.", "info")
    return redirect(url_for("qr.history"))
