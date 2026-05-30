from fastapi import FastAPI,UploadFile,File,Body
from fastapi.middleware.cors import CORSMiddleware

# Import Routers
from routes.disease import router as disease_router
from services.gemini_service import ask_ai

# Uncomment these when the files exist
from routes.auth import router as auth_router
from routes.weather import router as weather_router
from routes.market import router as market_router
from routes.alerts import router as alerts_router
from routes.sensors import router as sensors_router
from routes.reports import router as reports_router
from routes.chatbot import router as chatbot_router

app = FastAPI(
    title="Aegis AI Backend",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ======================
# Register Routes
# ======================

app.include_router(
    disease_router,
    prefix="/api/disease",
    tags=["Disease Detection"]
)

app.include_router(
    auth_router,
    prefix="/api/auth",
    tags=["Authentication"]
)

app.include_router(
    weather_router,
    prefix="/api/weather",
    tags=["Weather"]
)

app.include_router(
    market_router,
    prefix="/api/market",
    tags=["Market Prices"]
)

app.include_router(
    alerts_router,
    prefix="/api/alerts",
    tags=["Alerts"]
)

app.include_router(
    sensors_router,
    prefix="/api/sensors",
    tags=["Sensors"]
)

app.include_router(
    reports_router,
    prefix="/api/reports",
    tags=["Reports"]
)

app.include_router(
    chatbot_router,
    prefix="/api/chatbot",
    tags=["Chatbot"]
)

# ======================
# Health Check
# ======================

@app.get("/")
async def home():
    return {
        "status": "success",
        "message": "Aegis AI Backend Running"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy"
    }

@app.post("/upload-soil-report")
async def upload_soil_report(file: UploadFile = File(...)):
    os.makedirs("uploads", exist_ok=True)

    path = os.path.join("uploads", file.filename)

    with open(path, "wb") as f:
        f.write(await file.read())

    return {
        "success": True,
        "filename": file.filename
    }
@app.post("/api/ai")
async def ai_chat(data: dict = Body(...)):

    prompt = data.get("prompt")

    answer = ask_ai(prompt)

    return {
        "status": "success",
        "response": answer
    }