#!/usr/bin/env python3
import sys
from bs4 import BeautifulSoup, NavigableString
import re
from pathlib import Path

def clean_text(text):
    """Clean up text by removing extra spaces and special characters"""
    if not text:
        return ""
    # Remove icon placeholders and extra spaces
    text = re.sub(r'[\xa0\u00a0]+', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def format_dialogue_with_line_breaks(text):
    """Add line breaks before each speaker name in combined dialogue"""
    # Pattern to match character names followed by colon
    # This matches Chinese characters, letters, and common separators followed by Chinese or English colon
    pattern = r'([^\n])([\u4e00-\u9fff]+[·]?[\u4e00-\u9fff]*[：:])'
    # Add newline before speaker name if not already at start of line
    text = re.sub(pattern, r'\1\n\2', text)
    # Clean up any double newlines that might have been created
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

def extract_structured_dialogue(html_file):
    """Extract dialogue with section structure from Genshin Impact wiki HTML"""
    
    with open(html_file, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')
    
    results = []
    
    # Get the main content div
    main_content = soup.find('div', class_='sectionMain')
    if not main_content:
        main_content = soup
    
    # Process all sections in order
    for elem in main_content.descendants:
        if elem.name in ['h2', 'h3', 'h4']:
            header_text = elem.get_text(strip=True)
            # Skip navigation headers
            if 'WIKI功能' in header_text or '目录' in header_text or not header_text:
                continue
                
            # Add section header
            if elem.name == 'h2':
                results.append(f"\n## {header_text}")
            elif elem.name == 'h3':
                results.append(f"\n### {header_text}")
            elif elem.name == 'h4':
                results.append(f"\n#### {header_text}")
                
        elif elem.name == 'div':
            # Check for special notes (standalone divs)
            if elem.parent and elem.parent.name in ['div', 'body'] and not elem.get('class'):
                div_text = elem.get_text(strip=True)
                if div_text and ('游戏内没有对话' in div_text or '可能为过场' in div_text):
                    if div_text not in results:
                        results.append(div_text)
            
            # Check for collapsible content sections
            if 'ys-collapse-content' in elem.get('class', []):
                # Extract all dialogue from collapsible sections
                for p in elem.find_all('p'):
                    # Process the p tag contents to preserve br tags as line breaks
                    lines = []
                    current_line = []
                    
                    for child in p.children:
                        if isinstance(child, NavigableString):
                            text = clean_text(str(child))
                            if text:
                                current_line.append(text)
                        elif child.name == 'br':
                            # When we hit a br tag, save current line and start new one
                            if current_line:
                                lines.append(''.join(current_line))
                                current_line = []
                        else:
                            text = clean_text(child.get_text())
                            if text:
                                current_line.append(text)
                    
                    # Don't forget the last line if it exists
                    if current_line:
                        lines.append(''.join(current_line))
                    
                    # Add each line separately to results
                    for line in lines:
                        if line.strip() and line not in results:
                            results.append(line)
                
                # Also get direct text content that might be outside p tags
                for content in elem.contents:
                    if isinstance(content, NavigableString):
                        text = clean_text(str(content))
                        if text and text not in results and not any(text in r for r in results[-5:] if r):
                            results.append(text)
            
            # Check for plotFrame divs
            if 'plotFrame' in elem.get('class', []):
                # Get dialogue options (player choices)
                options = elem.find_all('div', class_='plotOptions')
                for option in options:
                    text = clean_text(option.get_text())
                    if text:
                        results.append(f"旅行者（选项）：{text}")
                
                # Get content divs (responses)
                contents = elem.find_all('div', class_='content')
                for content in contents:
                    if content.get_text(strip=True):
                        # Parse HTML content
                        for child in content.children:
                            if isinstance(child, NavigableString):
                                text = clean_text(str(child))
                                if text and text not in ['—', '——']:
                                    results.append(text)
                            elif child.name == 'br':
                                continue
                            elif child.name == 'hr':
                                continue
                            else:
                                text = clean_text(child.get_text())
                                if text and text not in ['—', '——']:
                                    results.append(text)
        
        elif elem.name == 'font':
            # Extract narrative text in font tags
            text = elem.get_text(strip=True)
            if text and text not in results and not any(text in r for r in results[-5:] if r):
                results.append(text)
        
        elif elem.name == 'li':
            # Get dialogue from list items
            text = clean_text(elem.get_text())
            if text and ('：' in text or '：' in text):
                if text not in results and not any(text in r for r in results[-10:] if r):
                    results.append(text)
        
        elif elem.name == 'p':
            # Check for dialogue and narrative in paragraphs
            text = clean_text(elem.get_text())
            # Include paragraphs with dialogue or those that are standalone narratives
            if text and (('：' in text or '：' in text) or (elem.parent and 'ys-collapse' in elem.parent.get('class', []))):
                if text not in results:
                    results.append(text)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_results = []
    for item in results:
        if item not in seen:
            seen.add(item)
            unique_results.append(item)
    
    return unique_results

def main():
    if len(sys.argv) > 1:
        html_file = sys.argv[1]
    else:
        # Default to RaidenShogun quest 1
        html_file = "/Users/georgezhou/Downloads/genshin_bg/legend_quests/RaidenShogun_quest_1.html"
    
    if not Path(html_file).exists():
        print(f"File not found: {html_file}")
        return
    
    dialogues = extract_structured_dialogue(html_file)
    
    # Output the dialogues
    output_file = Path(html_file).stem + "_dialogue_structured.txt"
    output_path = Path(html_file).parent / output_file
    
    with open(output_path, 'w', encoding='utf-8') as f:
        for line in dialogues:
            f.write(line + '\n')
    
    print(f"Extracted {len(dialogues)} lines")
    print(f"Saved to: {output_path}")
    
    # Show first 50 lines as sample
    print("\n=== First 50 lines ===")
    for i, line in enumerate(dialogues[:50], 1):
        print(f"{line}")

if __name__ == "__main__":
    main()