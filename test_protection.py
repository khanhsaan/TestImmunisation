# test_protection.py
import cv2
import face_recognition
import numpy as np
from deepface import DeepFace
import sys

def test_face_detection(image_path):
    """Test with multiple face detection models"""
    print(f"\n{'='*50}")
    print(f"Testing: {image_path}")
    print(f"{'='*50}\n")
    
    # Load image
    img = face_recognition.load_image_file(image_path)
    
    # Test 1: face_recognition library (HOG + dlib)
    print("1. Face Recognition Library (dlib):")
    faces_hog = face_recognition.face_locations(img, model="hog")
    faces_cnn = face_recognition.face_locations(img, model="cnn")
    print(f"   - HOG detected: {len(faces_hog)} face(s)")
    print(f"   - CNN detected: {len(faces_cnn)} face(s)")
    
    # Test 2: Face encodings (128-dimensional face embeddings)
    encodings = face_recognition.face_encodings(img)
    print(f"   - Face encodings extracted: {len(encodings)}")
    
    # Test 3: OpenCV Haar Cascade
    print("\n2. OpenCV Haar Cascade:")
    gray = cv2.cvtColor(cv2.imread(image_path), cv2.COLOR_BGR2GRAY)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    faces_haar = face_cascade.detectMultiScale(gray, 1.1, 4)
    print(f"   - Detected: {len(faces_haar)} face(s)")
    
    # Test 4: DeepFace (multiple backends)
    print("\n3. DeepFace Analysis:")
    try:
        faces = DeepFace.extract_faces(image_path, detector_backend='opencv')
        print(f"   - OpenCV backend: {len(faces)} face(s)")
    except Exception as e:
        print(f"   - OpenCV backend: Failed ({str(e)[:50]})")
    
    try:
        faces = DeepFace.extract_faces(image_path, detector_backend='retinaface')
        print(f"   - RetinaFace backend: {len(faces)} face(s)")
    except Exception as e:
        print(f"   - RetinaFace backend: Failed ({str(e)[:50]})")
    
    # Test 5: Facial attributes
    print("\n4. Facial Attribute Analysis:")
    try:
        analysis = DeepFace.analyze(image_path, actions=['age', 'gender', 'emotion'], enforce_detection=False)
        if isinstance(analysis, list):
            analysis = analysis[0]
        print(f"   - Age: {analysis.get('age', 'N/A')}")
        print(f"   - Gender: {analysis.get('dominant_gender', 'N/A')}")
        print(f"   - Emotion: {analysis.get('dominant_emotion', 'N/A')}")
    except Exception as e:
        print(f"   - Failed: {str(e)[:50]}")

def compare_images(original_path, protected_path):
    """Compare detection results between original and protected"""
    print("\n" + "="*50)
    print("COMPARISON TEST")
    print("="*50)
    
    test_face_detection(original_path)
    test_face_detection(protected_path)
    
    # Visual similarity
    original = cv2.imread(original_path)
    protected = cv2.imread(protected_path)
    
    # Calculate PSNR (Peak Signal-to-Noise Ratio)
    # Higher = more similar (>40 is nearly identical to human eye)
    psnr = cv2.PSNR(original, protected)
    print(f"\n5. Visual Quality Metrics:")
    print(f"   - PSNR: {psnr:.2f} dB (>40 = imperceptible)")
    
    # Calculate difference
    diff = cv2.absdiff(original, protected)
    print(f"   - Max pixel difference: {np.max(diff)}")
    print(f"   - Mean pixel difference: {np.mean(diff):.2f}")

if __name__ == "__main__":
    if len(sys.argv) == 3:
        compare_images(sys.argv[1], sys.argv[2])
    elif len(sys.argv) == 2:
        test_face_detection(sys.argv[1])
    else:
        print("Usage:")
        print("  Test single image: python test_protection.py <image>")
        print("  Compare two images: python test_protection.py <original> <protected>")