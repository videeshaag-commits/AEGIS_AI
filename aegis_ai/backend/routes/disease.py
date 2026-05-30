import os
import shutil
import numpy as np
import tensorflow as tf

from PIL import Image
from fastapi import APIRouter, UploadFile, File, HTTPException

router = APIRouter()

# ==========================
# Ensure uploads directory
# ==========================

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ==========================
# Load labels
# ==========================

try:
    with open("model/labels.txt", "r") as f:
        classes = [line.strip() for line in f.readlines()]
except Exception as e:
    raise RuntimeError(
        f"Failed to load labels.txt: {e}"
    )

# ==========================
# Load TFLite Model
# ==========================

try:
    interpreter = tf.lite.Interpreter(
        model_path="model/model_unquant.tflite"
    )

    interpreter.allocate_tensors()

    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()

except Exception as e:
    raise RuntimeError(
        f"Failed to load model: {e}"
    )

# ==========================
# Prediction Endpoint
# ==========================

@router.post("/predict")
async def predict(file: UploadFile = File(...)):

    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Only image files are allowed"
        )

    temp_file = os.path.join(
        UPLOAD_DIR,
        file.filename
    )

    try:

        with open(temp_file, "wb") as buffer:
            shutil.copyfileobj(
                file.file,
                buffer
            )

        img = Image.open(temp_file).convert("RGB")

        img = img.resize((224, 224))

        img_array = np.array(
            img
        ).astype(np.float32)

        img_array = (
            img_array / 127.5
        ) - 1

        img_array = np.expand_dims(
            img_array,
            axis=0
        )

        interpreter.set_tensor(
            input_details[0]["index"],
            img_array
        )

        interpreter.invoke()

        prediction = interpreter.get_tensor(
            output_details[0]["index"]
        )

        index = int(
            np.argmax(prediction)
        )

        confidence = float(
            np.max(prediction) * 100
        )

        disease = classes[index]

        return {
            "success": True,
            "disease": disease,
            "confidence": round(confidence, 2)
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )

    finally:

        if os.path.exists(temp_file):
            os.remove(temp_file)