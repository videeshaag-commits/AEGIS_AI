from pymongo import MongoClient

client = MongoClient(
    "mongodb://localhost:27017",
    serverSelectionTimeoutMS=5000
)

db = client["aegis_ai"]

users_collection = db["users"]

crops_collection = db["crops"]

predictions_collection = db["disease_predictions"]

weather_collection = db["weather_data"]

reports_collection = db["soil_reports"]

chat_collection = db["chat_history"]

alerts_collection = db["alerts"]

sensors_collection = db["sensor_data"]

try:
    client.admin.command("ping")
    print("MongoDB Connected Successfully")
except Exception as e:
    print(f"MongoDB Connection Error: {e}")