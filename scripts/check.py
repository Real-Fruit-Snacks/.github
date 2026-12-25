"""Validate the RFS community forms and compare the checked-in artwork."""

import argparse
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SHARED = ROOT / ".github"
ART = ROOT / "docs/assets"
POLICY = "https://github.com/Real-Fruit-Snacks/.github/blob/main/SECURITY.md"

# Field IDs identify the prompts. Keep optional context optional across projects.
FORMS = {
    "bug.yml": {
        "summary": ("textarea", True),
        "repro": ("textarea", True),
        "expected": ("textarea", True),
        "env": ("input", True),
        "context": ("textarea", False),
    },
    "feature.yml": {
        "problem": ("textarea", True),
        "proposal": ("textarea", True),
        "workaround": ("textarea", False),
    },
    "contact.yml": {
        "request": ("checkboxes", True),
    },
}
# GitHub refuses the whole form when a key is misspelled.
FORM_KEYS = {
    "name",
    "description",
    "title",
    "labels",
    "assignees",
    "projects",
    "type",
    "body",
}
FIELD_KEYS = {"type", "id", "attributes", "validations"}
ATTRIBUTES = {
    "markdown": {"value"},
    "checkboxes": {"label", "description", "options"},
    "input": {"label", "description", "placeholder", "value"},
    "textarea": {"label", "description", "placeholder", "value", "render"},
}


def check_keys(where, mapping, allowed):
    unknown = sorted(mapping.keys() - allowed)
    if unknown:
        raise ValueError(f"{where} has unknown keys: {', '.join(unknown)}")


def check_form(path):
    form = yaml.safe_load(path.read_text(encoding="utf-8"))
    check_keys(path.name, form, FORM_KEYS)
    for key in ("name", "description"):
        if not isinstance(form.get(key), str) or not form[key].strip():
            raise ValueError(f"{path.name} needs {key}")
    body = form.get("body")
    if not isinstance(body, list) or not body or body[0]["type"] != "markdown":
        raise ValueError(f"{path.name} needs a privacy notice before the first field")
    if not body[0]["attributes"]["value"].strip():
        raise ValueError(f"{path.name} has an empty privacy notice")

    for field in body:
        where = f"{path.name} {field.get('id', field['type'])}"
        check_keys(where, field, FIELD_KEYS)
        if field["type"] not in ATTRIBUTES:
            raise ValueError(f"{where} has an unknown type {field['type']}")
        check_keys(where, field["attributes"], ATTRIBUTES[field["type"]])
        check_keys(where, field.get("validations", {}), {"required"})

    expected = FORMS[path.name]
    ids, labels = set(), set()
    for field in body[1:]:
        ident = field["id"]
        label = field["attributes"]["label"].strip().casefold()
        if field["type"] == "checkboxes":
            # GitHub reads the flag from each option instead of the field.
            required = all(
                option.get("required", False)
                for option in field["attributes"]["options"]
            )
        else:
            required = field.get("validations", {}).get("required", False)
        if ident not in expected or ident in ids:
            raise ValueError(f"{path.name} has an unexpected or repeated ID {ident}")
        if not label or label in labels:
            raise ValueError(f"{path.name} needs a unique label for {ident}")
        kind, mandatory = expected[ident]
        if field["type"] != kind or required is not mandatory:
            raise ValueError(
                f"{path.name} expects {ident} to be {kind}, required={mandatory}"
            )
        ids.add(ident)
        labels.add(label)
    missing = sorted(expected.keys() - ids)
    if missing:
        raise ValueError(f"{path.name} needs {', '.join(missing)}")
    print(f"[ok] {path.name} · {len(ids)} fields")
    return form["name"].strip().casefold()


def check_chooser(path):
    chooser = yaml.safe_load(path.read_text(encoding="utf-8"))
    if chooser.get("blank_issues_enabled") is not False:
        raise ValueError(f"{path.name} needs blank_issues_enabled: false")
    links = chooser.get("contact_links") or []
    for link in links:
        if not all(
            str(link.get(key) or "").strip() for key in ("name", "url", "about")
        ):
            raise ValueError(f"{path.name} needs a name, url and about for each link")
    # Other repositories show this link, so a relative address would not resolve.
    if POLICY not in [link["url"] for link in links]:
        raise ValueError(f"{path.name} needs a link to {POLICY}")
    print(f"[ok] {path.name} · blank issues closed, security policy linked")


def check_templates():
    folder = SHARED / "ISSUE_TEMPLATE"
    names = [check_form(folder / name) for name in FORMS]
    if len(set(names)) != len(names):
        raise ValueError("Issue forms need different names")
    check_chooser(folder / "config.yml")
    funding = yaml.safe_load((SHARED / "FUNDING.yml").read_text(encoding="utf-8"))
    if not funding.get("github"):
        raise ValueError("Missing GitHub sponsor account")
    for path in (
        ROOT / "CONTRIBUTING.md",
        ROOT / "SECURITY.md",
        SHARED / "PULL_REQUEST_TEMPLATE.md",
    ):
        if not path.read_text(encoding="utf-8").strip():
            raise ValueError(f"{path.name} is empty")
    print("[ok] Funding, contribution, security and pull request files present")


def check_canvas(path):
    """Keep the space reserved for the banner identical in all four variants."""
    if path.suffix == ".svg":
        svg = ET.parse(path).getroot()
        if svg.get("viewBox") != "0 0 1200 560":
            raise ValueError(f"{path.name} needs a 1200 × 560 viewBox")
        size = (int(svg.get("width", "0")), int(svg.get("height", "0")))
    else:
        with path.open("rb") as image:
            header = image.read(24)
        if len(header) != 24 or header[12:16] != b"IHDR":
            raise ValueError(f"Invalid PNG header in {path.name}")
        size = struct.unpack(">II", header[16:24])
    if size != (1200, 560):
        raise ValueError(f"{path.name} needs a 1200 × 560 canvas")


def check_covers(brand):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as output:
        subprocess.run(
            [
                sys.executable,
                brand / "tools/make-cover.py",
                ART / "cover.toml",
                "--out",
                output,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        for theme in ("dark", "light"):
            for extension in ("svg", "png"):
                filename = f"cover-{theme}.{extension}"
                check_canvas(ART / filename)
                if (ART / filename).read_bytes() != (
                    Path(output) / filename
                ).read_bytes():
                    raise ValueError(f"Rebuild {filename} using docs/CHECKS.md")
                if f'"docs/assets/{filename}"' not in readme:
                    raise ValueError(f"Missing {filename} in README.md")
                print(f"[ok] {filename} matches")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--brand",
        type=Path,
        help="also rebuild covers with a trusted RFS brand checkout",
    )
    args = parser.parse_args()
    try:
        check_templates()
        if args.brand:
            check_covers(args.brand)
    except (
        OSError,
        KeyError,
        ValueError,
        TypeError,
        AttributeError,
        ET.ParseError,
        yaml.YAMLError,
        subprocess.CalledProcessError,
    ) as error:
        print(f"[x] {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
