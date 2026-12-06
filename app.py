"""Web application for the Smart Quote Request Assistant."""

import os
from database import save_quote
from flask import Flask, render_template, request
from quote_service import (
    calculate_estimate,
    classify_job,
    validate_email,
    validate_phone,
    validate_text,
)

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None

    if request.method == "POST":
        try:
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip()
            phone = request.form.get("phone", "").strip()
            location = request.form.get("location", "").strip()
            service = request.form.get("service", "").strip()
            surface = request.form.get("surface", "").strip()
            condition = request.form.get("condition", "").strip()
            finish = request.form.get("finish", "").strip()
            damage = request.form.get("damage", "")
            photos = request.form.get("photos", "")
            area = request.form.get("area", "")

            if not name or not location:
                raise ValueError("Please complete all required fields.")

            if not validate_email(email):
                raise ValueError("Please enter a valid email address.")

            if not validate_phone(phone):
                raise ValueError("Please enter a valid phone number.")

            if not all(
                validate_text(value)
                for value in [service, surface, condition, finish]
            ):
                raise ValueError("Please enter valid job information.")

            if damage not in ("yes", "no") or photos not in ("yes", "no"):
                raise ValueError("Please select yes or no.")

            minimum, maximum = calculate_estimate(area, damage)

            complexity, inspection = classify_job(
                condition, finish, damage, photos
            )
            save_quote(minimum, maximum, complexity, inspection)
            result = {
                "name": name,
                "minimum": f"${minimum:,.2f}",
                "maximum": f"${maximum:,.2f}",
                "complexity": complexity,
                "inspection": inspection,
            }

        except ValueError as exc:
            error = str(exc)

    return render_template(
        "index.html", result=result, error=error
    )


@app.route("/health")
def health():
    """Health check endpoint for deployment monitoring."""

    return {
        "status": "healthy",
        "environment": os.getenv("APP_ENV", "development"),
        "version": os.getenv("APP_VERSION", "2.0.0"),
    }, 200


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8080")),
    )