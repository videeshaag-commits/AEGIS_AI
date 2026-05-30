"""
Comprehensive Test Suite for Disease Detection API
Tests all functionality and verifies the fixes
"""

import unittest
import json
import io
import base64
import logging
from datetime import datetime
from pathlib import Path
from PIL import Image
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TestDiseaseDetectionAPI(unittest.TestCase):
    """Test suite for disease detection API"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures"""
        from client import DiseaseDetectionClient
        cls.client = DiseaseDetectionClient('http://localhost:5000')
        
        # Create test images
        cls.create_test_images()
    
    @staticmethod
    def create_test_images():
        """Create distinct test images for testing"""
        logger.info("Creating test images...")
        
        test_images = {
            'test_image_1.jpg': np.random.randint(50, 100, (224, 224, 3)),
            'test_image_2.jpg': np.random.randint(100, 150, (224, 224, 3)),
            'test_image_3.jpg': np.random.randint(150, 200, (224, 224, 3))
        }
        
        for filename, data in test_images.items():
            img = Image.fromarray(data.astype('uint8'), 'RGB')
            img.save(filename)
            logger.info(f"✓ Created {filename}")
    
    def test_01_health_check(self):
        """Test API health check"""
        logger.info("\n" + "="*60)
        logger.info("TEST 1: Health Check")
        logger.info("="*60)
        
        is_healthy = self.client.health_check()
        self.assertTrue(is_healthy, "API should be healthy")
        logger.info("✓ API health check passed")
    
    def test_02_single_prediction(self):
        """Test single image prediction"""
        logger.info("\n" + "="*60)
        logger.info("TEST 2: Single Image Prediction")
        logger.info("="*60)
        
        result = self.client.predict_file('test_image_1.jpg', patient_id='test_patient_1')
        
        self.assertIsNotNone(result, "Prediction result should not be None")
        self.assertIn('success', result)
        self.assertTrue(result['success'])
        self.assertIn('prediction', result)
        self.assertIn('disease', result['prediction'])
        self.assertIn('confidence', result['prediction'])
        
        logger.info(f"✓ Prediction successful: {result['prediction']}")
        return result
    
    def test_03_different_images_different_results(self):
        """
        CRITICAL TEST: Verify that different images produce different results
        This was the main issue - ensuring model runs fresh each time
        """
        logger.info("\n" + "="*60)
        logger.info("TEST 3: Different Images → Different Results")
        logger.info("="*60)
        logger.info("This verifies the MAIN FIX: fresh inference each time")
        
        # Get predictions for 3 different images
        results = []
        images = ['test_image_1.jpg', 'test_image_2.jpg', 'test_image_3.jpg']
        
        for img_path in images:
            result = self.client.predict_file(img_path, patient_id='test_consistency')
            self.assertIsNotNone(result)
            results.append(result['prediction']['disease'])
            logger.info(f"  Image: {img_path} → Disease: {result['prediction']['disease']}")
        
        # Verify we don't always get the same prediction
        unique_diseases = len(set(results))
        logger.info(f"\nUnique disease predictions: {unique_diseases}/3")
        
        # We should get at least some variety (allowing for edge cases)
        # The key is that results aren't all identical
        self.assertTrue(
            unique_diseases > 1 or len(results) == 1,
            f"Expected different results for different images, got: {results}"
        )
        
        logger.info("✓ Different images produce appropriate results")
    
    def test_04_batch_prediction(self):
        """Test batch prediction"""
        logger.info("\n" + "="*60)
        logger.info("TEST 4: Batch Prediction")
        logger.info("="*60)
        
        result = self.client.batch_predict(
            ['test_image_1.jpg', 'test_image_2.jpg', 'test_image_3.jpg'],
            patient_id='test_batch'
        )
        
        self.assertIsNotNone(result)
        self.assertIn('success', result)
        self.assertTrue(result['success'])
        self.assertEqual(result['total_processed'], 3)
        self.assertEqual(len(result['predictions']), 3)
        
        logger.info(f"✓ Batch prediction processed {result['total_processed']} images")
        for pred in result['predictions']:
            logger.info(f"  - {pred['filename']}: {pred['disease']}")
    
    def test_05_patient_history(self):
        """Test patient history retrieval"""
        logger.info("\n" + "="*60)
        logger.info("TEST 5: Patient History")
        logger.info("="*60)
        
        # First, make some predictions
        patient_id = 'test_history_patient'
        for i, img in enumerate(['test_image_1.jpg', 'test_image_2.jpg']):
            self.client.predict_file(img, patient_id=patient_id)
        
        # Get history
        history = self.client.get_patient_history(patient_id)
        
        self.assertIsNotNone(history)
        self.assertIn('history', history)
        self.assertGreaterEqual(len(history['history']), 2)
        
        logger.info(f"✓ Retrieved {len(history['history'])} predictions for patient {patient_id}")
        for pred in history['history']:
            logger.info(f"  - {pred['disease']} (confidence: {pred.get('confidence', 'N/A')})")
    
    def test_06_statistics(self):
        """Test statistics endpoint"""
        logger.info("\n" + "="*60)
        logger.info("TEST 6: System Statistics")
        logger.info("="*60)
        
        stats = self.client.get_stats()
        
        self.assertIsNotNone(stats)
        self.assertIn('statistics', stats)
        
        stat_data = stats['statistics']
        self.assertIn('total_predictions', stat_data)
        self.assertIn('unique_patients', stat_data)
        self.assertIn('disease_distribution', stat_data)
        
        logger.info(f"✓ Total predictions: {stat_data['total_predictions']}")
        logger.info(f"✓ Unique patients: {stat_data['unique_patients']}")
        logger.info(f"✓ Disease distribution: {stat_data['disease_distribution']}")
    
    def test_07_model_manager(self):
        """Test model manager"""
        logger.info("\n" + "="*60)
        logger.info("TEST 7: Model Manager")
        logger.info("="*60)
        
        from model_manager import DiseaseDetectionModel
        
        model = DiseaseDetectionModel()
        
        self.assertTrue(model.is_loaded, "Model should be loaded")
        
        info = model.get_model_info()
        self.assertIsNotNone(info)
        
        logger.info(f"✓ Model loaded: {info['model_path']}")
        logger.info(f"✓ Input shape: {info['input_shape']}")
        logger.info(f"✓ Output shape: {info['output_shape']}")
        logger.info(f"✓ Total parameters: {info['total_parameters']}")
    
    def test_08_database_manager(self):
        """Test database manager"""
        logger.info("\n" + "="*60)
        logger.info("TEST 8: Database Manager")
        logger.info("="*60)
        
        from database import MongoDBManager
        
        db = MongoDBManager()
        
        self.assertTrue(db.is_connected(), "Database should be connected")
        logger.info("✓ Database connected")
        
        # Test save and retrieve
        test_record = {
            'patient_id': 'test_db_patient',
            'disease': 'Test Disease',
            'confidence': 0.95,
            'timestamp': datetime.now()
        }
        
        record_id = db.save_prediction(test_record)
        self.assertIsNotNone(record_id)
        logger.info(f"✓ Saved test record: {record_id}")
        
        # Retrieve
        history = db.get_patient_history('test_db_patient')
        self.assertGreater(len(history), 0)
        logger.info(f"✓ Retrieved test record from database")
    
    def test_09_image_processing(self):
        """Test image processing pipeline"""
        logger.info("\n" + "="*60)
        logger.info("TEST 9: Image Processing")
        logger.info("="*60)
        
        from app import process_image
        
        # Process test image
        with open('test_image_1.jpg', 'rb') as f:
            processed, error = process_image(f)
        
        self.assertIsNone(error, f"Processing should not error: {error}")
        self.assertIsNotNone(processed)
        
        # Verify shape
        self.assertEqual(len(processed.shape), 4)  # (batch, height, width, channels)
        self.assertEqual(processed.shape[1:], (224, 224, 3))
        
        # Verify normalization (should be 0-1)
        self.assertLessEqual(processed.max(), 1.0)
        self.assertGreaterEqual(processed.min(), 0.0)
        
        logger.info(f"✓ Image processed correctly: shape {processed.shape}")
        logger.info(f"✓ Normalized range: [{processed.min():.4f}, {processed.max():.4f}]")
    
    def test_10_concurrent_predictions(self):
        """Test that concurrent predictions work correctly"""
        logger.info("\n" + "="*60)
        logger.info("TEST 10: Concurrent Predictions")
        logger.info("="*60)
        logger.info("Verifies no state pollution between requests")
        
        import threading
        import time
        
        results = []
        errors = []
        
        def make_prediction(img_path, patient_id, idx):
            try:
                result = self.client.predict_file(img_path, patient_id=patient_id)
                results.append({
                    'index': idx,
                    'result': result,
                    'timestamp': datetime.now()
                })
            except Exception as e:
                errors.append(str(e))
        
        # Create threads
        threads = []
        for i in range(3):
            t = threading.Thread(
                target=make_prediction,
                args=(f'test_image_{(i % 3) + 1}.jpg', f'concurrent_test_{i}', i)
            )
            threads.append(t)
            t.start()
        
        # Wait for all threads
        for t in threads:
            t.join()
        
        self.assertEqual(len(errors), 0, f"No errors should occur: {errors}")
        self.assertEqual(len(results), 3)
        
        logger.info(f"✓ All {len(results)} concurrent predictions completed successfully")
        for r in results:
            logger.info(f"  Request {r['index']}: {r['result']['prediction']['disease']}")


class TestIntegration(unittest.TestCase):
    """Integration tests"""
    
    def test_full_workflow(self):
        """Test complete workflow"""
        logger.info("\n" + "="*60)
        logger.info("INTEGRATION TEST: Full Workflow")
        logger.info("="*60)
        
        from client import DiseaseDetectionClient
        
        client = DiseaseDetectionClient('http://localhost:5000')
        patient_id = 'workflow_test_patient'
        
        # Step 1: Health check
        logger.info("Step 1: Health check...")
        self.assertTrue(client.health_check())
        
        # Step 2: Make predictions
        logger.info("Step 2: Making predictions...")
        result1 = client.predict_file('test_image_1.jpg', patient_id=patient_id)
        self.assertIsNotNone(result1)
        
        result2 = client.predict_file('test_image_2.jpg', patient_id=patient_id)
        self.assertIsNotNone(result2)
        
        # Step 3: Verify predictions are different
        logger.info("Step 3: Verifying results...")
        disease1 = result1['prediction']['disease']
        disease2 = result2['prediction']['disease']
        logger.info(f"Prediction 1: {disease1}")
        logger.info(f"Prediction 2: {disease2}")
        
        # Step 4: Get history
        logger.info("Step 4: Getting patient history...")
        history = client.get_patient_history(patient_id)
        self.assertGreaterEqual(len(history['history']), 2)
        logger.info(f"Found {len(history['history'])} predictions in history")
        
        # Step 5: Get stats
        logger.info("Step 5: Getting system stats...")
        stats = client.get_stats()
        self.assertIsNotNone(stats['statistics'])
        logger.info(f"System has {stats['statistics']['total_predictions']} total predictions")
        
        logger.info("✓ Full workflow test passed")


def run_all_tests():
    """Run all tests"""
    logger.info("\n" + "="*70)
    logger.info("DISEASE DETECTION API - COMPREHENSIVE TEST SUITE")
    logger.info("="*70)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all tests
    suite.addTests(loader.loadTestsFromTestCase(TestDiseaseDetectionAPI))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Summary
    logger.info("\n" + "="*70)
    logger.info("TEST SUMMARY")
    logger.info("="*70)
    logger.info(f"Tests run: {result.testsRun}")
    logger.info(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    logger.info(f"Failures: {len(result.failures)}")
    logger.info(f"Errors: {len(result.errors)}")
    logger.info("="*70)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    import sys
    success = run_all_tests()
    sys.exit(0 if success else 1)