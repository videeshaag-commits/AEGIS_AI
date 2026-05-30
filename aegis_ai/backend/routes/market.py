from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def get_market():

    return {
        "crop": "Rice",
        "state": "Karnataka",
        "district": "Mysore",
        "price": 2850,
        "unit": "₹/quintal",
        "trend": "Rising"
    }