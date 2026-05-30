"""
Disease Detection API Client
Utility for testing and integrating with the backend
"""

import requests
import json
import base64
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class DiseaseDetectionClient:
    """Client for disease detection API"""
    
    def __init__(self, base_url: str = 'http://localhost:5000'):
        """
        Initialize API client
        
        Args:
            base_url: Base URL of the API
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def health_check(self) -> bool:
        """Check if API is healthy"""
        try:
            response = self.session.get(f'{self.base_url}/api/health')
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return False
    
    def predict_file(self, image_path: str, patient_id: str = 'unknown') -> Optional[Dict]:
        """
        Predict disease from image file
        
        Args:
            image_path: Path to image file
            patient_id: Patient identifier
        
        Returns:
            Prediction result or None
        """
        try:
            if not Path(image_path).exists():
                logger.error(f"Image file not found: {image_path}")
                return None
            
            with open(image_path, 'rb') as f:
                files = {'image': f}
                data = {'patient_id': patient_id}
                
                response = self.session.post(
                    f'{self.base_url}/api/predict',
                    files=files,
                    data=data
                )
            
            if response.status_code == 200:
                logger.info(f"✓ Prediction successful for {Path(image_path).name}")
                return response.json()
            else:
                logger.error(f"✗ Prediction failed: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error during prediction: {str(e)}")
            return None
    
    def predict_base64(self, image_base64: str, patient_id: str = 'unknown') -> Optional[Dict]:
        """
        Predict disease from base64 encoded image
        
        Args:
            image_base64: Base64 encoded image string
            patient_id: Patient identifier
        
        Returns:
            Prediction result or None
        """
        try:
            data = {
                'image_base64': image_base64,
                'patient_id': patient_id
            }
            
            response = self.session.post(
                f'{self.base_url}/api/predict',
                data=data
            )
            
            if response.status_code == 200:
                logger.info(f"✓ Base64 prediction successful")
                return response.json()
            else:
                logger.error(f"✗ Prediction failed: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error during base64 prediction: {str(e)}")
            return None
    
    def predict_url_to_base64(self, image_path: str) -> str:
        """Convert image file to base64"""
        try:
            with open(image_path, 'rb') as f:
                return base64.b64encode(f.read()).decode('utf-8')
        except Exception as e:
            logger.error(f"Error encoding image: {str(e)}")
            return ""
    
    def batch_predict(self, image_paths: list, patient_id: str = 'batch') -> Optional[Dict]:
        """
        Batch predict from multiple images
        
        Args:
            image_paths: List of image file paths
            patient_id: Patient identifier
        
        Returns:
            Batch prediction result or None
        """
        try:
            files = [
                ('files', open(img_path, 'rb'))
                for img_path in image_paths
                if Path(img_path).exists()
            ]
            
            if not files:
                logger.error("No valid image files found")
                return None
            
            data = {'patient_id': patient_id}
            
            response = self.session.post(
                f'{self.base_url}/api/batch-predict',
                files=files,
                data=data
            )
            
            # Close all files
            for _, file in files:
                file.close()
            
            if response.status_code == 200:
                logger.info(f"✓ Batch prediction successful for {len(files)} images")
                return response.json()
            else:
                logger.error(f"✗ Batch prediction failed: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error during batch prediction: {str(e)}")
            return None
    
    def get_patient_history(self, patient_id: str) -> Optional[Dict]:
        """Get prediction history for patient"""
        try:
            response = self.session.get(
                f'{self.base_url}/api/history/{patient_id}'
            )
            
            if response.status_code == 200:
                logger.info(f"✓ Retrieved history for patient {patient_id}")
                return response.json()
            else:
                logger.error(f"✗ Failed to get history: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting history: {str(e)}")
            return None
    
    def get_stats(self) -> Optional[Dict]:
        """Get system statistics"""
        try:
            response = self.session.get(f'{self.base_url}/api/stats')
            
            if response.status_code == 200:
                logger.info("✓ Retrieved system statistics")
                return response.json()
            else:
                logger.error(f"✗ Failed to get stats: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            return None


# Example usage and testing
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    # Initialize client
    client = DiseaseDetectionClient('http://localhost:5000')
    
    # Test health check
    print("\n" + "="*50)
    print("HEALTH CHECK")
    print("="*50)
    if client.health_check():
        print("✓ API is healthy")
    else:
        print("✗ API is not responding")
        exit(1)
    
    # Test single prediction
    print("\n" + "="*50)
    print("SINGLE PREDICTION TEST")
    print("="*50)
    # Replace with actual image path
    result = client.predict_file('test_image.jpg', patient_id='patient_001')
    if result:
        print(json.dumps(result, indent=2, default=str))
    
    # Test batch prediction
    print("\n" + "="*50)
    print("BATCH PREDICTION TEST")
    print("="*50)
    # Replace with actual image paths
    batch_result = client.batch_predict(
        ['image1.jpg', 'image2.jpg', 'image3.jpg'],
        patient_id='patient_batch'
    )
    if batch_result:
        print(json.dumps(batch_result, indent=2, default=str))
    
    # Test history
    print("\n" + "="*50)
    print("PATIENT HISTORY TEST")
    print("="*50)
    history = client.get_patient_history('patient_001')
    if history:
        print(json.dumps(history, indent=2, default=str))
    
    # Test statistics
    print("\n" + "="*50)
    print("SYSTEM STATISTICS")
    print("="*50)
    stats = client.get_stats()
    if stats:
        print(json.dumps(stats, indent=2, default=str))