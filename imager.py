 
import requests
import os
from urllib.parse import urlparse
import re
import hashlib

#  Check if the file has a valid image extension
def is_valid_image_extension(filename):
    valid_extensions = (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp")
    return filename.lower().endswith(valid_extensions)

#  Remove unsafe characters from the filename
def sanitize_filename(filename):
    return re.sub(r'[^\w\-_\.]', '_', filename)

# Compute SHA256 hash of content to detect duplicates
def get_sha256_hash(data):
    sha256 = hashlib.sha256()
    sha256.update(data)
    return sha256.hexdigest()

#  Download a single image from a URL
def download_image(url, save_dir, known_hashes, max_size=10 * 1024 * 1024):
    # Step 1: Validate scheme
    if not url.startswith(("http://", "https://")):
        return False, "Invalid URL scheme (must start with http:// or https://)"

    try:
        # Step 2: Mimic a browser
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }

        # Step 3: Fetch the image
        response = requests.get(url, headers=headers, stream=True, timeout=10)
        response.raise_for_status()

        # Step 4: Check content type
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            return False, f"Content is not an image: {content_type}"

        # Step 5: Get and sanitize filename
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename or not is_valid_image_extension(filename):
            extension = content_type.split("/")[-1].split(";")[0] or "jpg"
            filename = f"downloaded_image.{extension}"

        filename = sanitize_filename(filename)
        os.makedirs(save_dir, exist_ok=True)
        filepath = os.path.join(save_dir, filename)

        # Step 6: Stream and hash image content
        file_size = 0
        image_data = bytearray()

        for chunk in response.iter_content(1024):
            file_size += len(chunk)
            if file_size > max_size:
                return False, "File too large. Download aborted."
            image_data.extend(chunk)

        # Step 7: Check for duplicates
        image_hash = get_sha256_hash(image_data)
        if image_hash in known_hashes:
            return False, "Duplicate image detected. Skipped."
        known_hashes.add(image_hash)

        # Step 8: Write to disk
        with open(filepath, 'wb') as f:
            f.write(image_data)

        return True, f"✓ {filename} saved to {filepath}"

    except requests.exceptions.RequestException as e:
        return False, f"Connection error: {e}"
    except Exception as e:
        return False, f"Unexpected error: {e}"

#  MAIN FUNCTION
def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    print("Paste or enter multiple image URLs (one per line).")
    print("Press ENTER on a blank line to start downloading.\n")

    #  Collect URLs from user
    urls = []
    while True:
        url = input("Image URL: ").strip()
        if not url:
            break
        urls.append(url)

    if not urls:
        print("✗ No URLs provided. Exiting.")
        return

    # Track known image hashes to avoid duplicates
    known_hashes = set()
    save_dir = "Fetched_Images"

    print(f"\n Starting download of {len(urls)} image(s)...\n")

    success_count = 0
    failure_count = 0

    for i, url in enumerate(urls, start=1):
        print(f" [{i}] Downloading: {url}")
        success, message = download_image(url, save_dir, known_hashes)
        if success:
            success_count += 1
            print(f" {message}")
        else:
            failure_count += 1
            print(f" Failed: {message}")
        print()

    #  Final summary
    print(" Summary:")
    print(f"✔ Successful downloads: {success_count}")
    print(f"✘ Failed or skipped: {failure_count}")

if __name__ == "__main__":
    main()
