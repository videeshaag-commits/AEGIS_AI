from fastapi import APIRouter, HTTPException
from database.db import alerts_collection

router = APIRouter()

@router.get("/")
def get_alerts():

    try:

        alerts = list(
            alerts_collection.find(
                {},
                {"_id": 0}
            )
        )

        return {
            "status": "success",
            "total_alerts": len(alerts),
            "alerts": alerts
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )