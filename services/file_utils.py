import os
from werkzeug.utils import secure_filename


# -------------------------------
# Check allowed resume file type
# -------------------------------
def allowed_resume_file(filename, allowed_extensions):
    """
    Validate resume file extension
    """
    if "." not in filename:
        return False

    ext = filename.rsplit(".", 1)[1].lower()
    return ext in allowed_extensions


# -------------------------------
# Save uploaded resume file
# -------------------------------
def save_resume_file(file, upload_folder, allowed_extensions):
    """
    Save resume file securely and return file path
    """

    if not file or file.filename == "":
        raise ValueError("No file selected")

    if not allowed_resume_file(file.filename, allowed_extensions):
        raise ValueError("Unsupported file format")

    # Secure filename
    filename = secure_filename(file.filename)

    # Ensure upload directory exists
    os.makedirs(upload_folder, exist_ok=True)

    file_path = os.path.join(upload_folder, filename)

    # Save file
    file.save(file_path)

    return file_path
