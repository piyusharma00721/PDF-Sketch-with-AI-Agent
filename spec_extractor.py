# --- spec_extractor.py ---
import re
import json
import logging

def extract_specs_from_text(text):
    def extract(pattern, fallback=None, cast=str):
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                return cast(match.group(1))
            except Exception as e:
                logging.warning(f"Casting error for pattern '{pattern}': {e}")
        logging.warning(f"Pattern not found: {pattern}")
        return fallback

    spec = {
        "rated_capacity_kVA": extract(r"Rated Capacity\s+kVA\s+(\\d+)", 630, int),
        "hv_voltage": extract(r"HV\s+kV\s+(\\d+)", "33", str) + "kV",
        "lv_voltage": extract(r"LV\s+kV\s+(\\d+\.\\d+|\\d+)", "0.433", str) + "kV",
        "cooling": extract(r"Type of Cooling\s+(ONAN|OFAF|ONAF)", "ONAN", str),
        "vector_group": extract(r"Vector Group\s+(Dyn1|Yyn0|[A-Za-z0-9]+)", "Dyn1", str),
        "components": [
            "conservator tank",
            "radiators",
            "air breather",
            "bushings",
            "CT",
            "temperature gauge"
        ]
    }
    return spec
