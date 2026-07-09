COMMON_MEDICINES = {
    "dengue": [
        "Paracetamol",
        "Oral Rehydration Solution (ORS)"
    ],

    "diabetes": [
        "Metformin",
        "Glimepiride",
        "Insulin"
    ],

    "hypertension": [
        "Amlodipine",
        "Losartan",
        "Lisinopril"
    ],

    "fever": [
        "Paracetamol",
        "Ibuprofen"
    ],

    "malaria": [
        "Artemether-Lumefantrine",
        "Chloroquine"
    ],

    "cholesterol": [
        "Atorvastatin",
        "Rosuvastatin"
    ]
}


def get_common_medicines(query: str):

    q = query.lower()

    for disease, medicines in COMMON_MEDICINES.items():

        if disease in q:

            return {
                "status": "success",
                "disease": disease,
                "medicines": medicines
            }

    return {
        "status": "failed",
        "message": "Disease not found",
        "medicines": []
    }