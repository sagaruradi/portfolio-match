import re


def validate_inputs(name, posting):
    name = name.strip()
    posting = posting.strip()
    if len(name) > 70 or not re.fullmatch(r"[^\W\d_]+(?:[ .’'-]+[^\W\d_]+)*\.?", name):
        raise ValueError("Enter your name using letters, spaces, apostrophes, dots or hyphens.")
    if not 40 <= len(posting) <= 12000 or len(posting.split()) < 6 or not any(
        char.isalpha() for char in posting
    ):
        raise ValueError("Paste a job description of 40 to 12,000 characters with at least six words.")
    return name, posting


def compose_email(name, job, projects, draft):
    opening, closing = draft["opening"], draft["closing"]
    prose = opening + " " + closing
    if (not opening.startswith("I am interested in ") or not closing.startswith("Could we ")
            or not closing.endswith("?") or len(prose.split()) > 55
            or re.search(r"https?:|www\.|@|\w+\.\w+|[\r\n]|\b(my|mine|built|worked|experienced|"
                         r"years|certified|proficient|expert|degree|led|developed|created)\b",
                         prose, re.I)
            or re.search(r"\bI\b", prose[len("I am interested in "):])
            or (not projects and re.search(r"project|portfolio|github", prose, re.I))):
        raise ValueError("Draft failed the content checks. Please regenerate and review.")
    parts = [f"Subject: {job['role'] or 'Open position'} inquiry",
             "Dear Hiring Team,", opening]
    for project in projects:
        parts.append((project["contribution"] + "\n" + project["github"]).strip())
    parts.extend([closing, f"Best regards,\n{name}"])
    email = "\n\n".join(parts)
    if len(email.split()) >= 150:
        raise ValueError("Draft exceeds 149 words. Shorten portfolio sentences or regenerate.")
    return email
