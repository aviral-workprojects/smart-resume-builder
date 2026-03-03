from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, current_app
)
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from datetime import datetime
import os

from services.text_extractor import extract_text_from_resume
from services.resume_parser import parse_resume_text

cv_import_bp = Blueprint("cv_import", __name__)

@cv_import_bp.route("/resume/upload", methods=["GET", "POST"])
@login_required
def upload_resume():
    if request.method == "POST":
        file = request.files.get("resume_file")

        if not file or file.filename == "":
            flash("Please upload a resume file", "danger")
            return redirect(request.url)

        filename = secure_filename(
            f"{current_user.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}"
        )

        upload_path = os.path.join(
            current_app.config["UPLOAD_FOLDER"], filename
        )
        file.save(upload_path)

        # -------- TEXT EXTRACTION --------
        text = extract_text_from_resume(upload_path)

        # -------- PARSING --------
        parsed = parse_resume_text(text)

        # -------- DB ACCESS (SAFE) --------
        db = current_app.extensions["sqlalchemy"].db
        Resume = current_app.extensions["sqlalchemy"].db.Model._decl_class_registry["Resume"]

        resume = Resume(
            user_id=current_user.id,
            title="Imported Resume",
            template_name="template1",

            full_name=parsed.get("full_name"),
            email=parsed.get("email"),
            phone=parsed.get("phone"),

            summary=parsed.get("summary"),
            skills=parsed.get("skills"),
            experience=parsed.get("experience"),
            education=parsed.get("education"),
            projects=parsed.get("projects"),
            certifications=parsed.get("certifications"),
        )

        db.session.add(resume)
        db.session.commit()

        flash("Resume imported successfully. Please review & edit.", "success")
        return redirect(url_for("edit_resume", resume_id=resume.id))

    return render_template("upload_resume.html")
