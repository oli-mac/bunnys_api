#!/bin/bash

# Create a dummy text file
echo "Hello World" > test.txt

# Convert text to PDF (LibreOffice should handle text files too if we treat them right, or we can rename to .doc)
cp test.txt test.doc

echo "Sending test.doc to convert to PDF..."
response=$(curl -s -X POST "http://localhost:8000/convert" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test.doc;type=application/msword" \
  -F "target_format=pdf")

echo "Response received."

# Extract base64 data (simple grep/sed, not robust JSON parsing but good enough for test)
status=$(echo $response | grep -o '"status":"[^"]*"' | cut -d'"' -f4)
base64_data=$(echo $response | grep -o '"base64_data":"[^"]*"' | cut -d'"' -f4)

echo "Status: $status"

if [ "$status" == "success" ]; then
    echo "Conversion successful!"
    if [ ! -z "$base64_data" ]; then
        echo "Base64 data received."
        # Optional: decode
        # echo $base64_data | base64 --decode > output_curl.pdf
    fi
else
    echo "Conversion failed or no status returned."
    echo $response
fi

# Cleanup
rm test.txt test.doc
