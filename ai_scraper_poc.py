import anthropic
import requests
from bs4 import BeautifulSoup
import csv
import os
import json

# Your API key
API_KEY = os.environ.get("ANTHROPIC_API_KEY")

# Step 1: Scrape a product page
urls = [
  "https://www.target.com/p/gourmia-6-qt-digital-window-air-fryer-with-12-presets-38-guided-cooking-black/-/A-89110863",
  "https://www.target.com/p/t-fal-2pc-frying-pan-set-simply-cook-nonstick-cookware-black/-/A-10793231",
  "https://www.target.com/p/heart-phone-case-iphone-16-heyday-8482/-/A-94749411",
  "https://www.target.com/p/gems-phone-jail/-/A-94762291"
]

results = []
for url in urls:
    print(f"\nScraping: {url}")
    
    response = requests.get(url)
    html = response.text
    
    # Step 2: Clean the HTML a bit
    soup = BeautifulSoup(html, 'html.parser')
    # Remove scripts, styles, etc
    for tag in soup(['script', 'style', 'noscript']):
        tag.decompose()
    clean_html = str(soup)[:15000]  # Truncate to 15k chars

    # Step 3: Send to Claude
    client = anthropic.Anthropic(api_key=API_KEY)
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=500,
        messages=[{
            "role": "user",
            "content": f"""Extract product data from this HTML and return as JSON:
            - product_name
            - price
            - brand
            - key_features (list)
            
            HTML: {clean_html}"""
        }]
    )
    
    # Get the text response from Claude
    response_text = message.content[0].text

    # Extract just the JSON part (between first { and last })
    try:
        # Find the first { and last }
        start = response_text.find('{')
        end = response_text.rfind('}') + 1
        json_text = response_text[start:end]
        
        # Parse it
        product_data = json.loads(json_text)
        
        results.append({
            'product_name': product_data.get('product_name', ''),
            'price': product_data.get('price', ''),
            'brand': product_data.get('brand', ''),
            'features': str(product_data.get('key_features', []))
        })
    
    except json.JSONDecodeError as e:
        print(f"Failed to parse JSON: {e}")
        print(f"Response was: {response_text}")


# Step 5: Save to file
with open('product_comparison.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['product_name', 'price', 'brand', 'features'])
    writer.writeheader()
    writer.writerows(results)

print(f"\nDone! Scraped {len(results)} products and saved to product_comparison.csv")