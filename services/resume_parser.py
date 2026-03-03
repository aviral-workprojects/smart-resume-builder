import re


def auto_fill_resume_fields(text: str) -> dict:
    """
    Parse extracted resume text and map it to resume fields
    """

    text = text.replace("\r", "")
    lines = [l.strip() for l in text.split("\n") if l.strip()]

    SECTION_HEADERS = {
        "summary": [
            r"professional summary", r"summary", r"profile"
        ],
        "skills": [
            r"skills", r"technical skills", r"core skills", r"competencies"
        ],
        "experience": [
            r"experience", r"work experience", r"employment", r"internship"
        ],
        "education": [
            r"education", r"academic", r"qualification"
        ],
        "projects": [
            r"projects", r"project experience"
        ],
        "certifications": [
            r"certifications", r"certification", r"licenses"
        ]
    }

    result = {k: "" for k in SECTION_HEADERS}
    result.update({
        "full_name": "",
        "email": "",
        "phone": ""
    })

    # ---------------- EMAIL ----------------
    email = re.search(
        r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}", text
    )
    if email:
        result["email"] = email.group()

    # ---------------- PHONE ----------------
    phone = re.search(r"\b(\+91[\s-]?)?\d{10}\b", text)
    if phone:
        result["phone"] = phone.group()

    # ---------------- NAME (TOP LINES) ----------------
    for l in lines[:3]:
        if 1 < len(l.split()) <= 4 and l.replace(" ", "").isalpha():
            result["full_name"] = l
            break

    # ---------------- SECTION PARSING ----------------
    current_section = None

    for line in lines:
        line_lower = line.lower()

        for section, patterns in SECTION_HEADERS.items():
            if any(re.fullmatch(p + r"[:\-]?", line_lower) for p in patterns):
                current_section = section
                break
        else:
            if current_section:
                result[current_section] += line + "\n"

    # ---------------- CLEANUP ----------------
    for k in result:
        result[k] = result[k].strip()

    # fallback summary
    if not result["summary"]:
        result["summary"] = "\n".join(lines[:4])

    return result
