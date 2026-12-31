"""Validate the public time capsule contract separately from collected GitHub data."""
import json

from jsonschema import Draft202012Validator, FormatChecker

from archive_time import ROOT


def validate_capsule(data):
    """Reject malformed entries, unapproved content and dates outside the archive year."""
    schema = json.loads((ROOT / "schemas/time_capsule.schema.json").read_text())
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = list(validator.iter_errors(data))
    if errors:
        path = ".".join(str(part) for part in errors[0].absolute_path)
        raise ValueError(f"time_capsule {path}: {errors[0].message}")
