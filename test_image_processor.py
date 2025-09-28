#!/usr/bin/env python3
"""
Test script for the improved image processor
This script helps validate the cube detection and color recognition capabilities
"""

import cv2
import numpy as np
import os
import logging
from image_processor import CubeImageProcessor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_cube_image():
    """Create a test cube face image for testing"""
    # Create a 300x300 image
    size = 300
    image = np.ones((size, size, 3), dtype=np.uint8) * 255  # White background
    
    # Define colors (BGR format for OpenCV)
    colors = {
        'W': (255, 255, 255),  # White
        'R': (0, 0, 255),      # Red
        'B': (255, 0, 0),      # Blue
        'O': (0, 165, 255),    # Orange
        'G': (0, 255, 0),      # Green
        'Y': (0, 255, 255)     # Yellow
    }
    
    # Create a 3x3 grid pattern
    test_pattern = [
        ['W', 'R', 'B'],
        ['O', 'G', 'Y'],
        ['W', 'R', 'B']
    ]
    
    cell_size = size // 3
    
    for row in range(3):
        for col in range(3):
            color = colors[test_pattern[row][col]]
            y1 = row * cell_size
            y2 = (row + 1) * cell_size
            x1 = col * cell_size
            x2 = (col + 1) * cell_size
            
            # Add some padding to make it look more like a real cube
            padding = 5
            cv2.rectangle(image, (x1 + padding, y1 + padding), 
                         (x2 - padding, y2 - padding), color, -1)
    
    # Add black borders to simulate cube edges
    for i in range(4):
        if i % 2 == 0:  # Horizontal lines
            y = (i // 2) * cell_size
            cv2.line(image, (0, y), (size, y), (0, 0, 0), 2)
        else:  # Vertical lines
            x = ((i - 1) // 2) * cell_size
            cv2.line(image, (x, 0), (x, size), (0, 0, 0), 2)
    
    return image, test_pattern

def test_image_processor():
    """Test the image processor with various scenarios"""
    processor = CubeImageProcessor()
    
    # Test 1: Create and test with a perfect cube image
    logger.info("Test 1: Perfect cube image")
    test_image, expected_pattern = create_test_cube_image()
    
    # Save test image
    test_image_path = "test_cube_face.jpg"
    cv2.imwrite(test_image_path, test_image)
    
    # Process the image
    result = processor.process_cube_face(test_image_path)
    
    logger.info(f"Expected pattern: {expected_pattern}")
    logger.info(f"Detected pattern: {result}")
    
    # Check accuracy
    if result == expected_pattern:
        logger.info("✅ Perfect match!")
    else:
        logger.warning("❌ Pattern mismatch")
        # Show differences
        for i in range(3):
            for j in range(3):
                if result[i][j] != expected_pattern[i][j]:
                    logger.warning(f"  Position ({i},{j}): expected {expected_pattern[i][j]}, got {result[i][j]}")
    
    # Test 2: Test with rotated/perspective image
    logger.info("\nTest 2: Rotated cube image")
    rotated_image = cv2.warpAffine(test_image, 
                                  cv2.getRotationMatrix2D((150, 150), 15, 1), 
                                  (300, 300))
    
    rotated_path = "test_cube_rotated.jpg"
    cv2.imwrite(rotated_path, rotated_image)
    
    result_rotated = processor.process_cube_face(rotated_path)
    logger.info(f"Rotated image result: {result_rotated}")
    
    # Test 3: Test with noisy image
    logger.info("\nTest 3: Noisy cube image")
    noisy_image = test_image.copy()
    noise = np.random.randint(0, 50, test_image.shape, dtype=np.uint8)
    noisy_image = cv2.add(test_image, noise)
    
    noisy_path = "test_cube_noisy.jpg"
    cv2.imwrite(noisy_path, noisy_image)
    
    result_noisy = processor.process_cube_face(noisy_path)
    logger.info(f"Noisy image result: {result_noisy}")
    
    # Clean up test files
    for path in [test_image_path, rotated_path, noisy_path]:
        if os.path.exists(path):
            os.remove(path)
    
    logger.info("\nTest completed!")

def test_color_classification():
    """Test the color classification system"""
    processor = CubeImageProcessor()
    
    logger.info("Testing color classification...")
    
    # Test colors in HSV
    test_colors_hsv = [
        ([0, 0, 240], 'W'),      # White
        ([25, 200, 240], 'Y'),   # Yellow
        ([5, 200, 200], 'R'),    # Red
        ([15, 200, 200], 'O'),   # Orange
        ([60, 200, 200], 'G'),   # Green
        ([115, 200, 200], 'B')   # Blue
    ]
    
    for hsv_color, expected in test_colors_hsv:
        result = processor._classify_color(np.array(hsv_color))
        status = "✅" if result == expected else "❌"
        logger.info(f"{status} HSV {hsv_color} -> {result} (expected {expected})")

if __name__ == "__main__":
    logger.info("Starting image processor tests...")
    
    # Test color classification
    test_color_classification()
    
    # Test full image processing
    test_image_processor()
    
    logger.info("All tests completed!")
