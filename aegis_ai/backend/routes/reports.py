from fastapi import APIRouter, HTTPException
from database.db import reports_collection

router = APIRouter()

@router.get("/")
def get_reports():

    try:

        reports = list(
            reports_collection.find(
                {},
                {"_id": 0}
            )
        )

        return {
            "status": "success",
            "total_reports": len(reports),
            "reports": reports
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )