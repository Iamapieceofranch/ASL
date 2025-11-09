"""
Quick script to pre-download all ASL number images
"""
import requests
import os
from PIL import Image
from io import BytesIO

# Create directory
os.makedirs("assets/asl_numbers", exist_ok=True)

# Download numbers 0-10
for num in range(11):
    sign = str(num)
    local_path = f"assets/asl_numbers/{sign}.png"
    
    # Skip if already exists
    if os.path.exists(local_path):
        print(f"✓ {sign} already exists")
        continue
    
    # Determine URL
    if sign == "0":
        # Zero uses letter O
        url = "https://www.lifeprint.com/asl101/fingerspelling/images/o.gif"
    else:
        # 1-10 use number01.jpg format
        padded_num = sign.zfill(2)
        url = f"https://www.lifeprint.com/asl101/signjpegs/numbers/number{padded_num}.jpg"
    
    # Download
    try:
        print(f"Downloading {sign} from {url}...")
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            img = Image.open(BytesIO(response.content))
            img.save(local_path, "PNG")
            print(f"✓ Downloaded {sign}")
        else:
            print(f"✗ Failed {sign}: HTTP {response.status_code}")
    except Exception as e:
        print(f"✗ Error {sign}: {e}")

print("\n✅ Done! All number images downloaded.")
