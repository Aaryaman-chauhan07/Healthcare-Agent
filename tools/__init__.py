# tools/__init__.py
from .tool_disease     import get_disease_info,         DISEASE_TOOL_SCHEMA
from .tool_drug        import get_drug_info,             DRUG_TOOL_SCHEMA
from .tool_research    import search_medical_research,   RESEARCH_TOOL_SCHEMA
from .tool_lab         import analyze_lab_report,        LAB_TOOL_SCHEMA
from .tool_appointment import find_appointment,          APPOINTMENT_TOOL_SCHEMA
from .tool_treatment import get_common_medicines
from .tool_common_medicines import get_common_medicines
ALL_TOOL_SCHEMAS = [
    DISEASE_TOOL_SCHEMA,
    DRUG_TOOL_SCHEMA,
    RESEARCH_TOOL_SCHEMA,
    LAB_TOOL_SCHEMA,
    APPOINTMENT_TOOL_SCHEMA,
]

TOOL_DISPATCHER = {
    "get_disease_info":        get_disease_info,
    "get_drug_info":           get_drug_info,
    "search_medical_research": search_medical_research,
    "analyze_lab_report":      analyze_lab_report,
    "find_appointment":        find_appointment,
    "get_common_medicines": get_common_medicines,
    "get_common_medicines": get_common_medicines,
}