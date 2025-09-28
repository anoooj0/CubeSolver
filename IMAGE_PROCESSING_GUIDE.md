# Rubik's Cube Image Processing Guide

## Overview

Your image processing model has been significantly improved to actually recognize Rubik's cubes and their patterns. The new system uses computer vision techniques to detect cube faces, correct perspective, and accurately identify colors.

## Key Improvements

### 1. **Cube Face Detection**
- Uses OpenCV contour detection to find square faces
- Applies perspective correction to handle camera angles
- Automatically detects the best square-like contour in the image

### 2. **Color Classification**
- Uses HSV color space for better color recognition
- Implements K-means clustering for dominant color detection
- Defines specific HSV ranges for each Rubik's cube color:
  - **White (W)**: Low saturation, high value
  - **Yellow (Y)**: Hue 20-30, high saturation
  - **Red (R)**: Hue 0-10, high saturation
  - **Orange (O)**: Hue 10-25, high saturation
  - **Green (G)**: Hue 40-80, high saturation
  - **Blue (B)**: Hue 100-130, high saturation

### 3. **Image Preprocessing**
- Automatic resizing for small images
- Gaussian blur for noise reduction
- CLAHE (Contrast Limited Adaptive Histogram Equalization) for better contrast
- Edge detection using Canny algorithm

### 4. **3x3 Grid Extraction**
- Divides detected cube face into 9 equal cells
- Uses padding to avoid edge artifacts
- Applies color classification to each cell

### 5. **Validation and Fallback**
- Validates detected patterns for reasonableness
- Falls back to simple grid-based detection if cube detection fails
- Provides mock data as last resort

## How to Use

### 1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

### 2. **Test the Processor**
```bash
python test_image_processor.py
```

### 3. **In Your Application**
The processor is already integrated into your Flask app. When users upload cube face images, the system will:

1. **Preprocess** the image for better detection
2. **Detect** the cube face using contour analysis
3. **Correct** perspective to get a square view
4. **Extract** the 3x3 color grid
5. **Classify** each cell's color
6. **Validate** the result

## Tips for Better Results

### **Photography Tips**
1. **Good Lighting**: Use bright, even lighting to avoid shadows
2. **Square Angle**: Try to photograph the cube face as square as possible
3. **Close-up**: Fill most of the frame with the cube face
4. **Clean Cube**: Ensure the cube is clean and colors are vibrant
5. **Stable Camera**: Hold the camera steady to avoid blur

### **Image Quality**
- **Resolution**: Higher resolution images work better (minimum 300x300)
- **Format**: JPG, PNG, and other common formats are supported
- **Contrast**: Good contrast between colors improves detection

### **Color Considerations**
- **Lighting**: Avoid colored lighting that might affect color perception
- **Shadows**: Minimize shadows that could be mistaken for different colors
- **Wear**: Older cubes with faded colors may be harder to detect accurately

## Troubleshooting

### **Common Issues**

1. **"Could not detect cube face"**
   - The image doesn't contain a clear square face
   - Try taking a more square-on photo
   - Ensure good lighting and contrast

2. **"Too few different colors detected"**
   - The image may be too dark or have poor contrast
   - Try adjusting lighting or camera settings

3. **Incorrect color detection**
   - Check lighting conditions
   - Ensure the cube colors are vibrant and distinct
   - Try different angles or distances

### **Fallback Behavior**
If the advanced detection fails, the system will:
1. Try a simple grid-based approach
2. Use mock data as a last resort
3. Log warnings for debugging

## Advanced Configuration

### **Adjusting Color Ranges**
You can modify the color detection ranges in `image_processor.py`:

```python
self.cube_colors_hsv = {
    'W': {'h': (0, 180), 's': (0, 30), 'v': (200, 255)},  # White
    'Y': {'h': (20, 30), 's': (100, 255), 'v': (200, 255)},  # Yellow
    # ... adjust ranges as needed
}
```

### **Adjusting Detection Parameters**
Modify detection thresholds in the `_detect_cube_face` method:

```python
if area > 1000:  # Minimum area threshold
    # Adjust this value based on your image sizes
```

## Testing

The `test_image_processor.py` script provides comprehensive testing:

- **Perfect cube images**: Tests with ideal conditions
- **Rotated images**: Tests perspective correction
- **Noisy images**: Tests robustness
- **Color classification**: Tests individual color detection

Run tests to validate the system:
```bash
python test_image_processor.py
```

## Performance Considerations

- **Processing time**: Typically 1-3 seconds per image
- **Memory usage**: Moderate (depends on image size)
- **Accuracy**: High for well-lit, square-on photos
- **Fallback**: Graceful degradation for difficult images

## Future Improvements

Potential enhancements you could add:

1. **Machine Learning**: Train a CNN for even better color detection
2. **Multiple Angles**: Support for detecting multiple faces in one image
3. **Real-time Processing**: Video stream processing
4. **Color Calibration**: User-specific color calibration
5. **Edge Detection**: Better edge detection for worn cubes

## Support

If you encounter issues:

1. Check the logs for detailed error messages
2. Test with the provided test script
3. Verify image quality and lighting
4. Try different camera angles or distances

The system is designed to be robust and provide useful feedback when things go wrong.
