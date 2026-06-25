"""
app/dashboard/routes.py
Registered-user dashboard: summary stats + Chart.js data for
QR-type distribution and monthly usage.
"""

from datetime import datetime
from collections import OrderedDict

from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from sqlalchemy import func

from app.extensions import db
from app.models.qrcode import QRCode

dashboard_bp = Blueprint("dashboard", __name__, template_folder="../templates/dashboard")


@dashboard_bp.route("/")
@login_required
def index():
    user_id = current_user.id

    total_qr = QRCode.query.filter_by(user_id=user_id).count()
    total_downloads = (
        db.session.query(func.coalesce(func.sum(QRCode.download_count), 0))
        .filter(QRCode.user_id == user_id)
        .scalar()
    )

    # QR type distribution
    type_rows = (
        db.session.query(QRCode.qr_type, func.count(QRCode.id))
        .filter(QRCode.user_id == user_id)
        .group_by(QRCode.qr_type)
        .all()
    )
    type_labels = [row[0] for row in type_rows]
    type_counts = [row[1] for row in type_rows]

    # Monthly usage for the last 6 months
    today = datetime.utcnow().replace(day=1)
    monthly_counts = OrderedDict()
    bucket_starts = []
    for i in range(5, -1, -1):
        year = today.year
        month = today.month - i
        while month <= 0:
            month += 12
            year -= 1
        bucket_starts.append((year, month))

    for year, month in bucket_starts:
        label = datetime(year, month, 1).strftime("%b %Y")
        if month == 12:
            next_month = datetime(year + 1, 1, 1)
        else:
            next_month = datetime(year, month + 1, 1)
        count = QRCode.query.filter(
            QRCode.user_id == user_id,
            QRCode.created_at >= datetime(year, month, 1),
            QRCode.created_at < next_month,
        ).count()
        monthly_counts[label] = count

    recent = (
        QRCode.query.filter_by(user_id=user_id)
        .order_by(QRCode.created_at.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "dashboard/index.html",
        total_qr=total_qr,
        total_downloads=total_downloads,
        type_labels=type_labels,
        type_counts=type_counts,
        month_labels=list(monthly_counts.keys()),
        month_counts=list(monthly_counts.values()),
        recent=recent,
    )


@dashboard_bp.route("/api/stats")
@login_required
def api_stats():
    """JSON endpoint, e.g. for AJAX refresh of dashboard widgets."""
    user_id = current_user.id
    total_qr = QRCode.query.filter_by(user_id=user_id).count()
    total_downloads = (
        db.session.query(func.coalesce(func.sum(QRCode.download_count), 0))
        .filter(QRCode.user_id == user_id)
        .scalar()
    )
    return jsonify({"total_qr": total_qr, "total_downloads": total_downloads})
