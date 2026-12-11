from pathlib import Path

ROOT = Path(__file__).parent
LOCATIONS = {
    "MY": "Malaysia",
    "SG": "Singapore",
}

def split_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]

def location_matches(location: str, code: str, country: str) -> bool:
    values = [part.strip().casefold() for part in location.split("+")]
    return any(
        value == code.casefold()
        or value.endswith(country.casefold())
        for value in values
    )

def main() -> None:
    generated_files = {
        f"{code}_{kind}.md".casefold()
        for code in LOCATIONS
        for kind in ("JOBS", "INTERNSHIPS")
    }
    sources = [
        path for path in ROOT.glob("*.md")
        if path.name.casefold() not in generated_files
        and ("intl" in path.stem.casefold() or "intern" in path.stem.casefold())
    ]
    if not sources:
        raise FileNotFoundError("No INTL or internship Markdown source files found.")

    results = {
        (code, kind): []
        for code in LOCATIONS
        for kind in ("JOBS", "INTERNSHIPS")
    }

    for source in sources:
        lines = source.read_text(encoding="utf-8").splitlines()
        title = next(
            (line for line in lines if line.startswith("# ")),
            "# International Positions",
        )
        source_is_internship = "intern" in source.stem.casefold()

        sections = []
        section = None

        for line in lines:
            if line.startswith("### "):
                section = {
                    "heading": line,
                    "header": None,
                    "separator": None,
                    "rows": [],
                }
                sections.append(section)
            elif line.startswith("|") and section is not None:
                cells = split_cells(line)
                if cells and all(not cell.strip("-: ") for cell in cells):
                    section["separator"] = line
                elif cells and cells[0].casefold() in ("company", "employer"):
                    section["header"] = line
                    headers = [cell.casefold() for cell in cells]
                    section["location_index"] = next(
                        (i for i, cell in enumerate(headers) if "location" in cell),
                        2,
                    )
                    section["role_index"] = next(
                        (
                            i for i, cell in enumerate(headers)
                            if any(word in cell for word in ("role", "position", "title"))
                        ),
                        1,
                    )
                elif len(cells) >= 3:
                    location_index = section.get("location_index", 2)
                    role_index = section.get("role_index", 1)
                    if max(location_index, role_index) < len(cells):
                        role = cells[role_index]
                        is_internship = source_is_internship or "intern" in role.casefold()
                        section["rows"].append(
                            (cells[location_index], "INTERNSHIPS" if is_internship else "JOBS", line)
                        )

        for section in sections:
            for location, kind, row in section["rows"]:
                for code, country in LOCATIONS.items():
                    if location_matches(location, code, country):
                        results[(code, kind)].append(
                            (title, section, row, source.name)
                        )

    for code, country in LOCATIONS.items():
        for kind in ("JOBS", "INTERNSHIPS"):
            entries = results[(code, kind)]
            output_path = ROOT / f"{code}_{kind}.md"

            if not entries:
                output_path.unlink(missing_ok=True)
                print(f"No {kind.lower()} found for {code}")
                continue

            output = [entries[0][0], f"\n## {kind.title()} in {country} ({code})\n"]
            seen_sections = set()

            for title, section, row, source_name in entries:
                key = (source_name, section["heading"])
                if key not in seen_sections:
                    output.extend([
                        "",
                        section["heading"],
                        section["header"] or "| Company | Position | Location | Posting | Age |",
                        section["separator"] or "|---|---|---|---|---|",
                    ])
                    seen_sections.add(key)
                output.append(row)

            output_path.write_text("\n".join(output) + "\n", encoding="utf-8")
            print(f"Wrote {output_path.name}: {len(entries)} entries")

if __name__ == "__main__":
    main()