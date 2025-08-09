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

def should_skip_text(text):
    """Check if text is wiki header/footer content that should be skipped"""
    skip_patterns = [
        '旅行者酒馆',
        'CC BY-NC-SA',
        'CC BY',  # Also catch just "CC BY"
        '大猫雷恩',
        '免责声明',
        '反馈留言',
        '编辑教程',
        '收藏方法',
        '感谢',
        '阅读：',
        '更新日期：',
        '最新编辑：',
        '皖网文',
        '皖ICP证',
        '皖B2-',
        'WIKI功能',
        '目录',
        '编辑'  # Catch standalone "编辑"
    ]
    
    for pattern in skip_patterns:
        if pattern in text:
            return True
    return False

def split_dialogue_by_speakers(text):
    """Split combined dialogue lines by speaker names"""
    # Pattern to match speaker names (Chinese chars, possibly with middle dot) followed by colon
    # This will match patterns like "影：", "派蒙：", "九条镰治：" etc.
    speakers = re.findall(r'[\u4e00-\u9fff]+[·]?[\u4e00-\u9fff]*[：:]', text)
    
    if len(speakers) <= 1:
        return [text]  # No need to split if only one or no speaker
    
    # Split by speaker pattern, keeping the delimiter
    parts = re.split(r'([\u4e00-\u9fff]+[·]?[\u4e00-\u9fff]*[：:])', text)
    
    result = []
    for i in range(1, len(parts), 2):
        if i < len(parts) - 1:
            speaker = parts[i]
            dialogue = parts[i + 1].strip()
            if dialogue:  # Only add if there's actual dialogue
                result.append(speaker + dialogue)
    
    return result if result else [text]

def extract_structured_dialogue(html_file):
    """Extract dialogue with section structure from Genshin Impact wiki HTML"""
    
    with open(html_file, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')
    
    results = []
    
    # Get the main content div
    main_content = soup.find('div', class_='sectionMain')
    if not main_content:
        # Try to find the main content area more specifically
        main_content = soup.find('div', id='bodyContent')
        if not main_content:
            main_content = soup.find('div', class_='mw-parser-output')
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
                        if line.strip() and line not in results and not should_skip_text(line):
                            results.append(line)
                
                # Also get direct text content that might be outside p tags
                for content in elem.contents:
                    if isinstance(content, NavigableString):
                        text = clean_text(str(content))
                        if text and text not in results and not any(text in r for r in results[-5:] if r) and not should_skip_text(text):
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
                        # Check if content has p tags - process them specially
                        p_tags = content.find_all('p')
                        if p_tags:
                            for p in p_tags:
                                # Process p tag contents preserving br as line breaks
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
                                    if line.strip() and line not in results and not should_skip_text(line):
                                        results.append(line)
                        
                                # Also process direct content not in p tags
                        for child in content.children:
                            if isinstance(child, NavigableString):
                                text = clean_text(str(child))
                                if text and text not in ['—', '——'] and text not in results and not should_skip_text(text):
                                    # Check if this contains multiple speakers on one line
                                    split_lines = split_dialogue_by_speakers(text)
                                    for line in split_lines:
                                        if line not in results and not should_skip_text(line):
                                            results.append(line)
                            elif child.name not in ['p', 'br', 'hr', 'span']:
                                # Process other elements but skip the ones we handled
                                text = clean_text(child.get_text())
                                if text and text not in ['—', '——'] and text not in results and not should_skip_text(text):
                                    # Check if this contains multiple speakers on one line
                                    split_lines = split_dialogue_by_speakers(text)
                                    for line in split_lines:
                                        if line not in results and not should_skip_text(line):
                                            results.append(line)
                            elif child.name == 'span':
                                # Process span content separately
                                text = clean_text(child.get_text())
                                if text and '::' not in text and text not in results and not should_skip_text(text):
                                    # Check if this contains multiple speakers on one line
                                    split_lines = split_dialogue_by_speakers(text)
                                    for line in split_lines:
                                        if line not in results and not should_skip_text(line):
                                            results.append(line)
        
        elif elem.name == 'font':
            # Extract narrative text in font tags
            text = elem.get_text(strip=True)
            if text and text not in results and not any(text in r for r in results[-5:] if r) and not should_skip_text(text):
                results.append(text)
        
        elif elem.name == 'li':
            # Get dialogue from list items
            text = clean_text(elem.get_text())
            if text and ('：' in text or '：' in text) and not should_skip_text(text):
                if text not in results and not any(text in r for r in results[-10:] if r):
                    results.append(text)
        
        elif elem.name == 'p':
            # Check for dialogue and narrative in paragraphs
            text = clean_text(elem.get_text())
            # Include paragraphs with dialogue or those that are standalone narratives
            if text and (('：' in text or '：' in text) or (elem.parent and 'ys-collapse' in elem.parent.get('class', []))) and not should_skip_text(text):
                if text not in results:
                    # Check if this contains multiple speakers on one line
                    split_lines = split_dialogue_by_speakers(text)
                    for line in split_lines:
                        if line not in results and not should_skip_text(line):
                            results.append(line)
    
    # Remove duplicates while preserving order and filter out unwanted content
    seen = set()
    unique_results = []
    for item in results:
        if item not in seen and not should_skip_text(item):
            seen.add(item)
            unique_results.append(item)
    
    return unique_results

def process_single_file(html_file, show_sample=True):
    """Process a single HTML file and extract dialogue"""
    if not Path(html_file).exists():
        print(f"File not found: {html_file}")
        return False
    
    dialogues = extract_structured_dialogue(html_file)
    
    # Create output directory if it doesn't exist
    output_dir = Path(html_file).parent / "extracted_dialogues"
    output_dir.mkdir(exist_ok=True)
    
    # Output the dialogues
    output_file = Path(html_file).stem + "_dialogue.txt"
    output_path = output_dir / output_file
    
    with open(output_path, 'w', encoding='utf-8') as f:
        for line in dialogues:
            f.write(line + '\n')
    
    print(f"[{Path(html_file).stem}] Extracted {len(dialogues)} lines -> {output_path.name}")
    
    if show_sample:
        # Show first 30 lines as sample
        print("\n=== First 30 lines ===")
        for i, line in enumerate(dialogues[:30], 1):
            print(f"{line}")
    
    return True

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Extract dialogue from Genshin Impact wiki HTML files')
    parser.add_argument('files', nargs='*', help='HTML files to process (if none, process all in legend_quests/)')
    parser.add_argument('--all', action='store_true', help='Process all HTML files in legend_quests/')
    parser.add_argument('--sample', action='store_true', help='Show sample output for each file')
    
    args = parser.parse_args()
    
    if args.all or (not args.files):
        # Process all HTML files in legend_quests directory
        quest_dir = Path("/Users/georgezhou/Downloads/genshin_bg/legend_quests")
        html_files = sorted(quest_dir.glob("*.html"))
        
        if not html_files:
            print("No HTML files found in legend_quests/")
            return
        
        print(f"Processing {len(html_files)} quest files...\n")
        success_count = 0
        
        for html_file in html_files:
            if process_single_file(html_file, show_sample=args.sample):
                success_count += 1
        
        print(f"\n=== Summary ===")
        print(f"Successfully processed: {success_count}/{len(html_files)} files")
        print(f"Output saved to: legend_quests/extracted_dialogues/")
    
    elif args.files:
        # Process specified files
        for file_path in args.files:
            process_single_file(file_path, show_sample=True)

if __name__ == "__main__":
    main()