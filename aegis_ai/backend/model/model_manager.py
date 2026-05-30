import tensorflow as tf
import numpy as np
import logging
import os

logger = logging.getLogger(__name__)

class DiseaseDetectionModel:

    def __init__(self, model_path='model/model_unquant.tflite'):
        self.model_path = model_path
        self.interpreter = None
        self.input_details = None
        self.output_details = None

        self.DISEASE_CLASSES = self.load_labels()

        self.load_model()

    def load_labels(self):
        labels_path = "model/labels.txt"

        labels = {}

        try:
            with open(labels_path, "r") as f:
                for idx, line in enumerate(f.readlines()):
                    labels[idx] = line.strip()

        except Exception as e:
            logger.error(f"Error loading labels: {e}")

        return labels

    def load_model(self):
        try:
            self.interpreter = tf.lite.Interpreter(
                model_path=self.model_path
            )

            self.interpreter.allocate_tensors()

            self.input_details = self.interpreter.get_input_details()
            self.output_details = self.interpreter.get_output_details()

            logger.info("✓ TFLite model loaded successfully")

        except Exception as e:
            logger.error(f"Model loading failed: {e}")

    def predict(self, image_array):

        try:
            input_data = np.array(
                image_array,
                dtype=np.float32
            )

            self.interpreter.set_tensor(
                self.input_details[0]['index'],
                input_data
            )

            self.interpreter.invoke()

            output_data = self.interpreter.get_tensor(
                self.output_details[0]['index']
            )

            prediction_scores = output_data[0]

            predicted_class = int(np.argmax(prediction_scores))

            confidence = float(
                prediction_scores[predicted_class]
            )

            disease_name = self.DISEASE_CLASSES.get(
                predicted_class,
                "Unknown"
            )

            return {
                "disease": disease_name,
                "confidence": confidence,
                "predicted_class": predicted_class,
                "all_predictions": {
                    self.DISEASE_CLASSES.get(i, str(i)): float(score)
                    for i, score in enumerate(prediction_scores)
                }
            }

        except Exception as e:
            logger.error(f"Prediction failed: {e}")
            return None


model_instance = DiseaseDetectionModel()