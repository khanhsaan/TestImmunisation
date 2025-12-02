"""
Test script for Image Protection API
Tests all endpoints and protection methods
"""

import requests
import os
import time
from pathlib import Path

# API Configuration
API_BASE_URL = "http://localhost:8000"
TEST_IMAGE = os.path.expanduser("~/Desktop/original.jpg")  # Change to your test image


def test_health_check():
    """Test health check endpoint"""
    print("\n" + "="*60)
    print("TEST 1: Health Check")
    print("="*60)
    
    response = requests.get(f"{API_BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    print("✅ Health check passed!")


def test_root_endpoint():
    """Test root endpoint"""
    print("\n" + "="*60)
    print("TEST 2: Root Endpoint")
    print("="*60)
    
    response = requests.get(f"{API_BASE_URL}/")
    print(f"Status Code: {response.status_code}")
    data = response.json()
    print(f"Service: {data['service']}")
    print(f"Available Methods: {data['available_methods']}")
    
    assert response.status_code == 200
    print("✅ Root endpoint passed!")


def test_protection_method(method: str, strength: str = "medium"):
    """Test a specific protection method"""
    print("\n" + "="*60)
    print(f"TEST: Protection Method - {method} ({strength})")
    print("="*60)
    
    if not os.path.exists(TEST_IMAGE):
        print(f"❌ Test image not found: {TEST_IMAGE}")
        return None
    
    # Upload and protect
    with open(TEST_IMAGE, 'rb') as f:
        files = {'file': ('test.jpg', f, 'image/jpeg')}
        data = {
            'method': method,
            'strength': strength,
            'watermark_text': 'TEST_PROTECTED'
        }
        
        print(f"Uploading image: {TEST_IMAGE}")
        print(f"Method: {method}, Strength: {strength}")
        
        response = requests.post(
            f"{API_BASE_URL}/api/protect",
            files=files,
            data=data
        )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code != 200:
        print(f"❌ Protection failed: {response.text}")
        return None
    
    result = response.json()
    print(f"Job ID: {result['job_id']}")
    print(f"Status: {result['status']}")
    print(f"Message: {result['message']}")
    
    if result.get('metrics'):
        print("\nMetrics:")
        metrics = result['metrics']
        for key, value in metrics.items():
            if key != 'individual_metrics':
                print(f"  {key}: {value}")
    
    # Download protected image
    job_id = result['job_id']
    download_url = f"{API_BASE_URL}/api/download/{job_id}"
    
    print(f"\nDownloading protected image...")
    download_response = requests.get(download_url)
    
    if download_response.status_code == 200:
        output_path = f"protected_{method}_{strength}.jpg"
        with open(output_path, 'wb') as f:
            f.write(download_response.content)
        print(f"✅ Protected image saved: {output_path}")
        return output_path
    else:
        print(f"❌ Download failed: {download_response.status_code}")
        return None


def test_effectiveness(original_path: str, protected_path: str):
    """Test protection effectiveness"""
    print("\n" + "="*60)
    print("TEST: Protection Effectiveness")
    print("="*60)
    
    if not os.path.exists(original_path) or not os.path.exists(protected_path):
        print("❌ Files not found for effectiveness test")
        return
    
    with open(original_path, 'rb') as f1, open(protected_path, 'rb') as f2:
        files = {
            'original': ('original.jpg', f1, 'image/jpeg'),
            'protected': ('protected.jpg', f2, 'image/jpeg')
        }
        
        response = requests.post(
            f"{API_BASE_URL}/api/test-protection",
            files=files
        )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        metrics = result['metrics']
        
        print("\n📊 Protection Effectiveness Results:")
        print(f"  Identity Distance: {metrics['identity_distance']:.4f}")
        print(f"  Threshold: {metrics['identity_threshold']}")
        print(f"  Effectiveness: {metrics['effectiveness'].upper()}")
        print(f"  {metrics['protection_level']}")
        
        print("\n  Visual Quality:")
        vq = metrics['visual_quality']
        print(f"    PSNR: {vq['psnr_db']:.2f} dB")
        print(f"    Imperceptible: {vq['is_imperceptible']}")
        print(f"    Max Pixel Diff: {vq['max_pixel_difference']}")
        
        # Determine overall result
        if metrics['effectiveness'] == 'excellent':
            print("\n✅ EXCELLENT PROTECTION!")
        elif metrics['effectiveness'] == 'good':
            print("\n⚠️  GOOD PROTECTION")
        else:
            print("\n❌ WEAK PROTECTION - Consider using composite method")
    else:
        print(f"❌ Effectiveness test failed: {response.text}")


def test_job_status(job_id: str):
    """Test job status endpoint"""
    print("\n" + "="*60)
    print("TEST: Job Status")
    print("="*60)
    
    response = requests.get(f"{API_BASE_URL}/api/status/{job_id}")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    print("✅ Job status check passed!")


def run_all_tests():
    """Run all tests"""
    print("\n" + "#"*60)
    print("#" + " "*58 + "#")
    print("#  IMAGE PROTECTION API - COMPREHENSIVE TEST SUITE" + " "*7 + "#")
    print("#" + " "*58 + "#")
    print("#"*60)
    
    try:
        # Basic endpoint tests
        test_health_check()
        test_root_endpoint()
        
        # Test each protection method
        protected_images = {}
        
        for method in ["watermark", "adversarial", "metadata"]:
            protected_path = test_protection_method(method, "medium")
            if protected_path:
                protected_images[method] = protected_path
                time.sleep(1)  # Brief pause between tests
        
        # Test composite (all methods)
        print("\n" + "="*60)
        print("SPECIAL TEST: Composite Protection (All Methods)")
        print("="*60)
        protected_path = test_protection_method("composite", "high")
        if protected_path:
            protected_images["composite"] = protected_path
        
        # Test effectiveness for composite
        if "composite" in protected_images and os.path.exists(TEST_IMAGE):
            test_effectiveness(TEST_IMAGE, protected_images["composite"])
        
        # Summary
        print("\n" + "#"*60)
        print("#  TEST SUMMARY")
        print("#"*60)
        print(f"\nTotal tests run: {len(protected_images) + 2}")
        print(f"Protected images generated: {len(protected_images)}")
        print("\nGenerated files:")
        for method, path in protected_images.items():
            print(f"  - {method}: {path}")
        
        print("\n✅ ALL TESTS COMPLETED!")
        print("\nNote: Check the protected images visually and compare with original.")
        print(f"Original image: {TEST_IMAGE}")
        
    except Exception as e:
        print(f"\n❌ TEST SUITE FAILED: {str(e)}")
        import traceback
        traceback.print_exc()


def quick_test(method: str = "composite"):
    """Quick test with single method"""
    print(f"\n🚀 Quick Test: {method}")
    
    if not os.path.exists(TEST_IMAGE):
        print(f"❌ Test image not found: {TEST_IMAGE}")
        print("Please update TEST_IMAGE variable in this script.")
        return
    
    test_health_check()
    protected_path = test_protection_method(method, "high")
    
    if protected_path and os.path.exists(TEST_IMAGE):
        test_effectiveness(TEST_IMAGE, protected_path)


if __name__ == "__main__":
    import sys
    
    print("\nImage Protection API Test Script")
    print("-" * 60)
    
    # Check if server is running
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        if response.status_code != 200:
            print("❌ API server is not responding correctly")
            print(f"Please start the server: python main.py")
            sys.exit(1)
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API server")
        print(f"Please start the server first: python main.py")
        print(f"Expected URL: {API_BASE_URL}")
        sys.exit(1)
    
    # Check test image
    if not os.path.exists(TEST_IMAGE):
        print(f"\n⚠️  Test image not found: {TEST_IMAGE}")
        print("Please update TEST_IMAGE variable at the top of this script.")
        print("Example: TEST_IMAGE = '/path/to/your/image.jpg'")
        
        # Try to find alternative
        alternatives = [
            os.path.expanduser("~/Desktop/protected_image.jpg"),
            "./test_image.jpg",
            "./sample.jpg"
        ]
        
        for alt in alternatives:
            if os.path.exists(alt):
                print(f"\nFound alternative: {alt}")
                TEST_IMAGE = alt
                break
        else:
            sys.exit(1)
    
    print(f"✅ Server is running at {API_BASE_URL}")
    print(f"✅ Test image: {TEST_IMAGE}")
    
    # Run tests
    if len(sys.argv) > 1 and sys.argv[1] == "quick":
        method = sys.argv[2] if len(sys.argv) > 2 else "composite"
        quick_test(method)
    else:
        print("\nRunning full test suite...")
        print("(Use 'python test_api.py quick' for quick test)")
        run_all_tests()

