#!/usr/bin/env python3
import requests
import time
from pathlib import Path

def download_page(url, filename):
    """Download a page and save it as HTML"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        print(f"✓ Downloaded: {filename}")
        return True
    except Exception as e:
        print(f"✗ Failed to download {url}: {e}")
        return False

def main():
    base_url = "https://wiki.biligame.com"
    output_dir = Path("/Users/georgezhou/Downloads/genshin_bg/legend_quests")
    
    # Corrected URLs for the missing quests
    missing_quests = [
        ("芙宁娜", "/ys/司颂之章", "Furina_quest.html"),
        ("克洛琳德", "/ys/夜色无声", "Clorinde_quest.html"),
        ("希格雯", "/ys/谎言的温度", "Sigewinne_quest.html"),
        ("艾梅莉埃", "/ys/花债血偿", "Emilie_quest.html"),
    ]
    
    success = 0
    total = len(missing_quests)
    
    for character, path, filename in missing_quests:
        filepath = output_dir / filename
        url = base_url + path
        
        print(f"Downloading {character} quest from {url}...")
        if download_page(url, filepath):
            success += 1
        
        # Be polite to the server
        time.sleep(1)
    
    print(f"\nDownload complete: {success}/{total} pages downloaded successfully")

if __name__ == "__main__":
    main()