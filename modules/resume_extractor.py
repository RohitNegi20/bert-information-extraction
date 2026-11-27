import re

from urllib.parse import urlparse


SKILLS = [
    "Python",
    "Java",
    "C",
    "C++",
    "C#",
    "JavaScript",
    "TypeScript",
    "HTML",
    "CSS",
    "SQL",
    "MySQL",
    "PostgreSQL",
    "MongoDB",
    "Firebase",
    "React",
    "React Native",
    "Node.js",
    "Express.js",
    "Flask",
    "Django",
    "FastAPI",
    "Machine Learning",
    "Deep Learning",
    "Natural Language Processing",
    "NLP",
    "Computer Vision",
    "PyTorch",
    "TensorFlow",
    "Scikit-learn",
    "Pandas",
    "NumPy",
    "BERT",
    "Transformers",
    "Hugging Face",
    "LangChain",
    "Docker",
    "Kubernetes",
    "Git",
    "GitHub",
    "AWS",
    "Azure",
    "Linux",
    "Power BI",
    "Excel",
    "Tableau",
    "REST API"
]


DEGREE_PATTERN = (
    r"(?<!\w)(?:"
    r"B\.?\s?Tech|M\.?\s?Tech|"
    r"BCA|MCA|BBA|MBA|"
    r"B\.?\s?Sc|M\.?\s?Sc|"
    r"B\.?\s?E\.?|M\.?\s?E\.?|"
    r"Ph\.?D\.?|"
    r"Bachelor(?:'s)?(?:\s+of\s+[\w ]+)?|"
    r"Master(?:'s)?(?:\s+of\s+[\w ]+)?"
    r")(?!\w)"
)


def extract_skills(text):

    detected_skills = []

    for skill in sorted(
        SKILLS,
        key=len,
        reverse=True
    ):

        pattern = (
            r"(?<![\w+#])"
            + re.escape(skill)
            + r"(?![\w+#])"
        )

        if re.search(
            pattern,
            text,
            flags=re.IGNORECASE
        ):

            detected_skills.append(skill)

    return sorted(set(detected_skills))


def extract_education(text):

    education = re.findall(
        DEGREE_PATTERN,
        text,
        flags=re.IGNORECASE
    )

    return list(dict.fromkeys(
        degree.strip() for degree in education
    ))


def extract_experience(text):

    pattern = (
        r"\b\d+(?:\.\d+)?\+?\s*"
        r"(?:years?|yrs?|months?)\b"
    )

    experience = re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    return list(dict.fromkeys(experience))


def belongs_to_domain(url, domain):

    hostname = urlparse(url).hostname or ""

    return (
        hostname == domain
        or hostname.endswith("." + domain)
    )


def extract_resume_information(
    text,
    structured_data,
    entities
):

    person_entities = [
        entity
        for entity in entities
        if entity["Type"] == "PERSON"
    ]

    # Candidate names generally appear near
    # the beginning of a resume.
    candidate_name = next(
        (
            entity["Entity"]
            for entity in person_entities
            if entity["Start"] < 200
        ),
        None
    )

    urls = structured_data.get("URL", [])

    resume_data = {

        "Candidate_Name": candidate_name,

        "Email": structured_data.get("EMAIL", []),

        "Phone": structured_data.get("PHONE", []),

        "Locations": structured_data.get(
            "LOCATION", []
        ),

        "Organizations": structured_data.get(
            "ORGANIZATION", []
        ),

        "Skills": extract_skills(text),

        "Education": extract_education(text),

        "Experience_Mentions": extract_experience(
            text
        ),

        "LinkedIn": [
            url for url in urls
            if belongs_to_domain(url, "linkedin.com")
        ],

        "GitHub": [
            url for url in urls
            if belongs_to_domain(url, "github.com")
        ]
    }

    return resume_data