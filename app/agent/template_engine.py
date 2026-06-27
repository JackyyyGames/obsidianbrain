import json
import re
from pathlib import Path
from datetime import date

BASE = Path("TemplatesFinal")
TODAY = date.today().isoformat()


def clean(value):
    if value is None:
        return ""
    value = str(value).strip()
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def safe_filename(value):
    value = clean(value)
    value = re.sub(r'[\\:*?"<>|]', "-", value)
    return value[:120]


def wikilink(value):
    value = clean(value)
    return f"[[{value}]]" if value else ""


def load_template(note_type):
    folder = BASE / note_type
    template = (folder / "template.md").read_text(encoding="utf-8")
    schema = json.loads((folder / "schema.json").read_text(encoding="utf-8"))
    return template, schema


def render_string(template, data):
    def repl(match):
        key = match.group(1).strip()
        return clean(data.get(key, ""))
    return re.sub(r"{{\s*(.*?)\s*}}", repl, template)


def extract_section(content: str, section: str) -> str:
    marker = f"## {section}"
    if marker not in content:
        return ""
    part = content.split(marker, 1)[1]
    if "\n## " in part:
        part = part.split("\n## ", 1)[0]
    return part.strip()


def parse_person(fm: dict, content: str) -> dict:
    company_section = extract_section(content, "Company")
    position_section = extract_section(content, "Position")
    contact_section = extract_section(content, "Contact")
    notes_section = extract_section(content, "Notes")

    company = fm.get("company", "") or ""
    m = re.search(r"\[\[([^\]]+)\]\]", company_section)
    if m:
        company = m.group(1)

    phone = ""
    email = ""

    for line in contact_section.splitlines():
        line = line.strip()
        if line.lower().startswith("- phone:"):
            phone = line.split(":", 1)[1].strip()
        if line.lower().startswith("- email:"):
            email = line.split(":", 1)[1].strip()

    position = position_section.replace("-", "").strip()
    notes = notes_section.replace("-", "").strip()

    return {
        "name": fm.get("name", ""),
        "company": company,
        "position": position,
        "phone": phone,
        "email": email,
        "notes": notes,
    }


def merge_person(existing_fm: dict, existing_content: str, new_fields: dict) -> dict:
    old = parse_person(existing_fm, existing_content)
    merged = dict(old)

    for key, value in (new_fields or {}).items():
        if clean(value):
            merged[key] = clean(value)

    return merged


def normalize_data(note_type, data):
    data = dict(data or {})
    data.setdefault("date", TODAY)

    if note_type == "Person":
        company = clean(data.get("company"))
        data["company_link"] = f"- {wikilink(company)}" if company else "-"
        data["position"] = clean(data.get("position")) or "-"
        data["phone"] = clean(data.get("phone"))
        data["email"] = clean(data.get("email"))
        data["notes"] = clean(data.get("notes")) or "-"

    if note_type == "Company":
        data.setdefault("overview", "")
        data.setdefault("contacts", "-")
        data.setdefault("projects", "-")
        data.setdefault("notes", "-")

    if note_type == "Meeting":
        data.setdefault("summary", "")
        data.setdefault("participants", "-")
        data.setdefault("decisions", "-")
        data.setdefault("action_items", "-")
        data.setdefault("open_points", "-")
        refs = []
        if data.get("company"):
            refs.append(f"- {wikilink(data.get('company'))}")
        if data.get("topic"):
            refs.append(f"- {wikilink(data.get('topic'))}")
        data.setdefault("references", "\n".join(refs) if refs else "-")

    return data


def render_note(note_type, fields):
    template, schema = load_template(note_type)
    data = normalize_data(note_type, fields)

    missing = [field for field in schema.get("required", []) if not clean(data.get(field))]
    if missing:
        raise ValueError(f"Missing required fields for {note_type}: {missing}")

    content = render_string(template, data)
    filename = render_string(schema["filename"], data)
    path = f'{schema["folder"]}/{safe_filename(filename)}'

    return path, content

def parse_company(fm: dict, content: str) -> dict:
    def clean_section(value):
        value = value.strip()
        if value == "-":
            return ""
        return value

    return {
        "name": fm.get("name", ""),
        "overview": clean_section(extract_section(content, "Overview")),
        "contacts": clean_section(extract_section(content, "Contacts")),
        "projects": clean_section(extract_section(content, "Projects")),
        "notes": clean_section(extract_section(content, "Notes")),
    }


def merge_company(existing_fm: dict, existing_content: str, new_fields: dict) -> dict:
    old = parse_company(existing_fm, existing_content)
    merged = dict(old)

    for key, value in (new_fields or {}).items():
        if clean(value):
            merged[key] = clean(value)

    return merged


def parse_meeting(fm: dict, content: str) -> dict:
    return {
        "date": fm.get("date", ""),
        "company": fm.get("company", ""),
        "topic": fm.get("topic", ""),
        "summary": extract_section(content, "Summary"),
        "participants": extract_section(content, "Participants"),
        "decisions": extract_section(content, "Decisions"),
        "action_items": extract_section(content, "Action Items"),
        "open_points": extract_section(content, "Open Points"),
        "references": extract_section(content, "References"),
    }


def merge_meeting(existing_fm: dict, existing_content: str, new_fields: dict) -> dict:
    old = parse_meeting(existing_fm, existing_content)
    merged = dict(old)

    for key, value in (new_fields or {}).items():
        if clean(value):
            merged[key] = clean(value)

    return merged
