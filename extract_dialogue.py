#!/usr/bin/env python3
import sys
from bs4 import BeautifulSoup
import re
from pathlib import Path

def extract_dialogue(html_file):
    """Extract dialogue with speakers from Genshin Impact wiki HTML"""
    
    with open(html_file, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')
    
    dialogues = []
    
    # Find all plotFrame divs and following ul elements
    plot_frames = soup.find_all('div', class_='plotFrame')
    
    for frame in plot_frames:
        # Get dialogue options (player choices)
        options = frame.find_all('div', class_='plotOptions')
        for option in options:
            # Clean up the text (remove icon placeholders)
            text = option.get_text(strip=True)
            # Remove the icon placeholder characters
            text = re.sub(r'^[\s\xa0]+', '', text)
            if text:
                dialogues.append(f"旅行者（选项）：{text}")
        
        # Get content divs (responses to choices)
        contents = frame.find_all('div', class_='content')
        for content in contents:
            if content.get_text(strip=True):
                # Split by <br/> or line breaks
                lines = content.decode_contents().split('<br/>')
                for line in lines:
                    # Clean HTML tags
                    clean_line = BeautifulSoup(line, 'html.parser').get_text(strip=True)
                    if clean_line and clean_line != '—':
                        # Skip hr separator
                        if not clean_line.startswith('—'):
                            dialogues.append(clean_line)
    
    # Also find dialogues in ul/li elements (non-interactive dialogues)
    ul_elements = soup.find_all('ul')
    for ul in ul_elements:
        # Check if this ul is right after a plotFrame or contains dialogue
        lis = ul.find_all('li')
        for li in lis:
            text = li.get_text(strip=True)
            # Check if it looks like dialogue (contains : separator)
            if '：' in text or '：' in text:
                dialogues.append(text)
    
    return dialogues

def main():
    if len(sys.argv) > 1:
        html_file = sys.argv[1]
    else:
        # Default to RaidenShogun quest 1
        html_file = "/Users/georgezhou/Downloads/genshin_bg/legend_quests/RaidenShogun_quest_1.html"
    
    if not Path(html_file).exists():
        print(f"File not found: {html_file}")
        return
    
    dialogues = extract_dialogue(html_file)
    
    # Output the dialogues
    output_file = Path(html_file).stem + "_dialogue.txt"
    output_path = Path(html_file).parent / output_file
    
    with open(output_path, 'w', encoding='utf-8') as f:
        for dialogue in dialogues:
            f.write(dialogue + '\n')
    
    print(f"Extracted {len(dialogues)} lines of dialogue")
    print(f"Saved to: {output_path}")
    
    # Show first 20 lines as sample
    print("\n=== First 20 lines of dialogue ===")
    for i, line in enumerate(dialogues[:20], 1):
        print(f"{i}. {line}")

if __name__ == "__main__":
    main()