import requests
import json
import os

def test_compare():
    url = "http://127.0.0.1:8000/compare"
    
    v1_path = "tests/assets/v1.pdf"
    v2_path = "tests/assets/v2.pdf"
    
    if not os.path.exists(v1_path) or not os.path.exists(v2_path):
        print("Test assets missing!")
        return

    with open(v1_path, "rb") as f1, open(v2_path, "rb") as f2:
        files = {
            "file1": (os.path.basename(v1_path), f1, "application/pdf"),
            "file2": (os.path.basename(v2_path), f2, "application/pdf")
        }
        
        print(f"Sending request to {url}...")
        response = requests.post(url, files=files)
        
    if response.status_code == 200:
        print("Success!")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"Error {response.status_code}: {response.text}")

if __name__ == "__main__":
    # Wait a bit for server to start if needed
    import time
    time.sleep(2)
    test_compare()
