import json
from pathlib import Path

INPUT_FILE = "json/greece-on-display.json"
OUTPUT_FILE = "greece-on-display-chunked.json"

CORE_FACT_FIELDS = [
    "Object type",
    "Museum number",
    "Title",
    "Culture",
    "Production date",
    "Production place",
    "Find spot",
    "Materials",
    "Ware",
    "Technique",
    "Dimensions",
    "Location",
    "Dept",
]

DESCRIPTION_FIELDS = [
    "Description",
    "Subjects",
    "Assoc name",
    "Inscription",
    "Condition",
]

CONTEXT_FIELDS = [
    "Curators Comments",
    "Producer name",
    "Authority",
    "Acq name (acq)",
    "Acq name (finding)",
    "Acq name (excavator)",
    "Acq name (previous)",
    "Acq date",
    "Acq notes (acq)",
    "Acq notes (exc)",
    "Exhibition history",
    "Bib references",
]


def clean_value(value):
    """Remove empty/null values and tidy spacing."""
    if value is None:
        return ""

    value = str(value)
    value = value.replace("\r", " ").replace("\n", " ")
    value = " ".join(value.split())
    value = value.strip(" ;")

    return value


def build_text_chunk(record, fields):
    """Turn selected fields into readable text for embedding."""
    parts = []

    for field in fields:
        value = clean_value(record.get(field))

        if value:
            parts.append(f"{field}: {value}")

    return "\n".join(parts)


def get_object_display_name(record, object_group):
    title = clean_value(record.get("Title"))
    object_type = clean_value(record.get("Object type"))

    if title:
        return title

    if object_type:
        return object_type.replace("(object name)", "").strip()

    return object_group


def create_chunk(record, object_group, chunk_type, fields):
    museum_number = clean_value(record.get("Museum number"))
    object_name = get_object_display_name(record, object_group)
    text = build_text_chunk(record, fields)

    if not museum_number or len(text) < 30:
        return None

    return {
        "chunk_id": f"{museum_number}_{chunk_type}",
        "museum_number": museum_number,
        "object_name": object_name,
        "object_group": object_group,
        "chunk_type": chunk_type,
        "text": text,
        "metadata": {
            "museum_number": museum_number,
            "object_name": object_name,
            "object_group": object_group,
            "chunk_type": chunk_type,
            "object_type": clean_value(record.get("Object type")),
            "culture": clean_value(record.get("Culture")),
            "production_date": clean_value(record.get("Production date")),
            "materials": clean_value(record.get("Materials")),
            "location": clean_value(record.get("Location")),
        },
    }


def main():
    input_path = Path(INPUT_FILE)

    if not input_path.exists():
        raise FileNotFoundError(f"Could not find {INPUT_FILE}")

    with open(input_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    chunks = []

    for object_group, records in data.items():
        for record in records:
            chunk_specs = [
                ("core_facts", CORE_FACT_FIELDS),
                ("description", DESCRIPTION_FIELDS),
                ("context", CONTEXT_FIELDS),
            ]

            for chunk_type, fields in chunk_specs:
                chunk = create_chunk(record, object_group, chunk_type, fields)

                if chunk:
                    chunks.append(chunk)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(chunks, file, ensure_ascii=False, indent=2)

    print(f"Created {len(chunks)} chunks.")
    print(f"Saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()