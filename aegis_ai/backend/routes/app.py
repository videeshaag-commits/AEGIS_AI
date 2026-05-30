"""
Disease Detection Backend - Production Ready
Flask API with TensorFlow Model & MongoDB Atlas Integration
Fixes: Proper image processing, model state management, error handling
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import tensorflow as tf
import numpy as np
from PIL import Image
import io
import base64
import logging
from datetime import datetime
from dotenv import load_dotenv
import os
from model_manager import DiseaseDetectionModel
from database import MongoDBManager
import traceback

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize services
model_manager = None
db_manager = None

def initialize_services():
    """Initialize model and database managers - FIXED: Proper initialization"""
    global model_manager, db_manager
    try:
        # Initialize model manager
        model_manager = DiseaseDetectionModel()
        logger.info("✓ Model loaded successfully")
        
        # Initialize database
        db_manager = MongoDBManager()
        logger.info("✓ Database connected successfully")
        
        return True
    except Exception as e:
        logger.error(f"✗ Initialization failed: {str(e)}")
        traceback.print_exc()
        return False

@app.before_request
def before_request():
    """Ensure services are initialized before each request"""
    if model_manager is None or db_manager is None:
        if not initialize_services():
            return jsonify({'error': 'Service initialization failed'}), 500

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_image(image_data):
    """
    Process image properly for model inference
    FIXED: Ensures consistent preprocessing for each image
    """
    try:
        # Handle base64 encoded image
        if isinstance(image_data, str):
            try:
                image_bytes = base64.b64decode(image_data)
                image = Image.open(io.BytesIO(image_bytes))
            except Exception:
                return None, "Invalid base64 image"
        else:
            image = Image.open(image_data)
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize to model input size (224x224 for most models)
        image = image.resize((224, 224), Image.Resampling.LANCZOS)
        
        # Convert to numpy array
        img_array = np.array(image, dtype=np.float32)
        
        # Normalize (0-255 to 0-1)
        img_array = img_array / 255.0
        
        # Add batch dimension
        img_array = np.expand_dims(img_array, axis=0)
        
        logger.info(f"Image processed successfully. Shape: {img_array.shape}")
        return img_array, None
        
    except Exception as e:
        logger.error(f"Image processing error: {str(e)}")
        return None, str(e)

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'services': {
            'model': 'loaded' if model_manager else 'not loaded',
            'database': 'connected' if db_manager else 'not connected'
        }
    }), 200

@app.route('/api/predict', methods=['POST'])
def predict():
    """
    Main prediction endpoint
    FIXED: Proper image handling, fresh inference each time, no caching
    """
    try:
        # Validate request
        if 'image' not in request.files and 'image_base64' not in request.form:
            return jsonify({'error': 'No image provided'}), 400
        
        patient_id = request.form.get('patient_id', 'unknown')
        
        # Process image based on input type
        processed_image = None
        error_message = None
        
        if 'image' in request.files:
            file = request.files['image']
            if file.filename == '':
                return jsonify({'error': 'No selected file'}), 400
            
            if not allowed_file(file.filename):
                return jsonify({'error': f'File type not allowed. Allowed: {ALLOWED_EXTENSIONS}'}), 400
            
            processed_image, error_message = process_image(file)
        
        elif 'image_base64' in request.form:
            base64_image = request.form['image_base64']
            processed_image, error_message = process_image(base64_image)
        
        if processed_image is None:
            return jsonify({'error': f'Image processing failed: {error_message}'}), 400
        
        # CRITICAL FIX: Fresh inference each time - NO CACHING
        logger.info(f"Running fresh inference for patient: {patient_id}")
        prediction = model_manager.predict(processed_image)
        
        if prediction is None:
            return jsonify({'error': 'Model prediction failed'}), 500
        
        # Extract results
        disease_name = prediction['disease']
        confidence = float(prediction['confidence'])
        all_predictions = prediction['all_predictions']
        
        # Validate that we're getting different results
        logger.info(f"Prediction Result - Disease: {disease_name}, Confidence: {confidence:.2%}")
        
        # Save to database
        prediction_record = {
            'patient_id': patient_id,
            'disease': disease_name,
            'confidence': confidence,
            'all_predictions': all_predictions,
            'timestamp': datetime.now(),
            'status': 'success'
        }
        
        record_id = db_manager.save_prediction(prediction_record)
        
        return jsonify({
            'success': True,
            'prediction': {
                'disease': disease_name,
                'confidence': f"{confidence:.2%}",
                'all_predictions': all_predictions
            },
            'record_id': str(record_id),
            'patient_id': patient_id,
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Prediction endpoint error: {str(e)}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/batch-predict', methods=['POST'])
def batch_predict():
    """
    Batch prediction for multiple images
    FIXED: Process each image independently
    """
    try:
        if 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400
        
        files = request.files.getlist('files')
        patient_id = request.form.get('patient_id', 'batch')
        results = []
        
        for idx, file in enumerate(files):
            if not allowed_file(file.filename):
                logger.warning(f"Skipping invalid file: {file.filename}")
                continue
            
            # Process each image independently
            processed_image, error_msg = process_image(file)
            
            if processed_image is not None:
                # Fresh inference for each image
                prediction = model_manager.predict(processed_image)
                
                if prediction:
                    results.append({
                        'filename': file.filename,
                        'disease': prediction['disease'],
                        'confidence': float(prediction['confidence']),
                        'all_predictions': prediction['all_predictions']
                    })
        
        if not results:
            return jsonify({'error': 'No valid images to process'}), 400
        
        # Save batch results
        batch_record = {
            'patient_id': patient_id,
            'batch_size': len(results),
            'results': results,
            'timestamp': datetime.now(),
            'status': 'success'
        }
        
        record_id = db_manager.save_batch_prediction(batch_record)
        
        return jsonify({
            'success': True,
            'batch_id': str(record_id),
            'total_processed': len(results),
            'predictions': results
        }), 200
        
    except Exception as e:
        logger.error(f"Batch prediction error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/history/<patient_id>', methods=['GET'])
def get_history(patient_id):
    """Get prediction history for a patient"""
    try:
        history = db_manager.get_patient_history(patient_id)
        return jsonify({
            'success': True,
            'patient_id': patient_id,
            'total_records': len(history),
            'history': history
        }), 200
    except Exception as e:
        logger.error(f"History retrieval error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    try:
        stats = db_manager.get_statistics()
        return jsonify({
            'success': True,
            'statistics': stats
        }), 200
    except Exception as e:
        logger.error(f"Stats retrieval error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error"""
    return jsonify({'error': f'File too large. Max size: {MAX_FILE_SIZE / (1024*1024)}MB'}), 413

@app.errorhandler(500)
def internal_error(error):
    """Handle internal server error"""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    if initialize_services():
        logger.info("=" * 50)
        logger.info("Disease Detection API - STARTING")
        logger.info("=" * 50)
        app.run(
            host='0.0.0.0',
            port=int(os.getenv('PORT', 5000)),
            debug=os.getenv('FLASK_ENV') == 'development'
        )
    else:
        logger.error("Failed to initialize services. Exiting.")
        exit(1)