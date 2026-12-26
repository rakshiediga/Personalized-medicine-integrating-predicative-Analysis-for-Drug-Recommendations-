import csv
import os
import re
from flask import Flask, jsonify, render_template, request
import numpy as np
import pandas as pd
from sklearn import preprocessing
from sklearn.metrics import accuracy_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier, _tree

try:
    import mysql.connector
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False

app = Flask(__name__)

# Built-in fallback medication reference (used when MySQL on localhost:3308 is unavailable)
MEDICATION_FALLBACK = {
    "(vertigo) Paroymsal  Positional Vertigo": ["Meclizine", "Dimenhydrinate", "Betahistine"],
    "AIDS": ["Antiretroviral Therapy (ART)", "Tenofovir/Emtricitabine", "Dolutegravir"],
    "Acne": ["Benzoyl Peroxide", "Salicylic Acid", "Adapalene", "Clindamycin"],
    "Alcoholic hepatitis": ["Corticosteroids (Prednisolone)", "Pentoxifylline", "Thiamine & Nutritional Support"],
    "Allergy": ["Cetirizine", "Loratadine", "Fexofenadine", "Diphenhydramine"],
    "Arthritis": ["Ibuprofen", "Naproxen", "Acetaminophen", "Diclofenac Gel"],
    "Bronchial Asthma": ["Albuterol (Salbutamol) Inhaler", "Budesonide Inhaler", "Montelukast"],
    "Cervical spondylosis": ["Ibuprofen", "Acetaminophen", "Cyclobenzaprine", "Topical Diclofenac"],
    "Chicken pox": ["Acyclovir", "Calamine Lotion", "Acetaminophen (avoid aspirin)"],
    "Chronic cholestasis": ["Ursodeoxycholic Acid (UDCA)", "Cholestyramine", "Vitamin A/D/E/K Supplements"],
    "Common Cold": ["Acetaminophen", "Pseudoephedrine", "Saline Nasal Spray", "Dextromethorphan"],
    "Dengue": ["Acetaminophen (avoid NSAIDs/aspirin)", "Oral Rehydration Salts (ORS)", "IV Fluids (clinical)"],
    "Diabetes": ["Metformin", "Insulin", "Glipizide", "Empagliflozin"],
    "Dimorphic hemmorhoids(piles)": ["Hydrocortisone Cream", "Witch Hazel Pads", "Psyllium Fiber", "Docusate"],
    "Drug Reaction": ["Stop offending drug", "Cetirizine / Diphenhydramine", "Topical Hydrocortisone", "Epinephrine (severe)"],
    "Fungal infection": ["Clotrimazole", "Terbinafine", "Fluconazole", "Ketoconazole"],
    "GERD": ["Omeprazole", "Pantoprazole", "Famotidine", "Calcium Carbonate Antacid"],
    "Gastroenteritis": ["Oral Rehydration Salts (ORS)", "Loperamide", "Ondansetron", "Bismuth Subsalicylate"],
    "Heart attack": ["Emergency 911/108 immediately", "Aspirin (chewed if advised)", "Nitroglycerin"],
    "Hepatitis B": ["Entecavir", "Tenofovir", "Pegylated Interferon alfa"],
    "Hepatitis C": ["Sofosbuvir/Velpatasvir", "Glecaprevir/Pibrentasvir"],
    "Hepatitis D": ["Pegylated Interferon alfa", "Bulevirtide (where approved)"],
    "Hepatitis E": ["Supportive Care & Hydration", "Rest", "Ribavirin (severe/chronic cases)"],
    "Hypertension": ["Amlodipine", "Lisinopril", "Losartan", "Hydrochlorothiazide"],
    "Hyperthyroidism": ["Methimazole", "Propylthiouracil", "Propranolol (symptom control)"],
    "Hypoglycemia": ["Glucose Tablets / Juice (15g carbs)", "Dextrose", "Glucagon (severe)"],
    "Hypothyroidism": ["Levothyroxine"],
    "Impetigo": ["Mupirocin Ointment", "Retapamulin", "Cephalexin (oral)"],
    "Jaundice": ["Supportive Hydration", "Ursodeoxycholic Acid (if cholestatic)", "Treat underlying cause"],
    "Malaria": ["Artemether-Lumefantrine", "Chloroquine", "Atovaquone-Proguanil", "Doxycycline"],
    "Migraine": ["Sumatriptan", "Ibuprofen", "Naproxen", "Rizatriptan"],
    "Osteoarthristis": ["Acetaminophen", "Ibuprofen", "Naproxen", "Topical Diclofenac"],
    "Paralysis (brain hemorrhage)": ["Emergency Hospital Care", "Blood Pressure Control", "Rehabilitation Therapy"],
    "Peptic ulcer diseae": ["Omeprazole", "Pantoprazole", "Sucralfate", "H. pylori Antibiotic Regimen"],
    "Pneumonia": ["Amoxicillin", "Azithromycin", "Doxycycline", "Levofloxacin"],
    "Psoriasis": ["Topical Corticosteroids", "Calcipotriene", "Coal Tar", "Methotrexate (severe)"],
    "Tuberculosis": ["Isoniazid", "Rifampin", "Pyrazinamide", "Ethambutol"],
    "Typhoid": ["Azithromycin", "Ceftriaxone", "Ciprofloxacin"],
    "Urinary tract infection": ["Nitrofurantoin", "Trimethoprim-Sulfamethoxazole", "Fosfomycin"],
    "Varicose veins": ["Compression Stockings", "Topical Horse Chestnut Extract", "Acetaminophen (for ache)"],
    "hepatitis A": ["Supportive Care & Rest", "Hydration", "Avoid Alcohol & Acetaminophen excess"],
}


def normalize_key(name: str) -> str:
    return " ".join(name.strip().lower().replace("hemorrhoids", "hemmorhoids").split())


def format_symptom_label(col: str) -> str:
    return col.strip().replace("_", " ").replace("  ", " ").title()


def load_csv_maps():
    descriptions = {}
    with open("MasterData/symptom_Description.csv", encoding="utf-8", errors="ignore") as f:
        for row in csv.reader(f):
            if len(row) >= 2:
                descriptions[normalize_key(row[0])] = row[1].strip()

    precautions = {}
    with open("MasterData/symptom_precaution.csv", encoding="utf-8", errors="ignore") as f:
        for row in csv.reader(f):
            if len(row) >= 2:
                items = [c.strip() for c in row[1:] if c.strip()]
                precautions[normalize_key(row[0])] = items

    severity = {}
    sev_path = "MasterData/Symptom_severity.csv"
    if not os.path.exists(sev_path):
        sev_path = "MasterData/symptom_severity.csv"
    with open(sev_path, encoding="utf-8", errors="ignore") as f:
        for row in csv.reader(f):
            if len(row) >= 2:
                try:
                    severity[row[0].strip()] = int(row[1].strip())
                except ValueError:
                    pass

    meds = {normalize_key(k): v for k, v in MEDICATION_FALLBACK.items()}
    return descriptions, precautions, severity, meds


def train_models():
    training = pd.read_csv("Data/Training.csv")
    testing = pd.read_csv("Data/Testing.csv")
    cols = list(training.columns[:-1])

    x = training[cols]
    y_raw = training["prognosis"]

    le = preprocessing.LabelEncoder()
    y = le.fit_transform(y_raw)

    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.33, random_state=42)

    dt_clf = DecisionTreeClassifier(random_state=42)
    dt_clf.fit(x_train, y_train)
    dt_cv_score = float(cross_val_score(dt_clf, x_test, y_test, cv=3).mean())

    svm_clf = SVC(probability=True, random_state=42)
    svm_clf.fit(x_train, y_train)
    svm_test_score = float(svm_clf.score(x_test, y_test))

    # Also evaluate against Testing.csv for transparency
    test_x = testing[cols]
    test_y = le.transform(testing["prognosis"])
    dt_holdout_acc = float(accuracy_score(test_y, dt_clf.predict(test_x)))
    svm_holdout_acc = float(accuracy_score(test_y, svm_clf.predict(test_x)))

    reduced_data = training.groupby(training["prognosis"]).max()

    return {
        "cols": cols,
        "symptoms_index": {s: i for i, s in enumerate(cols)},
        "label_encoder": le,
        "dt_clf": dt_clf,
        "svm_clf": svm_clf,
        "reduced_data": reduced_data,
        "dt_score": round(dt_cv_score * 100, 1),
        "svm_score": round(svm_test_score * 100, 1),
        "dt_holdout": round(dt_holdout_acc * 100, 1),
        "svm_holdout": round(svm_holdout_acc * 100, 1),
        "disease_count": int(len(le.classes_)),
    }


print("Loading datasets and training ML models...")
DESCRIPTIONS, PRECAUTIONS, SEVERITY, MEDS_FALLBACK = load_csv_maps()
MODELS = train_models()
print(
    f"Ready! {len(MODELS['cols'])} symptoms, {MODELS['disease_count']} diseases | "
    f"DT CV: {MODELS['dt_score']}% | SVM: {MODELS['svm_score']}%"
)


def lookup_medications(disease_name: str):
    cleaned = disease_name.strip()
    if MYSQL_AVAILABLE:
        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password="root",
                database="diseaser_drug",
                port=3308,
                charset="utf8",
                connection_timeout=1,
            )
            cursor = conn.cursor()
            cursor.execute(
                "SELECT medication FROM drug WHERE disease = %s ORDER BY RAND() LIMIT 4",
                (cleaned,),
            )
            rows = [r[0] for r in cursor.fetchall() if r and r[0]]
            if rows:
                return rows, "MySQL Database"
        except Exception:
            pass
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    fallback = MEDS_FALLBACK.get(normalize_key(cleaned), [])
    return fallback, "Built-in Reference"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/meta")
def api_meta():
    symptoms = [
        {
            "id": col,
            "label": format_symptom_label(col),
            "severity": SEVERITY.get(col.strip(), SEVERITY.get(col.strip().replace(" ", ""), 3)),
        }
        for col in MODELS["cols"]
    ]
    return jsonify(
        {
            "symptoms": symptoms,
            "symptom_count": len(symptoms),
            "disease_count": MODELS["disease_count"],
            "models": {
                "decision_tree": MODELS["dt_score"],
                "svm": MODELS["svm_score"],
            },
        }
    )


def get_followup_symptoms(initial_symptom: str):
    """Traverse the Decision Tree using the initial symptom (like finalGUI.py) to get follow-up symptom questions."""
    tree = MODELS["dt_clf"].tree_
    cols = MODELS["cols"]
    le = MODELS["label_encoder"]
    reduced = MODELS["reduced_data"]

    node = 0
    while tree.feature[node] != _tree.TREE_UNDEFINED:
        name = cols[tree.feature[node]]
        val = 1.0 if name == initial_symptom else 0.0
        if val <= tree.threshold[node]:
            node = tree.children_left[node]
        else:
            node = tree.children_right[node]

    disease_idx = int(np.argmax(tree.value[node][0]))
    disease_name = le.inverse_transform([disease_idx])[0]
    row = reduced.loc[disease_name]
    followups = [col for col in reduced.columns if row[col] > 0 and col != initial_symptom]
    # Limit to a concise conversational set (up to 7 questions)
    return disease_name.strip(), followups[:7]


def build_prediction_result(patient_name: str, valid_symptoms: list, days: int, age=None):
    input_vec = np.zeros(len(MODELS["cols"]))
    for s in valid_symptoms:
        input_vec[MODELS["symptoms_index"][s]] = 1

    df_vec = pd.DataFrame([input_vec], columns=MODELS["cols"])

    le = MODELS["label_encoder"]
    dt_pred = le.inverse_transform(MODELS["dt_clf"].predict(df_vec))[0].strip()
    svm_probs = MODELS["svm_clf"].predict_proba(df_vec)[0]
    svm_idx = int(np.argmax(svm_probs))
    svm_pred = le.inverse_transform([svm_idx])[0].strip()
    svm_conf = round(float(svm_probs[svm_idx]) * 100, 1)

    top_indices = np.argsort(svm_probs)[::-1][:3]
    top_predictions = [
        {
            "disease": le.inverse_transform([int(i)])[0].strip(),
            "confidence": round(float(svm_probs[i]) * 100, 1),
        }
        for i in top_indices
    ]

    primary_disease = svm_pred
    models_agree = normalize_key(dt_pred) == normalize_key(svm_pred)

    sev_sum = sum(
        SEVERITY.get(s.strip(), SEVERITY.get(s.strip().replace(" ", ""), 3))
        for s in valid_symptoms
    )
    severity_score = round((sev_sum * days) / (len(valid_symptoms) + 1), 1)
    is_urgent = severity_score > 13 or normalize_key(primary_disease) in {
        normalize_key("Heart attack"),
        normalize_key("Paralysis (brain hemorrhage)"),
    }

    if is_urgent:
        urgency_level = "high"
        urgency_message = "You should consult a doctor promptly for a proper medical evaluation."
    else:
        urgency_level = "moderate"
        urgency_message = "It may be manageable with precautions, but monitor your symptoms and see a doctor if they worsen."

    if age is not None:
        if age < 12:
            urgency_message += " Since the patient is a child, please confirm any medication and dosage with a pediatrician."
        elif age >= 65:
            urgency_message += " For older adults (65+), it is advisable to check with a physician before starting new medication."

    norm = normalize_key(primary_disease)
    description = DESCRIPTIONS.get(
        norm, "Consult a qualified healthcare professional for a detailed diagnosis."
    )
    precautions = PRECAUTIONS.get(norm, ["Consult a doctor", "Stay hydrated", "Get adequate rest"])
    medications, drug_source = lookup_medications(primary_disease)

    return {
        "patient_name": patient_name or "Guest",
        "age": age,
        "days": days,
        "selected_symptoms": [
            {"id": s, "label": format_symptom_label(s)} for s in valid_symptoms
        ],
        "primary_disease": primary_disease,
        "display_disease": (
            "Heart-Related Problem (Seek Immediate Care)"
            if normalize_key(primary_disease) == normalize_key("Heart attack")
            else primary_disease
        ),
        "decision_tree_prediction": dt_pred,
        "svm_prediction": svm_pred,
        "svm_confidence": svm_conf,
        "models_agree": models_agree,
        "top_predictions": top_predictions,
        "severity_score": severity_score,
        "urgency_level": urgency_level,
        "urgency_message": urgency_message,
        "description": description,
        "precautions": precautions,
        "medications": medications,
        "drug_source": drug_source,
    }


@app.route("/api/predict", methods=["POST"])
def api_predict():
    payload = request.get_json(silent=True) or {}
    patient_name = (payload.get("name") or "").strip()
    selected = payload.get("symptoms") or []
    try:
        days = max(1, int(payload.get("days", 1)))
    except (TypeError, ValueError):
        days = 1

    age = None
    if payload.get("age") is not None and str(payload.get("age")).strip() != "":
        try:
            parsed_age = int(payload.get("age"))
            if 0 < parsed_age <= 120:
                age = parsed_age
        except (TypeError, ValueError):
            age = None

    valid_symptoms = [s for s in selected if s in MODELS["symptoms_index"]]
    if not valid_symptoms:
        return jsonify({"error": "Please select at least one valid symptom."}), 400

    return jsonify(build_prediction_result(patient_name, valid_symptoms, days, age))


SYMPTOM_SYNONYMS = {
    "head pain": ["headache"],
    "head ache": ["headache"],
    "migraine": ["headache"],
    "fever": ["high_fever", "mild_fever"],
    "body pain": ["muscle_pain", "joint_pain"],
    "body ache": ["muscle_pain", "joint_pain"],
    "stomach ache": ["stomach_pain", "abdominal_pain", "belly_pain"],
    "tummy pain": ["stomach_pain", "abdominal_pain"],
    "belly ache": ["belly_pain", "stomach_pain"],
    "loose motion": ["diarrhoea"],
    "loose motions": ["diarrhoea"],
    "diarrhea": ["diarrhoea"],
    "throwing up": ["vomiting"],
    "puke": ["vomiting"],
    "tired": ["fatigue", "lethargy", "weakness_in_limbs"],
    "tiredness": ["fatigue", "lethargy"],
    "weak": ["fatigue", "weakness_in_limbs"],
    "weakness": ["fatigue", "weakness_in_limbs", "muscle_weakness"],
    "cold": ["continuous_sneezing", "chills", "runny_nose", "congestion"],
    "sneeze": ["continuous_sneezing"],
    "sneezing": ["continuous_sneezing"],
    "nose block": ["congestion", "sinus_pressure"],
    "blocked nose": ["congestion"],
    "rash": ["skin_rash", "nodal_skin_eruptions"],
    "itch": ["itching"],
    "itchy": ["itching"],
    "itchiness": ["itching"],
    "shortness of breath": ["breathlessness"],
    "breathing problem": ["breathlessness"],
    "breathing difficulty": ["breathlessness"],
    "throat pain": ["throat_irritation", "patches_in_throat"],
    "sore throat": ["throat_irritation", "patches_in_throat"],
    "sugar": ["irregular_sugar_level"],
    "urine burning": ["burning_micturition"],
    "burning urine": ["burning_micturition"],
    "pimple": ["pus_filled_pimples", "blackheads"],
    "pimples": ["pus_filled_pimples", "blackheads"],
    "acne": ["pus_filled_pimples", "blackheads"],
    "dizzy": ["dizziness", "spinning_movements"],
    "vertigo": ["spinning_movements", "dizziness"],
    "eye yellow": ["yellowing_of_eyes"],
    "yellow eyes": ["yellowing_of_eyes"],
    "skin yellow": ["yellowish_skin"],
    "yellow skin": ["yellowish_skin"],
    "gas": ["passage_of_gases", "acidity", "indigestion"],
    "acidity": ["acidity", "indigestion"],
    "knee pain": ["knee_pain", "joint_pain"],
    "back ache": ["back_pain"],
    "neck ache": ["neck_pain"],
}


@app.route("/api/followups", methods=["POST"])
def api_followups():
    payload = request.get_json(silent=True) or {}
    query = (payload.get("symptom") or "").strip()
    if not query:
        return jsonify({"error": "Please enter a symptom."}), 400

    cols = MODELS["cols"]
    lower_q = " ".join(query.lower().split())
    norm_q = lower_q.replace(" ", "_")

    if norm_q in MODELS["symptoms_index"]:
        matches = [norm_q]
    elif lower_q in SYMPTOM_SYNONYMS:
        matches = [s for s in SYMPTOM_SYNONYMS[lower_q] if s in MODELS["symptoms_index"]]
    else:
        pattern = re.compile(re.escape(norm_q), re.IGNORECASE)
        matches = [c for c in cols if pattern.search(c) or lower_q in format_symptom_label(c).lower()]

        # Try partial synonym match if still empty
        if not matches:
            syn_hits = []
            for key, targets in SYMPTOM_SYNONYMS.items():
                if key in lower_q or lower_q in key:
                    for t in targets:
                        if t in MODELS["symptoms_index"] and t not in syn_hits:
                            syn_hits.append(t)
            matches = syn_hits

    if not matches:
        return jsonify({
            "matches": [],
            "message": "I couldn't find that symptom. Try words like fever, cough, itching, headache, or tap \"All Symptoms\" below to pick from the full list.",
        })

    if len(matches) == 1:
        sym_id = matches[0]
        _, followups = get_followup_symptoms(sym_id)
        return jsonify({
            "resolved": True,
            "symptom": {"id": sym_id, "label": format_symptom_label(sym_id)},
            "followups": [{"id": f, "label": format_symptom_label(f)} for f in followups],
        })

    return jsonify({
        "resolved": False,
        "matches": [{"id": m, "label": format_symptom_label(m)} for m in matches[:10]],
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
