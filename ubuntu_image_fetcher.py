import requests
import os
import hashlib
from urllib.parse import urlparse
from pathlib import Path

def create_image_fetcher():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    print("Ubuntu: 'I am because we are' - Connecting communities through shared resources\n")

def get_user_urls():
    urls = []
    print("Enter image URLs (one per line). Press Enter twice to finish:")
    
    while True:
        url = input().strip()
        if not url:
            break
        urls.append(url)
    
    return urls

def is_valid_url(url):
    try:
        result = urlparse(url)
        return all([result.scheme in ['http', 'https'], result.netloc])
    except:
        return False

def is_safe_file_type(filename):
    safe_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff'}
    file_ext = os.path.splitext(filename)[1].lower()
    return file_ext in safe_extensions

def generate_filename(url, content):
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    
    if not filename or '.' not in filename:
        content_hash = hashlib.md5(content).hexdigest()[:8]
        filename = f"ubuntu_image_{content_hash}.jpg"
    
    return filename

def check_duplicate_image(content, directory):
    content_hash = hashlib.md5(content).hexdigest()
    
    for existing_file in Path(directory).glob('*'):
        if existing_file.is_file():
            with open(existing_file, 'rb') as f:
                existing_hash = hashlib.md5(f.read()).hexdigest()
            if existing_hash == content_hash:
                return existing_file.name
    
    return None

def download_image(url, download_dir):
    try:
        if not is_valid_url(url):
            print(f"✗ Invalid URL: {url}")
            return False

        headers = {
            'User-Agent': 'Ubuntu-Image-Fetcher/1.0 (Community Project)',
            'Accept': 'image/*',
            'Referer': 'https://www.google.com/'
        }

        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()

        content_type = response.headers.get('content-type', '')
        if not content_type.startswith('image/'):
            print(f"✗ Not an image file: {url} (Content-Type: {content_type})")
            return False

        content_length = int(response.headers.get('content-length', 0))
        if content_length > 10 * 1024 * 1024:
            print(f"✗ File too large: {content_length} bytes")
            return False

        filename = generate_filename(url, response.content)
        
        if not is_safe_file_type(filename):
            print(f"✗ Unsafe file type: {filename}")
            return False

        duplicate = check_duplicate_image(response.content, download_dir)
        if duplicate:
            print(f"ⓘ Image already exists: {duplicate} (Skipping duplicate)")
            return True

        filepath = os.path.join(download_dir, filename)
        
        with open(filepath, 'wb') as f:
            f.write(response.content)

        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")
        return True

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error for {url}: {e}")
    except Exception as e:
        print(f"✗ An error occurred with {url}: {e}")
    
    return False

def main():
    create_image_fetcher()
    
    download_dir = "Fetched_Images"
    os.makedirs(download_dir, exist_ok=True)
    
    urls = get_user_urls()
    
    if not urls:
        print("No URLs provided. Community sharing requires participation.")
        return
    
    successful_downloads = 0
    
    print(f"\nProcessing {len(urls)} image(s) with Ubuntu principles...\n")
    
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] Processing: {url}")
        if download_image(url, download_dir):
            successful_downloads += 1
        print()
    
    print("=" * 50)
    if successful_downloads > 0:
        print(f"✓ Successfully fetched {successful_downloads} image(s)")
        print("✓ Community resources preserved and organized")
    else:
        print("ⓘ No images were downloaded this time")
    
    print("\nConnection strengthened. Community enriched.")
    print("Remember: 'A person is a person through other persons.'")

if __name__ == "__main__":
    main()