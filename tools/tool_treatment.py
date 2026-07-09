COMMON_TREATMENTS = {

    "fever": {
        "keywords": [
            "fever",
            "high temperature",
            "pyrexia"
        ],
        "medicines": [
            "Paracetamol",
            "Ibuprofen",
            "Acetaminophen"
        ]
    },

    "common cold": {
        "keywords": [
            "cold",
            "common cold",
            "runny nose",
            "blocked nose",
            "stuffy nose",
            "nasal congestion"
        ],
        "medicines": [
            "Paracetamol",
            "Cetirizine",
            "Phenylephrine",
            "Pseudoephedrine"
        ]
    },

    "flu": {
        "keywords": [
            "flu",
            "influenza"
        ],
        "medicines": [
            "Oseltamivir",
            "Paracetamol",
            "Ibuprofen"
        ]
    },

    "allergy": {
        "keywords": [
            "allergy",
            "allergies",
            "seasonal allergy",
            "seasonal allergies",
            "allergic",
            "allergic rhinitis",
            "hay fever"
        ],
        "medicines": [
            "Cetirizine",
            "Loratadine",
            "Fexofenadine",
            "Levocetirizine"
        ]
    },

    "cough": {
        "keywords": [
            "cough",
            "dry cough",
            "wet cough",
            "persistent cough"
        ],
        "medicines": [
            "Dextromethorphan",
            "Guaifenesin",
            "Ambroxol",
            "Bromhexine"
        ]
    },

    "sore throat": {
        "keywords": [
            "sore throat",
            "throat pain",
            "throat infection"
        ],
        "medicines": [
            "Paracetamol",
            "Ibuprofen",
            "Benzocaine Lozenges"
        ]
    },

    "headache": {
        "keywords": [
            "headache",
            "migraine",
            "head pain"
        ],
        "medicines": [
            "Paracetamol",
            "Ibuprofen",
            "Naproxen"
        ]
    },

    "migraine": {
        "keywords": [
            "migraine",
            "severe headache"
        ],
        "medicines": [
            "Sumatriptan",
            "Rizatriptan",
            "Naproxen"
        ]
    },

    "diabetes": {
        "keywords": [
            "diabetes",
            "diabetic",
            "high blood sugar",
            "type 2 diabetes"
        ],
        "medicines": [
            "Metformin",
            "Empagliflozin",
            "Sitagliptin",
            "Insulin"
        ]
    },

    "hypertension": {
        "keywords": [
            "hypertension",
            "high blood pressure",
            "blood pressure"
        ],
        "medicines": [
            "Amlodipine",
            "Losartan",
            "Telmisartan",
            "Lisinopril"
        ]
    },

    "high cholesterol": {
        "keywords": [
            "cholesterol",
            "high cholesterol",
            "lipid"
        ],
        "medicines": [
            "Atorvastatin",
            "Rosuvastatin",
            "Simvastatin"
        ]
    },

    "asthma": {
        "keywords": [
            "asthma",
            "wheezing",
            "shortness of breath"
        ],
        "medicines": [
            "Salbutamol",
            "Budesonide",
            "Formoterol"
        ]
    },

    "acid reflux": {
        "keywords": [
            "acid reflux",
            "gerd",
            "heartburn",
            "acidity"
        ],
        "medicines": [
            "Pantoprazole",
            "Omeprazole",
            "Esomeprazole"
        ]
    },

    "diarrhea": {
        "keywords": [
            "diarrhea",
            "loose motion",
            "loose stools"
        ],
        "medicines": [
            "Loperamide",
            "Oral Rehydration Salts (ORS)",
            "Racecadotril"
        ]
    },

    "constipation": {
        "keywords": [
            "constipation",
            "hard stool"
        ],
        "medicines": [
            "Lactulose",
            "Polyethylene Glycol",
            "Bisacodyl"
        ]
    },

    "vomiting": {
        "keywords": [
            "vomiting",
            "nausea",
            "throwing up"
        ],
        "medicines": [
            "Ondansetron",
            "Domperidone",
            "Metoclopramide"
        ]
    },

    "urinary tract infection": {
        "keywords": [
            "uti",
            "urinary tract infection",
            "urine infection"
        ],
        "medicines": [
            "Nitrofurantoin",
            "Trimethoprim-Sulfamethoxazole",
            "Fosfomycin"
        ]
    },

    "skin infection": {
        "keywords": [
            "skin infection",
            "boil",
            "infected wound"
        ],
        "medicines": [
            "Mupirocin",
            "Cephalexin",
            "Flucloxacillin"
        ]
    },

    "fungal infection": {
        "keywords": [
            "fungal infection",
            "ringworm",
            "athlete's foot",
            "candida"
        ],
        "medicines": [
            "Clotrimazole",
            "Fluconazole",
            "Terbinafine"
        ]
    },

    "ear infection": {
        "keywords": [
            "ear infection",
            "ear pain",
            "otitis"
        ],
        "medicines": [
            "Amoxicillin",
            "Ofloxacin Ear Drops"
        ]
    },

    "eye infection": {
        "keywords": [
            "eye infection",
            "pink eye",
            "conjunctivitis"
        ],
        "medicines": [
            "Moxifloxacin Eye Drops",
            "Chloramphenicol Eye Drops"
        ]
    },

    "toothache": {
        "keywords": [
            "toothache",
            "tooth pain",
            "dental pain"
        ],
        "medicines": [
            "Ibuprofen",
            "Paracetamol",
            "Amoxicillin"
        ]
    }
}


def get_common_medicines(query: str):

    query = query.lower()

    for disease, info in COMMON_TREATMENTS.items():

        for keyword in info["keywords"]:

            if keyword in query:

                return {
                    "status": "success",
                    "condition": disease,
                    "medicines": info["medicines"]
                }

    return {
        "status": "failed",
        "condition": "",
        "medicines": []
    }