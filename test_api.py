import requests
import base64
import os

def test_conversion():
    url = "http://localhost:8000/convert"
    
    # Create a dummy image file for testing
    from PIL import Image
    img = Image.new('RGB', (100, 100), color = 'red')
    img_path = "test_image.png"
    img.save(img_path)
    
    try:
        with open(img_path, "rb") as f:
            files = {"file": (img_path, f, "image/png")}
            data = {"target_format": "pdf"}
            
            print(f"Sending request to {url}...")
            response = requests.post(url, files=files, data=data)
            
            if response.status_code == 200:
                print("Success!")
                json_resp = response.json()
                print(f"Status: {json_resp.get('status')}")
                b64_data = json_resp.get("base64_data")
                if b64_data:
                    print(f"Received {len(b64_data)} bytes of base64 data.")
                    # Decode to verify it's a PDF
                    pdf_data = base64.b64decode(b64_data)
                    with open("output_test.pdf", "wb") as pdf_file:
                        pdf_file.write(pdf_data)
                    print("Saved output_test.pdf")
                else:
                    print("No base64 data received.")
            else:
                print(f"Failed: {response.status_code}")
                print(response.text)
                
    finally:
        # Cleanup
        if os.path.exists(img_path):
            os.remove(img_path)

if __name__ == "__main__":
    test_conversion()
