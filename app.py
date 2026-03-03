import os
import io
from datetime import datetime

from flask import (
    Flask, render_template, redirect,
    url_for, request, flash, send_file
)

from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, UserMixin,
    login_user, login_required,
    logout_user, current_user
)

from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import pdfkit

# ================== ✅ SERVICES IMPORT (FIXED) ==================
from services.text_extractor import extract_text_from_file

from services.resume_parser import auto_fill_resume_fields

# ================================================================


# ======================================================
# APP CONFIG
# ======================================================
app = Flask(__name__)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app.config["SECRET_KEY"] = "smart-resume-2025"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(
    BASE_DIR, "instance", "smart_resume.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, "static", "uploads")
app.config["ALLOWED_RESUME_EXTENSIONS"] = {"pdf", "doc", "docx"}

db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"


# ======================================================
# WKHTMLTOPDF CONFIG
# ======================================================
WKHTMLTOPDF_PATH = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"

pdf_config = pdfkit.configuration(
    wkhtmltopdf=WKHTMLTOPDF_PATH
)

PDF_OPTIONS = {
    "enable-local-file-access": "",
    "quiet": ""
}


# ======================================================
# TEMPLATE META
# ======================================================
TEMPLATE_META = {
    "template1": {"label": "Modern Professional", "desc": "Clean · ATS Friendly"},
    "template2": {"label": "Corporate Blue", "desc": "Formal · Recruiter Ready"},
    "template3": {"label": "Creative Minimal", "desc": "Stylish · Modern"},
    "template4": {"label": "Executive Black", "desc": "Leadership · Premium"},
    "template5": {"label": "Fresh Graduate", "desc": "Simple · Entry Level"},
    "template6": {"label": "Purple Pro", "desc": "Modern · Premium"},
    "template7": {"label": "Tech Focused", "desc": "Developer · Clean"},
    "template8": {"label": "Classic Resume", "desc": "Traditional · Safe"},
    "template9": {"label": "Elegant Grey", "desc": "Balanced · Professional"},
    "template10": {"label": "Startup Ready", "desc": "Bold · Modern"},
}


# ======================================================
# DATABASE MODELS
# ======================================================
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)


class Resume(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    title = db.Column(db.String(120))
    template_name = db.Column(db.String(50))

    full_name = db.Column(db.String(120))
    email = db.Column(db.String(120))
    phone = db.Column(db.String(50))
    location = db.Column(db.String(120))

    profile_pic = db.Column(db.String(200))

    summary = db.Column(db.Text)
    skills = db.Column(db.Text)
    experience = db.Column(db.Text)
    education = db.Column(db.Text)
    projects = db.Column(db.Text)
    certifications = db.Column(db.Text)
    languages = db.Column(db.Text)
    awards = db.Column(db.Text)

    updated_at = db.Column(db.DateTime, default=datetime.utcnow)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


with app.app_context():
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    db.create_all()


# ======================================================
# HELPERS
# ======================================================
def save_image(file):
    if file and file.filename:
        filename = secure_filename(
            f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}"
        )
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
        return filename
    return None


# ======================================================
# ROUTES
# ======================================================
@app.route("/")
def home():
    return render_template("home.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        user = User(
            full_name=request.form.get("full_name"),
            email=request.form.get("email"),
            password_hash=generate_password_hash(request.form.get("password"))
        )
        try:
            db.session.add(user)
            db.session.commit()
            flash("Account created successfully. Please login.", "success")
            return redirect(url_for("login"))
        except:
            db.session.rollback()
            flash("Email already exists.", "danger")

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(email=request.form.get("email")).first()
        if user and check_password_hash(
            user.password_hash, request.form.get("password")
        ):
            login_user(user)
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))


@app.route("/dashboard")
@login_required
def dashboard():
    resumes = Resume.query.filter_by(user_id=current_user.id).all()
    return render_template("dashboard.html", resumes=resumes)


@app.route("/templates")
@login_required
def choose_template():
    return render_template("choose_template.html", templates=TEMPLATE_META)


@app.route("/resume/new/<template_name>", methods=["GET", "POST"])
@login_required
def new_resume(template_name):
    if request.method == "POST":
        resume = Resume(
            user_id=current_user.id,
            title=request.form.get("title"),
            template_name=template_name,
            full_name=request.form.get("full_name"),
            email=request.form.get("email"),
            phone=request.form.get("phone"),
            location=request.form.get("location"),
            profile_pic=save_image(request.files.get("profile_pic")),
            summary=request.form.get("summary"),
            skills=request.form.get("skills"),
            experience=request.form.get("experience"),
            education=request.form.get("education"),
            projects=request.form.get("projects"),
            certifications=request.form.get("certifications"),
            languages=request.form.get("languages"),
            awards=request.form.get("awards"),
        )
        db.session.add(resume)
        db.session.commit()
        return redirect(url_for("view_resume", resume_id=resume.id))

    return render_template("edit_resume.html", template_name=template_name)


@app.route("/resume/edit/<int:resume_id>", methods=["GET", "POST"])
@login_required
def edit_resume(resume_id):
    resume = Resume.query.filter_by(
        id=resume_id, user_id=current_user.id
    ).first_or_404()

    if request.method == "POST":
        for field in [
            "title","full_name","email","phone","location",
            "summary","skills","experience","education",
            "projects","certifications","languages","awards"
        ]:
            setattr(resume, field, request.form.get(field))

        if request.files.get("profile_pic"):
            resume.profile_pic = save_image(request.files["profile_pic"])

        resume.updated_at = datetime.utcnow()
        db.session.commit()

        flash("Resume updated successfully!", "success")
        return redirect(url_for("view_resume", resume_id=resume.id))

    return render_template("edit_resume.html", resume=resume)


@app.route("/resume/<int:resume_id>", methods=["GET", "POST"])
@login_required
def view_resume(resume_id):
    resume = Resume.query.filter_by(
        id=resume_id, user_id=current_user.id
    ).first_or_404()

    if request.method == "POST":
        new_template = request.form.get("templatename")
        if new_template in TEMPLATE_META:
            resume.template_name = new_template
            db.session.commit()

    return render_template(
        "view_resume.html",
        resume=resume,
        templates=TEMPLATE_META
    )


@app.route("/resume/delete/<int:resume_id>")
@login_required
def delete_resume(resume_id):
    resume = Resume.query.filter_by(
        id=resume_id, user_id=current_user.id
    ).first_or_404()
    db.session.delete(resume)
    db.session.commit()
    return redirect(url_for("dashboard"))


@app.route("/resume/download/<int:resume_id>")
@login_required
def download_pdf(resume_id):
    resume = Resume.query.filter_by(
        id=resume_id, user_id=current_user.id
    ).first_or_404()

    html = render_template(
        f"pdf/{resume.template_name}.html",
        resume=resume
    )

    pdf = pdfkit.from_string(
        html,
        False,
        configuration=pdf_config,
        options=PDF_OPTIONS
    )

    filename = f"{resume.full_name.replace(' ', '_')}_Resume.pdf"

    return send_file(
        io.BytesIO(pdf),
        as_attachment=True,
        download_name=filename,
        mimetype="application/pdf"
    )


# ======================= UPLOAD EXISTING RESUME =======================
@app.route("/resume/upload", methods=["GET", "POST"])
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

        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        # ✅ CORRECT FUNCTION
        extracted_text = extract_text_from_file(filepath)

        # auto parsing
        parsed = auto_fill_resume_fields(extracted_text)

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
            certifications=parsed.get("certifications")
        )

        db.session.add(resume)
        db.session.commit()

        flash("Resume imported successfully. You can edit it now.", "success")
        return redirect(url_for("edit_resume", resume_id=resume.id))

    return render_template("upload_resume.html")



@app.route("/preview/<template_name>")
@login_required
def preview_template(template_name):
    if template_name not in TEMPLATE_META:
        return "Template not found", 404

    class DummyResume:
        full_name = "Alex Johnson"
        title = "Data Scientist"
        email = "alex@gmail.com"
        phone = "9876543210"
        location = "India"
        summary = "Motivated professional with strong analytical skills."
        skills = "Python, SQL, Power BI"
        experience = "Fresher"
        education = "Bachelor of Data Analytics"
        projects = "Smart Resume Builder"
        certifications = "Python for Data Science"
        profile_pic = None

    return render_template(
        f"pdf/{template_name}.html",
        resume=DummyResume()
    )

# ======================================================
# RUN
# ======================================================
if __name__ == "__main__":
    app.run(debug=True)

