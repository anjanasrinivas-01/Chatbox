from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
from typing import Dict

app = FastAPI(title="Odisha Health Chatbot API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.mount("/static", StaticFiles(directory="static"), name="static")


class ChatRequest(BaseModel):
    message: str


disease_knowledge_base = {
    "malaria": {
        "symptoms": ["high fever", "chills", "sweating", "headaches", "nausea", "vomiting", "body aches", "fatigue", "muscle pain"],
        "prevention": ["use mosquito nets", "apply insect repellent", "wear protective clothing", "eliminate standing water", "use window screens"],
        "treatment": ["antimalarial medications (chloroquine, artemisinin)", "rest", "hydration", "medical supervision", "symptomatic treatment"],
        "overview": "Malaria is a mosquito-borne infectious disease caused by Plasmodium parasites. It is common in tropical and subtropical regions including Odisha."
    },
    "dengue": {
        "symptoms": ["high fever", "severe headache", "pain behind eyes", "joint and muscle pain", "rash", "mild bleeding", "nausea", "vomiting"],
        "prevention": ["prevent mosquito bites", "eliminate mosquito breeding sites", "use mosquito nets", "wear protective clothing", "use mosquito repellents"],
        "treatment": ["supportive care", "hydration", "pain relievers (avoid aspirin)", "medical monitoring", "rest", "hospitalization in severe cases"],
        "overview": "Dengue is a mosquito-borne viral infection that causes flu-like illness and can develop into severe dengue (dengue hemorrhagic fever)."
    },
    "jaundice": {
        "symptoms": ["yellowing of skin and eyes", "dark urine", "pale stools", "fatigue", "abdominal pain", "nausea", "vomiting", "fever"],
        "prevention": ["practice good hygiene", "safe drinking water", "proper sanitation", "vaccination (hepatitis A and B)", "avoid contaminated food"],
        "treatment": ["address underlying cause", "hydration", "medication for specific hepatitis types", "diet management", "rest", "medical supervision"],
        "overview": "Jaundice is a condition characterized by yellowing of the skin and eyes due to high bilirubin levels, often caused by liver problems or hepatitis."
    },
    "chicken pox": {
        "symptoms": ["fever", "itchy rash", "headache", "loss of appetite", "fatigue and malaise", "sore throat"],
        "prevention": ["vaccination", "avoid close contact", "good hand hygiene", "isolation of infected persons"],
        "treatment": ["symptomatic relief", "cool baths", "acetaminophen for fever", "antiviral medications"],
        "overview": "Chickenpox is a highly contagious viral infection caused by the varicella-zoster virus. It primarily affects children but can occur in adults."
    }
}


def fetch_health_data(disease_name):
    return f"Latest health advisory for {disease_name}: Always consult a healthcare professional for accurate diagnosis and treatment."

def generate_response(user_message: str) -> Dict[str, str]:
    user_message = user_message.lower()
    
    if any(word in user_message for word in ["hello", "hi", "hey", "greetings"]):
        return {
            "reply": "Hello! I'm your AI health assistant from the Government of Odisha. I can provide information about common diseases, their symptoms, prevention, and treatment. How can I help you today?",
            "suggestions": ["Malaria information", "Dengue symptoms", "Jaundice prevention", "Chicken pox treatment"]
        }

    detected_disease = None
    info_type = None

    for disease in disease_knowledge_base:
        if disease in user_message:
            detected_disease = disease
            break

    disease_keywords = {
        "fever": "malaria",
        "mosquito": "malaria",
        "dengue": "dengue",
        "yellow": "jaundice",
        "hepatitis": "jaundice",
        "chicken": "chicken pox",
        "varicella": "chicken pox",
        "blister": "chicken pox",
        "rash": "chicken pox",
        "pox": "chicken pox"
    }

    for keyword, disease in disease_keywords.items():
        if keyword in user_message:
            detected_disease = disease
            break

    if "symptom" in user_message:
        info_type = "symptoms"
    elif "prevent" in user_message or "avoid" in user_message:
        info_type = "prevention"
    elif "treat" in user_message or "cure" in user_message or "medicine" in user_message:
        info_type = "treatment"
    elif "overview" in user_message or "what is" in user_message:
        info_type = "overview"

    if detected_disease:
        disease_info = disease_knowledge_base[detected_disease]
        if info_type and info_type in disease_info:
            response = f"Here's information about {detected_disease} {info_type}:\n" + \
                       ", ".join(disease_info[info_type]) + ".\n\n" + fetch_health_data(detected_disease)
        else:
            response = f"Here's comprehensive information about {detected_disease}:\n" + disease_info["overview"] + "\n\n" + \
                       f"Symptoms: {', '.join(disease_info['symptoms'])}.\n" + \
                       f"Prevention: {', '.join(disease_info['prevention'])}.\n" + \
                       f"Treatment: {', '.join(disease_info['treatment'])}."
        suggestions = [f"{detected_disease.capitalize()} symptoms", f"How to prevent {detected_disease}",
                       f"{detected_disease.capitalize()} treatment"]
        return {"reply": response, "suggestions": suggestions}
    else:
        return {
            "reply": "I'm not sure I understand. I can provide information about diseases like malaria, dengue, jaundice, and chicken pox. Could you please specify which disease you're asking about?",
            "suggestions": ["Malaria information", "Dengue overview", "Jaundice symptoms", "What is chicken pox?"]
        }

@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        response = generate_response(request.message)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return FileResponse("static/index.html")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    if not os.path.exists("static"):
        os.makedirs("static")
    uvicorn.run(app, host="0.0.0.0", port=8000)