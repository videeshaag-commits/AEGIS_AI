from PIL import Image
import numpy as np
from model.model_manager import get_model_instance

model = None

IMG_SIZE = 224


def preprocess_image(image_path):

    image = Image.open(image_path).convert("RGB")

    image = image.resize((IMG_SIZE, IMG_SIZE))

    image_array = np.array(image).astype(np.float32)

    image_array = (image_array / 127.5) - 1

    image_array = np.expand_dims(image_array, axis=0)

    return image_array

def predict_disease(image_path):

    global model

    if model is None:
        model = get_model_instance()

    try:

        processed_image = preprocess_image(
            image_path
        )

        prediction = model.predict(
            processed_image
        )

        return prediction

    except Exception as e:

        return {
            "error": str(e)
        }
    try:

        processed_image = preprocess_image(image_path)

        prediction = model.predict(processed_image)

        return prediction

    except Exception as e:

        return {
            "error": str(e)
        }