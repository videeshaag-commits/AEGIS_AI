from fastapi import APIRouter, HTTPException
from database.db import sensors_collection

router = APIRouter()

@router.get("/")
def get_sensors():

    try:

        latest_sensor_data = sensors_collection.find_one(
            {},
            {"_id": 0},
            sort=[("_id", -1)]
        )

        if not latest_sensor_data:
            return {
                "status": "error",
                "message": "No sensor data found"
            }

        return {
            "status": "success",
            "data": latest_sensor_data
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )