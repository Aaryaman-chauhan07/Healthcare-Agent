# tools/tool_lab.py
import fitz   # PyMuPDF
import re
import os


def _is_real_word_match(test_name: str, line_lower: str) -> bool:
    """
    Check if test_name appears as a REAL standalone word in the line,
    not as a substring inside an unrelated word.
    e.g. "alt" must NOT match inside "at least" or "salt" or "alter".
    Uses word boundaries (\\b) to prevent these false positives.
    """
    pattern = r'\b' + re.escape(test_name) + r'\b'
    return bool(re.search(pattern, line_lower))

# Normal ranges WITH medical source citations (now with clickable URLs)
# AND plausibility bounds for the confidence scoring system.
NORMAL_RANGES = {
    "hemoglobin": {
        "min": 12.0, "max": 17.5, "unit": "g/dL",
        "source": "Mayo Clinic Laboratories Reference Ranges, 2024",
        "source_url": "https://www.mayocliniclabs.com/test-catalog/overview/CBC",
        "plausible_min": 3.0, "plausible_max": 25.0
    },
    "hematocrit": {
        "min": 36.0, "max": 50.0, "unit": "%",
        "source": "Mayo Clinic Laboratories Reference Ranges, 2024",
        "source_url": "https://www.mayocliniclabs.com/test-catalog/overview/CBC",
        "plausible_min": 10.0, "plausible_max": 70.0
    },
    "wbc": {
        "min": 4.5, "max": 11.0, "unit": "10\u00b3/\u00b5L",
        "source": "American Society for Clinical Pathology, 2023",
        "source_url": "https://www.ascp.org/content/get-involved/lab-week",
        "plausible_min": 0.5, "plausible_max": 50.0
    },
    "platelets": {
        "min": 150, "max": 400, "unit": "10\u00b3/\u00b5L",
        "source": "American Society for Clinical Pathology, 2023",
        "source_url": "https://www.ascp.org/content/get-involved/lab-week",
        "plausible_min": 5, "plausible_max": 1500
    },
    "glucose": {
        "min": 70, "max": 100, "unit": "mg/dL",
        "source": "American Diabetes Association Standards of Care, 2024",
        "source_url": "https://diabetesjournals.org/care/issue/47/Supplement_1",
        "plausible_min": 20, "plausible_max": 800
    },
    "creatinine": {
        "min": 0.6, "max": 1.2, "unit": "mg/dL",
        "source": "National Kidney Foundation, 2023",
        "source_url": "https://www.kidney.org/professionals/explore-your-knowledge/egfr-calculator",
        "plausible_min": 0.1, "plausible_max": 15.0
    },
    "sodium": {
        "min": 136, "max": 145, "unit": "mEq/L",
        "source": "Mayo Clinic Laboratories Reference Ranges, 2024",
        "source_url": "https://www.mayocliniclabs.com/test-catalog/overview/8166",
        "plausible_min": 100, "plausible_max": 180
    },
    "potassium": {
        "min": 3.5, "max": 5.0, "unit": "mEq/L",
        "source": "Mayo Clinic Laboratories Reference Ranges, 2024",
        "source_url": "https://www.mayocliniclabs.com/test-catalog/overview/8164",
        "plausible_min": 1.5, "plausible_max": 9.0
    },
    "cholesterol": {
        "min": 0, "max": 200, "unit": "mg/dL",
        "source": "American Heart Association, 2024",
        "source_url": "https://www.heart.org/en/health-topics/cholesterol/about-cholesterol",
        "plausible_min": 20, "plausible_max": 600
    },
    "triglycerides": {
        "min": 0, "max": 150, "unit": "mg/dL",
        "source": "American Heart Association, 2024",
        "source_url": "https://www.heart.org/en/health-topics/cholesterol/hdl-good-ldl-bad-cholesterol-and-triglycerides",
        "plausible_min": 5, "plausible_max": 2000
    },
    "alt": {
        "min": 7, "max": 56, "unit": "U/L",
        "source": "American College of Gastroenterology, 2023",
        "source_url": "https://gi.org/topics/liver-disease/",
        "plausible_min": 1, "plausible_max": 3000
    },
    "ast": {
        "min": 10, "max": 40, "unit": "U/L",
        "source": "American College of Gastroenterology, 2023",
        "source_url": "https://gi.org/topics/liver-disease/",
        "plausible_min": 1, "plausible_max": 3000
    },
}


def _extract_lines_with_location(pdf_path: str) -> list:
    """
    Extract text from PDF, tracking page number and line number
    for every line, so every value can be traced to its exact source.
    """
    doc = fitz.open(pdf_path)
    all_lines = []

    for page_num, page in enumerate(doc):
        page_text = page.get_text()
        for line_num, line in enumerate(page_text.split("\n")):
            cleaned = line.strip()
            if cleaned:
                all_lines.append({
                    "text": cleaned,
                    "page": page_num + 1,
                    "line": line_num + 1
                })

    doc.close()
    return all_lines


def _score_single_value(test_name: str, value: float, raw_text: str) -> dict:
    """
    Score ONE extracted value across 3 honest, checkable dimensions.
    This is a REAL calculation based on the actual extracted text and
    number \u2014 not a random or fixed value. Same input always produces
    the same score (deterministic).

    Returns per-check booleans plus a 0-100 score for this single value.
    Does NOT claim medical correctness \u2014 only extraction quality.
    """
    ref = NORMAL_RANGES[test_name]
    checks = {}

    # Check 1 \u2014 Match clarity: is the test name clearly adjacent to the
    # number in the actual text, or far away in an unrelated sentence?
    name_match = re.search(r'\b' + re.escape(test_name) + r'\b', raw_text.lower())
    name_pos = name_match.start() if name_match else -1
    distance_to_number = None
    numbers_with_pos = [(m.start(), m.group()) for m in re.finditer(r'\d+\.?\d*', raw_text)]
    if numbers_with_pos and name_pos != -1:
        distance_to_number = min(abs(pos - name_pos) for pos, _ in numbers_with_pos)
    checks["clear_match"] = (distance_to_number is not None and distance_to_number < 40)

    # Check 2 \u2014 Reference coverage: do we have a known normal range
    # to compare this specific value against?
    checks["has_reference_range"] = test_name in NORMAL_RANGES

    # Check 3 \u2014 Plausibility: is the actual extracted number within a
    # realistic human range? (catches OCR errors, e.g. "14.5" misread as "145")
    checks["plausible_value"] = ref["plausible_min"] <= value <= ref["plausible_max"]

    passed = sum(checks.values())
    total  = len(checks)
    score  = round((passed / total) * 100)

    return {
        "checks": checks,
        "score":  score
    }


def analyze_lab_report(pdf_path: str) -> dict:
    """
    Tool 4: Extract and analyze a lab report PDF.
    Every extracted value is tagged with its exact source location,
    a clickable medical reference link, AND an honest extraction-
    confidence score calculated from the real extracted data
    (not a medical-correctness claim, not random).

    Input:  path to the PDF file
    Output: extracted values with source citations + confidence scores,
            abnormal findings, overall confidence summary
    """
    if not os.path.exists(pdf_path):
        return {"error": f"File not found: {pdf_path}", "status": "failed"}

    try:
        all_lines = _extract_lines_with_location(pdf_path)
        print("=" * 50)
        print("PDF TEXT")
        for line in all_lines:
            print(line["text"])
        print("=" * 50)

        if not all_lines:
            return {"error": "Could not extract any text from PDF", "status": "failed"}

        # \u2500\u2500 Find test values, WHERE they came from, and score each \u2500\u2500
        extracted_values = {}

        for i, record in enumerate(all_lines):

            line_lower = record["text"].lower()

            for test_name in NORMAL_RANGES:

                if _is_real_word_match(test_name, line_lower) and test_name not in extracted_values:

                    search_text = record["text"]

            # Look ahead a few lines because many PDFs put
            # the value on the next line.
                    for j in range(i + 1, min(i + 5, len(all_lines))):
                        search_text += " " + all_lines[j]["text"]

                    numbers = re.findall(r"\d+\.?\d*", search_text)

                    if numbers:

                        value = float(numbers[0])

                        confidence = _score_single_value(
                            test_name,
                            value,
                            search_text
                        )

                        extracted_values[test_name] = {
                            "value": value,
                            "raw_text": search_text,
                            "page": record["page"],
                            "line": record["line"],
                            "confidence": confidence
                        }
                        if numbers:
                                value = float(numbers[0])
                                confidence = _score_single_value(test_name, value, record["text"])
                                extracted_values[test_name] = {
                            "value":      value,
                            "raw_text":   record["text"],
                            "page":       record["page"],
                            "line":       record["line"],
                            "confidence": confidence
                        }

        if not extracted_values:
            return {
                "error":  "No recognized lab values found in this document",
                "status": "failed",
                "raw_text_preview": " ".join(
                    l["text"] for l in all_lines[:10]
                )[:300]
            }

        # \u2500\u2500 Flag abnormal vs normal, WITH citation + confidence \u2500\u2500
        abnormal = []
        normal   = []
        flagged_low_confidence = []

        for test, data in extracted_values.items():
            ref   = NORMAL_RANGES[test]
            value = data["value"]
            conf  = data["confidence"]

            entry = {
                "test":             test,
                "value":            value,
                "unit":             ref["unit"],
                "normal_range":     f"{ref['min']}\u2013{ref['max']} {ref['unit']}",
                "range_source":     ref["source"],
                "range_source_url": ref["source_url"],
                "found_at":         f"Page {data['page']}, line {data['line']}",
                "exact_text":       data["raw_text"],
                "confidence_score": conf["score"],
                "confidence_checks": conf["checks"]
            }

            if value < ref["min"]:
                entry["flag"] = "LOW"
                abnormal.append(entry)
            elif value > ref["max"]:
                entry["flag"] = "HIGH"
                abnormal.append(entry)
            else:
                entry["flag"] = "NORMAL"
                normal.append(entry)

            if conf["score"] < 70:
                flagged_low_confidence.append(entry)

        # \u2500\u2500 Overall document-level confidence score \u2500\u2500
        # Calculated as the average of all individual real scores above.
        all_scores = [
            extracted_values[t]["confidence"]["score"]
            for t in extracted_values
        ]
        overall_confidence = round(sum(all_scores) / len(all_scores))

        # Component breakdown across all values \u2014 also real, counted directly
        total_checks = {"clear_match": 0, "has_reference_range": 0, "plausible_value": 0}
        for t in extracted_values:
            for check_name, passed in extracted_values[t]["confidence"]["checks"].items():
                if passed:
                    total_checks[check_name] += 1

        n = len(extracted_values)
        confidence_breakdown = {
            "clear_test_match_pct":         round((total_checks["clear_match"] / n) * 100),
            "reference_range_coverage_pct": round((total_checks["has_reference_range"] / n) * 100),
            "plausibility_pct":             round((total_checks["plausible_value"] / n) * 100),
        }

        summary = (
            f"Found {len(extracted_values)} test value(s). "
            f"{len(abnormal)} outside normal range, "
            f"{len(normal)} within normal range. "
            f"Overall extraction confidence: {overall_confidence}%."
        )

        return {
            "extracted_values":      extracted_values,
            "abnormal_findings":     abnormal,
            "normal_findings":       normal,
            "summary":               summary,
            "overall_confidence":    overall_confidence,
            "confidence_breakdown":  confidence_breakdown,
            "low_confidence_flags":  flagged_low_confidence,
            "verification_note": (
                "The confidence score reflects EXTRACTION quality only \u2014 "
                "how clearly each value was matched, whether a reference range "
                "exists, and whether the number is plausible. It is calculated "
                "from your actual document, not a fixed or random number. "
                "It does NOT claim medical correctness. Always verify against "
                "your original document and consult your doctor for "
                "interpretation."
            ),
            "status": "success"
        }

    except Exception as e:
        return {"error": str(e), "status": "failed"}


LAB_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "analyze_lab_report",
        "description": "Extract and analyze values from a blood test or lab report PDF, with clickable source citations and an honest, calculated extraction-confidence score for each value",
        "parameters": {
            "type": "object",
            "properties": {
                "pdf_path": {
                    "type": "string",
                    "description": "File path to the uploaded lab report PDF"
                }
            },
            "required": ["pdf_path"]
        }
    }
}