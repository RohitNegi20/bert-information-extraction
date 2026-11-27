import re
import dateparser

PATTERNS = {
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",

    "PHONE": r"(?<!\w)(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\w)",

    "DATE": (
        r"\b(?:"
        r"\d{4}-\d{2}-\d{2}|"
        r"\d{1,2}[-/]\d{1,2}[-/]\d{4}|"
        r"\d{1,2}\s+(?:January|February|March|April|May|June|"
        r"July|August|September|October|November|December)\s+\d{4}"
        r")\b"
    ),

    "URL": r"https?://[^\s<>\"']+",

    "PERCENTAGE": r"\b\d+(?:\.\d+)?\s*%",

    "MONEY": r"(?:₹|\$|€|£|INR\s*|USD\s*)\d[\d,]*(?:\.\d{1,2})?"
}




def extract_regex_information(text):

    entities = []

    for entity_type, pattern in PATTERNS.items():

        matches = re.finditer(
            pattern,
            text,
            flags=re.IGNORECASE
        )

        for match in matches:
            value = match.group()

            if entity_type =="URL":
                value = value.rstrip(".,;!?)]")

            entity = {
                "Entity": value,
                "Type":entity_type,
                "Confidence":None,
                "Start": match.start(),
                "End": match.start() + len(value),
                "Source": "REGEX"
            }


            if entity_type == "DATE":

                parsed_date = dateparser.parse(
                    value,
                    settings={
                        "DATE_ORDER":"DMY",
                        "PREFER_LOCALE_DATE_ORDER": False
                    }
                )

                if parsed_date is None:
                    continue

                entity["Normalized"] = (
                    parsed_date.strftime("%Y-%m-%d")
                )

            entities.append(entity)

    return entities

if __name__=="__main__":
    text ="""
    Contact: student@example.com
    Phone: +91 9876543210
    Date: 25/11/2026
    Website: https://example.com
    Percentage: 92.5%
    Salary: ₹50,000
    """

    results = extract_regex_information(text)

    for entity in results:
        print(entity)


        

            