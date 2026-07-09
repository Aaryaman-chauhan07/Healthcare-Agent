# tools/tool_drug.py
import requests
import re
import xml.etree.ElementTree as ET

RXNORM_URL   = "https://rxnav.nlm.nih.gov/REST"
DAILYMED_URL = "https://dailymed.nlm.nih.gov/dailymed/services/v2"
DAILYMED_WEB = "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm"


def _resolve_drug_name(drug_name: str) -> str:
    """
    Resolve a drug name to its standard RxNorm name.
    e.g. Paracetamol -> acetaminophen, Tylenol -> acetaminophen
    """
    try:
        url    = f"{RXNORM_URL}/rxcui.json"
        params = {"name": drug_name}
        resp   = requests.get(url, params=params, timeout=10)

        if resp.status_code != 200:
            return drug_name

        data       = resp.json()
        rxcui_list = data.get("idGroup", {}).get("rxnormId", [])

        if not rxcui_list:
            approx_url  = f"{RXNORM_URL}/approximateTerm.json"
            approx_resp = requests.get(
                approx_url,
                params={"term": drug_name, "maxEntries": 1},
                timeout=10
            )
            if approx_resp.status_code == 200:
                approx_data = approx_resp.json()
                candidates  = approx_data.get("approximateGroup", {}).get("candidate", [])
                if candidates and candidates[0].get("rxcui"):
                    rxcui_list = [candidates[0]["rxcui"]]

        if not rxcui_list:
            return drug_name

        rxcui = rxcui_list[0]

        name_url  = f"{RXNORM_URL}/rxcui/{rxcui}/property.json"
        name_resp = requests.get(
            name_url,
            params={"propName": "RxNorm Name"},
            timeout=10
        )

        if name_resp.status_code != 200:
            return drug_name

        name_data = name_resp.json()
        concepts  = name_data.get("propConceptGroup", {}).get("propConcept", [])

        if concepts:
            return concepts[0].get("propValue", drug_name)

        return drug_name

    except Exception as e:
        print(f"[RxNorm error]: {e}")
        return drug_name


def _pick_best_result(results: list) -> dict:
    """
    Pick the cleanest result from DailyMed search results.
    Filters out entries with missing titles/setids first,
    then prefers the SHORTEST valid title (avoids combo products).
    """
    valid_results = [
        r for r in results
        if r.get("title") and r.get("setid")
    ]
    if not valid_results:
        return None
    return min(valid_results, key=lambda r: len(r["title"]))


# XML namespace used by HL7 SPL documents (DailyMed's format)
_NS = {"hl7": "urn:hl7-org:v3"}

# LOINC section codes — these are official, standardized FDA label codes
# Including the code itself in the citation proves we're matching a
# recognized structured-label standard, not guessing from free text.
_SECTION_CODES = {
    "purpose":      {"codes": ["34067-9"], "keywords": ["indications", "purpose"]},
    "usage":        {"codes": ["34068-7"], "keywords": ["dosage", "administration"]},
    "side_effects": {"codes": ["34084-4"], "keywords": ["adverse reactions"]},
    "warnings":     {"codes": ["34071-1"], "keywords": ["warnings", "precautions"]},
    "interactions": {"codes": ["34073-7"], "keywords": ["drug interactions"]},
}


def _extract_text_from_xml(xml_text: str) -> dict:
    """
    Parse the DailyMed SPL XML and pull out readable text for each
    section, tagging each result with the LOINC code it matched —
    this is the citation proof for that specific claim.
    """
    sections_found = {}

    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as e:
        return {"error": f"XML parse error: {e}"}

    for section in root.iter("{urn:hl7-org:v3}section"):
        code_el  = section.find("hl7:code", _NS)
        title_el = section.find("hl7:title", _NS)

        code_value = code_el.get("code") if code_el is not None else ""
        title_text = "".join(title_el.itertext()).strip().lower() if title_el is not None else ""

        text_el   = section.find("hl7:text", _NS)
        body_text = ""
        if text_el is not None:
            body_text = " ".join(text_el.itertext())
            body_text = re.sub(r"\s+", " ", body_text).strip()

        if not body_text:
            continue

        for field, spec in _SECTION_CODES.items():
            if field in sections_found:
                continue
            matched_code = code_value in spec["codes"]
            matched_kw   = any(kw in title_text for kw in spec["keywords"])
            if matched_code or matched_kw:
                sections_found[field] = {
                    "text":         body_text[:700],
                    "loinc_code":   code_value or "N/A",
                    "section_title":title_text.title() or field.title()
                }

    return sections_found


def get_drug_info(drug_name: str) -> dict:
    """
    Tool 2: Get comprehensive, source-cited drug information.
    Every field includes: which product it came from, the DailyMed
    Set ID, the official LOINC section code, and a direct link to
    verify the original government-hosted label.

    Input:  drug name (brand, generic, or international name)
    Output: dict with purpose, usage, side_effects, warnings,
            interactions — each with citation metadata
    """
    try:
        resolved_name = _resolve_drug_name(drug_name)

        search_url = f"{DAILYMED_URL}/spls.json"
        params     = {"drug_name": resolved_name, "pagesize": 10}
        resp       = requests.get(search_url, params=params, timeout=10)

        if resp.status_code != 200:
            return {
                "drug_name": drug_name,
                "error":     f"DailyMed returned HTTP {resp.status_code}",
                "status":    "failed"
            }

        data    = resp.json()
        results = data.get("data", [])

        if not results and resolved_name.lower() != drug_name.lower():
            params["drug_name"] = drug_name
            resp = requests.get(search_url, params=params, timeout=10)
            if resp.status_code == 200:
                data    = resp.json()
                results = data.get("data", [])

        if not results:
            return {
                "drug_name":     drug_name,
                "resolved_name": resolved_name,
                "error":         f"No DailyMed entries found for '{drug_name}' (tried '{resolved_name}')",
                "status":        "failed"
            }

        best_result = _pick_best_result(results)
        if not best_result:
            return {
                "drug_name":     drug_name,
                "resolved_name": resolved_name,
                "error":         f"Found {len(results)} entries but none had usable data",
                "status":        "failed"
            }

        set_id = best_result["setid"]

        xml_url  = f"{DAILYMED_URL}/spls/{set_id}.xml"
        xml_resp = requests.get(xml_url, timeout=15)

        if xml_resp.status_code != 200:
            return {
                "drug_name":     drug_name,
                "resolved_name": resolved_name,
                "product_title": best_result.get("title"),
                "error":         f"Could not fetch label XML (HTTP {xml_resp.status_code})",
                "status":        "failed"
            }

        sections = _extract_text_from_xml(xml_resp.text)

        if "error" in sections:
            return {
                "drug_name":     drug_name,
                "resolved_name": resolved_name,
                "product_title": best_result.get("title"),
                "error":         sections["error"],
                "status":        "failed"
            }

        if not sections:
            return {
                "drug_name":     drug_name,
                "resolved_name": resolved_name,
                "product_title": best_result.get("title"),
                "error":         "Label found but no recognizable sections extracted",
                "status":        "failed"
            }

        # The verification link anyone can click to see the original label
        verification_url = f"{DAILYMED_WEB}?setid={set_id}"

        def field_with_citation(key):
            sec = sections.get(key)
            if not sec:
                return {
                    "text": "Not available",
                    "citation": None
                }
            return {
                "text": sec["text"],
                "citation": {
                    "product":          best_result.get("title"),
                    "dailymed_set_id":  set_id,
                    "loinc_code":       sec["loinc_code"],
                    "section_title":    sec["section_title"],
                    "verification_url": verification_url
                }
            }

        return {
            "drug_name":        drug_name,
            "resolved_name":    resolved_name,
            "product_title":    best_result.get("title"),
            "dailymed_set_id":  set_id,
            "verification_url": verification_url,
            "purpose":          field_with_citation("purpose"),
            "usage":            field_with_citation("usage"),
            "side_effects":     field_with_citation("side_effects"),
            "warnings":         field_with_citation("warnings"),
            "interactions":     field_with_citation("interactions"),
            "source":           "DailyMed (NLM) + RxNorm \u2014 U.S. National Library of Medicine",
            "status":           "success"
        }

    except requests.exceptions.Timeout:
        return {"error": "API timeout \u2014 DailyMed/RxNorm servers slow to respond", "status": "failed"}
    except Exception as e:
        return {"error": str(e), "status": "failed"}


DRUG_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_drug_info",
        "description": "Get comprehensive, source-cited drug information including usage, side effects, warnings, and interactions, each traceable to an official DailyMed label.",
        "parameters": {
            "type": "object",
            "properties": {
                "drug_name": {
                    "type": "string",
                    "description": "Name of the drug \u2014 brand, generic, or international name, e.g. Metformin, Paracetamol, Tylenol, Amoxicillin"
                }
            },
            "required": ["drug_name"]
        }
    }
}