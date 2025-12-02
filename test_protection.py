# test_identity_protection.py
import face_recognition
import numpy as np
import os
import sys

def test_identity_cloaking(original_path, protected_path):
    """Test if protected image has different face embeddings"""
    
    # Expand home directory paths
    original_path = os.path.expanduser(original_path)
    protected_path = os.path.expanduser(protected_path)
    
    # Load both images
    original = face_recognition.load_image_file(original_path)
    protected = face_recognition.load_image_file(protected_path)
    
    # Extract face encodings (128-dimensional identity vectors)
    orig_encoding = face_recognition.face_encodings(original)[0]
    prot_encoding = face_recognition.face_encodings(protected)[0]
    
    # Calculate distance between identities
    # 0.0 = identical, >0.6 = different people
    distance = face_recognition.face_distance([orig_encoding], prot_encoding)[0]
    
    print(f"Identity Distance: {distance:.4f}")
    print(f"Threshold: 0.6 (>0.6 = different identity)")
    
    if distance > 0.6:
        print("✅ SUCCESS: AI sees different identity!")
        print("   Deepfake models would learn wrong features")
    elif distance > 0.4:
        print("⚠️  PARTIAL: Some identity shift detected")
        print("   May provide some protection")
    else:
        print("❌ FAILED: AI still sees same identity")
        print("   No protection against deepfakes")
    
    # Visual quality
    import cv2
    orig_img = cv2.imread(original_path)
    prot_img = cv2.imread(protected_path)
    psnr = cv2.PSNR(orig_img, prot_img)
    
    print(f"\nVisual Quality: {psnr:.2f} dB")
    if psnr > 40:
        print("✅ Imperceptible to humans")
    
    return distance

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python test_protection.py <original_image> <protected_image>")
        sys.exit(1)
    
    original_path = sys.argv[1]
    protected_path = sys.argv[2]
    test_identity_cloaking(original_path, protected_path)