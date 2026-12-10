from pathlib import Path

SOURCE = Path(__file__).with_name("NEW_GRAD_INTL.md")
LOCATIONS = {
    "MY": "Malaysia",
    "SG": "Singapore",
    # "IN": "India",
}

def location_matches(location: str, country: str) -> bool:
    # Handles entries such as "Remote - Malaysia" and "Malaysia +1".
    return any(
        part.strip().casefold().endswith(country.casefold())
        for part in location.split("+")
    )

def main() -> None:
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    title = next(
        (line for line in lines if line.startswith("# ")),
        "## International New Grad Positions",
    )

    sections = []
    current_section = None

    for line in lines:
        if line.startswith("### "):
            current_section = {"heading": line, "rows": []}
            sections.append(current_section)
        elif line.startswith("|") and current_section is not None:
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            # Skip table separators; keep the table header separately.
            if cells and all(not cell.strip("-: ") for cell in cells):
                current_section.setdefault("separator", line)
            elif len(cells) >= 3 and cells[0].casefold() != "company":
                current_section["rows"].append((cells[2], line))
            elif cells and cells[0].casefold() == "company":
                current_section["header"] = line

    for code, country in LOCATIONS.items():
        output = [title, f"\n## Jobs in {country} ({code})\n"]
        match_count = 0

        for section in sections:
            matching_rows = [
                row for location, row in section["rows"]
                if location_matches(location, country)
            ]
            if not matching_rows:
                continue

            match_count += len(matching_rows)
            output.extend([
                "",
                section["heading"],
                section.get("header", "| Company | Position | Location | Posting | Age |"),
                section.get("separator", "|---|---|---|---|---|"),
                *matching_rows,
                "",
            ])

        if match_count:
            destination = SOURCE.with_name(f"{code}.md")
            destination.write_text("\n".join(output), encoding="utf-8")
            print(f"Wrote {destination.name}: {match_count} jobs")
        else:
            print(f"No jobs found for {code} ({country})")

if __name__ == "__main__":
    main()