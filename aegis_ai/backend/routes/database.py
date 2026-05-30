"""
MongoDB Atlas Database Manager
Handles all database operations
FIXED: Proper connection pooling, error handling, document management
"""

from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError, ConnectionFailure
from bson import ObjectId
from datetime import datetime, timedelta
import logging
import os
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class MongoDBManager:
    """
    FIXED DATABASE MANAGER
    - Proper MongoDB Atlas connection
    - Connection pooling
    - Error handling and retry logic
    - Comprehensive CRUD operations
    """
    
    def __init__(self, connection_string=None):
        """
        Initialize MongoDB connection
        
        Args:
            connection_string: MongoDB Atlas connection string
                Format: mongodb+srv://username:password@cluster.mongodb.net/database?retryWrites=true&w=majority
        """
        self.connection_string = connection_string or os.getenv(
            'MONGODB_URI',
            'mongodb+srv://username:password@cluster.mongodb.net/disease_detection?retryWrites=true&w=majority'
        )
        self.database_name = os.getenv('DATABASE_NAME', 'disease_detection')
        
        self.client = None
        self.db = None
        self.predictions_collection = None
        self.batch_predictions_collection = None
        self.patients_collection = None
        
        self._connect()
    
    def _connect(self):
        """Establish MongoDB connection with error handling"""
        try:
            # Connection options for reliability
            self.client = MongoClient(
                self.connection_string,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=10000,
                retryWrites=True,
                maxPoolSize=50,
                minPoolSize=10
            )
            
            # Verify connection
            self.client.admin.command('ping')
            
            # Get database
            self.db = self.client[self.database_name]
            
            # Get collections
            self.predictions_collection = self.db['predictions']
            self.batch_predictions_collection = self.db['batch_predictions']
            self.patients_collection = self.db['patients']
            
            # Create indexes for better performance
            self._create_indexes()
            
            logger.info("✓ Successfully connected to MongoDB Atlas")
            
        except ServerSelectionTimeoutError as e:
            logger.error(f"✗ MongoDB connection timeout: {str(e)}")
            logger.error("Check your connection string and network access")
            raise
        except ConnectionFailure as e:
            logger.error(f"✗ MongoDB connection failed: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"✗ MongoDB connection error: {str(e)}")
            raise
    
    def _create_indexes(self):
        """Create database indexes for performance"""
        try:
            # Predictions collection indexes
            self.predictions_collection.create_index('patient_id')
            self.predictions_collection.create_index('timestamp')
            self.predictions_collection.create_index('disease')
            self.predictions_collection.create_index([('timestamp', -1)])
            
            # Batch predictions indexes
            self.batch_predictions_collection.create_index('patient_id')
            self.batch_predictions_collection.create_index('timestamp')
            
            # Patients collection indexes
            self.patients_collection.create_index('patient_id', unique=True)
            
            logger.info("✓ Database indexes created")
        except Exception as e:
            logger.warning(f"Index creation warning: {str(e)}")
    
    def is_connected(self) -> bool:
        """Check if database is connected"""
        try:
            if self.client:
                self.client.admin.command('ping')
                return True
        except Exception:
            pass
        return False
    
    def save_prediction(self, prediction_data: Dict[str, Any]) -> Optional[str]:
        """
        Save single prediction to database
        
        Args:
            prediction_data: Dictionary with prediction information
        
        Returns:
            Record ID if successful, None otherwise
        """
        try:
            if not self.is_connected():
                logger.error("Database not connected")
                return None
            
            # Ensure timestamp exists
            if 'timestamp' not in prediction_data:
                prediction_data['timestamp'] = datetime.now()
            
            # Insert document
            result = self.predictions_collection.insert_one(prediction_data)
            
            logger.info(f"✓ Prediction saved with ID: {result.inserted_id}")
            return result.inserted_id
            
        except Exception as e:
            logger.error(f"✗ Error saving prediction: {str(e)}")
            return None
    
    def save_batch_prediction(self, batch_data: Dict[str, Any]) -> Optional[str]:
        """
        Save batch predictions to database
        
        Args:
            batch_data: Dictionary with batch prediction information
        
        Returns:
            Batch record ID if successful, None otherwise
        """
        try:
            if not self.is_connected():
                logger.error("Database not connected")
                return None
            
            if 'timestamp' not in batch_data:
                batch_data['timestamp'] = datetime.now()
            
            result = self.batch_predictions_collection.insert_one(batch_data)
            logger.info(f"✓ Batch prediction saved with ID: {result.inserted_id}")
            return result.inserted_id
            
        except Exception as e:
            logger.error(f"✗ Error saving batch prediction: {str(e)}")
            return None
    
    def get_patient_history(self, patient_id: str, limit: int = 100) -> List[Dict]:
        """
        Get prediction history for a patient
        
        Args:
            patient_id: Patient identifier
            limit: Maximum number of records to return
        
        Returns:
            List of prediction records
        """
        try:
            if not self.is_connected():
                return []
            
            predictions = list(
                self.predictions_collection
                .find({'patient_id': patient_id})
                .sort('timestamp', -1)
                .limit(limit)
            )
            
            # Convert ObjectId to string for JSON serialization
            for pred in predictions:
                pred['_id'] = str(pred['_id'])
            
            logger.info(f"✓ Retrieved {len(predictions)} predictions for patient {patient_id}")
            return predictions
            
        except Exception as e:
            logger.error(f"✗ Error getting patient history: {str(e)}")
            return []
    
    def get_latest_prediction(self, patient_id: str) -> Optional[Dict]:
        """Get the latest prediction for a patient"""
        try:
            if not self.is_connected():
                return None
            
            prediction = self.predictions_collection.find_one(
                {'patient_id': patient_id},
                sort=[('timestamp', -1)]
            )
            
            if prediction:
                prediction['_id'] = str(prediction['_id'])
            
            return prediction
            
        except Exception as e:
            logger.error(f"✗ Error getting latest prediction: {str(e)}")
            return None
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get system statistics"""
        try:
            if not self.is_connected():
                return {}
            
            total_predictions = self.predictions_collection.count_documents({})
            total_batch_predictions = self.batch_predictions_collection.count_documents({})
            unique_patients = len(
                self.predictions_collection.distinct('patient_id')
            )
            
            # Get disease distribution
            disease_distribution = list(
                self.predictions_collection.aggregate([
                    {'$group': {
                        '_id': '$disease',
                        'count': {'$sum': 1}
                    }},
                    {'$sort': {'count': -1}}
                ])
            )
            
            # Get statistics by date (last 7 days)
            seven_days_ago = datetime.now() - timedelta(days=7)
            recent_predictions = self.predictions_collection.count_documents({
                'timestamp': {'$gte': seven_days_ago}
            })
            
            stats = {
                'total_predictions': total_predictions,
                'total_batch_predictions': total_batch_predictions,
                'unique_patients': unique_patients,
                'recent_predictions_7days': recent_predictions,
                'disease_distribution': disease_distribution,
                'database_status': 'connected',
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"✓ Statistics retrieved: {stats}")
            return stats
            
        except Exception as e:
            logger.error(f"✗ Error getting statistics: {str(e)}")
            return {'error': str(e)}
    
    def save_patient_info(self, patient_data: Dict[str, Any]) -> Optional[str]:
        """Save or update patient information"""
        try:
            if not self.is_connected():
                return None
            
            patient_id = patient_data.get('patient_id')
            if not patient_id:
                return None
            
            # Upsert patient document
            result = self.patients_collection.update_one(
                {'patient_id': patient_id},
                {'$set': patient_data},
                upsert=True
            )
            
            logger.info(f"✓ Patient info saved for {patient_id}")
            return patient_id
            
        except Exception as e:
            logger.error(f"✗ Error saving patient info: {str(e)}")
            return None
    
    def get_patient_info(self, patient_id: str) -> Optional[Dict]:
        """Get patient information"""
        try:
            if not self.is_connected():
                return None
            
            patient = self.patients_collection.find_one({'patient_id': patient_id})
            
            if patient:
                patient['_id'] = str(patient['_id'])
            
            return patient
            
        except Exception as e:
            logger.error(f"✗ Error getting patient info: {str(e)}")
            return None
    
    def delete_old_records(self, days: int = 90) -> int:
        """Delete predictions older than specified days"""
        try:
            if not self.is_connected():
                return 0
            
            cutoff_date = datetime.now() - timedelta(days=days)
            result = self.predictions_collection.delete_many({
                'timestamp': {'$lt': cutoff_date}
            })
            
            logger.info(f"✓ Deleted {result.deleted_count} old records")
            return result.deleted_count
            
        except Exception as e:
            logger.error(f"✗ Error deleting old records: {str(e)}")
            return 0
    
    def close(self):
        """Close database connection"""
        try:
            if self.client:
                self.client.close()
                logger.info("✓ Database connection closed")
        except Exception as e:
            logger.error(f"Error closing database: {str(e)}")

# Singleton pattern for Flask app
_db_instance = None

def get_db_instance(connection_string=None):
    """Get or create database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = MongoDBManager(connection_string)
    return _db_instance

# For testing
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    db = MongoDBManager()
    
    if db.is_connected():
        print("✓ Connected to MongoDB Atlas")
        print(db.get_statistics())
    else:
        print("✗ Connection failed")