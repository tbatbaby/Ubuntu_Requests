import requests
import os
import hashlib
from urllib.parse import urlparse
from pathlib import Path

 
def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

        
    # STEP 1:  Get URL(s) from user
    url_input = input("Please enter the image URL(s), separated by commas if multiple: ")
    urls = [url.strip() for url in url_input.split(',') if url.strip()]
    
    if not urls:
        print("No URLs provided. Exiting.")
        return
    
    try:
    # STEP 2: Create directory if it doesn't exist
        os.makedirs("Fetched_Images", exist_ok=True)
        
    # STEP 3: Process each URL
        successful_downloads = 0
        for url in urls:
            try:
                print(f"\nProcessing: {url}")
                
    # STEP 4: Set respectful headers
                headers = {
                    'User-Agent': 'Ubuntu-Image-Fetcher/1.0 (Community Image Collector)',
                    'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.5',
                    'Referer': 'https://www.google.com/'
                }
                
    # STEP 5: Fetch the image with timeout and size limit
                response = requests.get(url, headers=headers, timeout=15, stream=True)
                response.raise_for_status()  # Raise exception for bad status codes
                
    # STEP 6: Check content type to ensure it's an image
                content_type = response.headers.get('content-type', '')
                if not content_type.startswith('image/'):
                    print(f"⚠️  Warning: URL does not appear to point to an image (Content-Type: {content_type})")
                    proceed = input("Do you want to continue with the download? (y/N): ").lower()
                    if proceed != 'y':
                        print("Skipping this URL.")
                        continue
                
    # STEP 7: Check content length to avoid large files
                content_length = response.headers.get('content-length')
                if content_length and int(content_length) > 10 * 1024 * 1024:  # 10MB limit
                    print(f"⚠️  Warning: File size ({int(content_length)/1024/1024:.1f}MB) exceeds safety limit (10MB)")
                    proceed = input("Do you want to continue with the download? (y/N): ").lower()
                    if proceed != 'y':
                        print("Skipping this URL.")
                        continue
                
    #STEP 8: Extract filename from URL or generate one
                parsed_url = urlparse(url)
                filename = os.path.basename(parsed_url.path)
                
                if not filename or '.' not in filename:
    # STEP 9: Generate filename based on content type
                    ext = content_type.split('/')[-1] if '/' in content_type else 'jpg'
                    if ext == 'jpeg':
                        ext = 'jpg'
                    filename = f"downloaded_image_{hashlib.md5(url.encode()).hexdigest()[:8]}.{ext}"
                else:
    # STEP 10: Clean filename to remove potentially harmful characters
                    filename = "".join(c for c in filename if c.isalnum() or c in (' ', '.', '_', '-')).rstrip()
                
    # STEP 11: Read content in chunks for large files
                content = b''
                for chunk in response.iter_content(chunk_size=8192):
                    content += chunk
                
    # STEP 12: Calculate hash to check for duplicates
                file_hash = hashlib.md5(content).hexdigest()
                
    # STEP 13: Check for duplicate images
                duplicate_found = False
                for existing_file in os.listdir("Fetched_Images"):
                    existing_path = os.path.join("Fetched_Images", existing_file)
                    if os.path.isfile(existing_path):
                        with open(existing_path, 'rb') as f:
                            existing_hash = hashlib.md5(f.read()).hexdigest()
                        if existing_hash == file_hash:
                            print(f"⏭️  Skipping duplicate image: {existing_file}")
                            duplicate_found = True
                            break
                
                if duplicate_found:
                    continue
                
    # STEP 14:Save the image with unique filename if needed
                filepath = os.path.join("Fetched_Images", filename)
                counter = 1
                name, ext = os.path.splitext(filename)
                while os.path.exists(filepath):
                    filename = f"{name}_{counter}{ext}"
                    filepath = os.path.join("Fetched_Images", filename)
                    counter += 1
                
                with open(filepath, 'wb') as f:
                    f.write(content)
                
                print(f"✓ Successfully fetched: {filename}")
                print(f"✓ Image saved to {filepath}")
                successful_downloads += 1
                
            except requests.exceptions.RequestException as e:
                print(f"✗ Connection error for {url}: {e}")
            except Exception as e:
                print(f"✗ An error occurred while processing {url}: {e}")
        
        print(f"\nProcessed {len(urls)} URL(s), successfully downloaded {successful_downloads} image(s).")
        print("\nConnection strengthened. Community enriched.")
        
    except Exception as e:
        print(f"✗ A fatal error occurred: {e}")

if __name__ == "__main__":
    main()