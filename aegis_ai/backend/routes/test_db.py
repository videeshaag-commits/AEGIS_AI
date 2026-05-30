from database import MongoDBManager

try:
    # Connect to database
    db = MongoDBManager()

    # Check connection
    if db.is_connected():
        print("✅ MongoDB Connected Successfully")

        # Test insert
        test_data = {
            "patient_id": "TEST001",
            "disease": "Healthy",
            "confidence": 99.5
        }

        record_id = db.save_prediction(test_data)

        if record_id:
            print(f"✅ Test Record Inserted: {record_id}")
        else:
            print("❌ Insert Failed")

    else:
        print("❌ Database Connection Failed")

except Exception as e:
    print(f"❌ Error: {e}")