#!/usr/bin/env python3
"""
下载原神魔神任务页面（修复版）
排除任务条件中的链接，只获取当前章节的实际任务
"""

import requests
from bs4 import BeautifulSoup
import time
from pathlib import Path
import re

def sanitize_filename(name):
    """清理文件名"""
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    name = name.strip()
    return name

def get_chapter_urls():
    """从魔神任务主页面获取所有章节URL"""
    main_url = "https://wiki.biligame.com/ys/魔神任务"
    
    print("正在获取魔神任务章节列表...")
    response = requests.get(main_url)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')
    
    chapter_urls = {}
    
    # 查找主要内容区域
    content_div = soup.find('div', class_='mw-parser-output')
    if content_div:
        # 查找表格中的章节链接
        tables = content_div.find_all('table', class_='wikitable')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows:
                cells = row.find_all(['td', 'th'])
                for cell in cells:
                    # 查找章节名称
                    if '序章' in cell.get_text() or '第' in cell.get_text() and '章' in cell.get_text() or '间章' in cell.get_text():
                        links = cell.find_all('a')
                        for link in links:
                            href = link.get('href')
                            text = link.get_text(strip=True)
                            if href and '/ys/' in href:
                                full_url = f"https://wiki.biligame.com{href}" if href.startswith('/') else href
                                chapter_urls[text] = full_url
    
    # 确保包含主要章节
    known_chapters = {
        "序章·捕风的异乡人": "https://wiki.biligame.com/ys/捕风的异乡人",
        "第一章·浮世浮生千岩间": "https://wiki.biligame.com/ys/浮世浮生千岩间",
        "第二章·千手百眼天下人间": "https://wiki.biligame.com/ys/千手百眼，天下人间",
        "第三章·穿越烟帷与暗林": "https://wiki.biligame.com/ys/穿越烟帷与暗林",
        "第四章·白露与黑潮的序诗": "https://wiki.biligame.com/ys/白露与黑潮的序诗",
        "间章·风起鹤归": "https://wiki.biligame.com/ys/风起鹤归",
        "间章·危途疑踪": "https://wiki.biligame.com/ys/危途疑踪",
        "间章·倾落伽蓝": "https://wiki.biligame.com/ys/倾落伽蓝"
    }
    
    for name, url in known_chapters.items():
        if name not in chapter_urls:
            chapter_urls[name] = url
    
    return chapter_urls

def get_quest_urls_from_chapter(chapter_url, chapter_name):
    """从章节页面获取具体任务URL，排除任务条件中的链接"""
    print(f"  正在获取章节 [{chapter_name}] 的任务列表...")
    
    try:
        response = requests.get(chapter_url)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        quest_urls = {}
        
        # 查找主要内容区域
        content_div = soup.find('div', class_='mw-parser-output')
        if not content_div:
            return quest_urls
        
        # 查找任务条件区域，以便排除
        condition_sections = []
        for elem in content_div.find_all(['h2', 'h3', 'h4']):
            if '任务条件' in elem.get_text() or '开启条件' in elem.get_text():
                # 找到任务条件区域后面的内容
                next_elem = elem.find_next_sibling()
                while next_elem and next_elem.name not in ['h2', 'h3', 'h4']:
                    condition_sections.append(next_elem)
                    next_elem = next_elem.find_next_sibling()
        
        # 查找任务列表（通常在表格中）
        tables = content_div.find_all('table', class_='wikitable')
        for table in tables:
            # 跳过任务条件表格
            if any(table in section.descendants if hasattr(section, 'descendants') else table == section 
                   for section in condition_sections):
                continue
            
            # 查找表头，确认是任务列表
            headers = table.find_all('th')
            is_quest_table = False
            for header in headers:
                header_text = header.get_text(strip=True)
                if any(keyword in header_text for keyword in ['任务', '幕', '章节', '剧情']):
                    is_quest_table = True
                    break
            
            if is_quest_table:
                rows = table.find_all('tr')
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    for cell in cells:
                        links = cell.find_all('a')
                        for link in links:
                            href = link.get('href')
                            text = link.get_text(strip=True)
                            
                            if href and '/ys/' in href and text:
                                # 排除明显的非任务链接
                                skip_keywords = ['分类', '模板', '讨论', '编辑', '角色', '武器', 
                                               '圣遗物', '材料', '经验', '精锻']
                                if any(skip in text for skip in skip_keywords):
                                    continue
                                
                                # 排除其他章节的链接
                                other_chapter_keywords = []
                                if '第一章' not in chapter_name:
                                    other_chapter_keywords.append('浮世浮生千岩间')
                                if '第二章' not in chapter_name:
                                    other_chapter_keywords.append('千手百眼')
                                if '第三章' not in chapter_name:
                                    other_chapter_keywords.append('穿越烟帷')
                                if '第四章' not in chapter_name:
                                    other_chapter_keywords.append('白露与黑潮')
                                if '序章' not in chapter_name:
                                    other_chapter_keywords.append('捕风的异乡人')
                                
                                if any(keyword in text for keyword in other_chapter_keywords):
                                    continue
                                
                                full_url = f"https://wiki.biligame.com{href}" if href.startswith('/') else href
                                quest_urls[text] = full_url
        
        # 如果没找到表格，尝试查找其他格式的任务链接
        if not quest_urls:
            # 查找包含"幕"或具体任务名称的链接
            all_links = content_div.find_all('a')
            for link in all_links:
                href = link.get('href')
                text = link.get_text(strip=True)
                
                # 跳过任务条件区域的链接
                if any(link in section.descendants if hasattr(section, 'descendants') else link == section 
                       for section in condition_sections):
                    continue
                
                if href and '/ys/' in href and text:
                    # 检查是否是任务链接（包含"幕"、"序幕"等关键词）
                    quest_keywords = ['序幕', '第一幕', '第二幕', '第三幕', '第四幕', '第五幕',
                                    '尾声', '之', '的']
                    if any(keyword in text for keyword in quest_keywords):
                        # 排除其他章节
                        if '第一章' not in chapter_name and '迫近的客星' in text:
                            continue
                        if '第二章' not in chapter_name and '千手百眼' in text:
                            continue
                            
                        full_url = f"https://wiki.biligame.com{href}" if href.startswith('/') else href
                        quest_urls[text] = full_url
        
        # 检查页面本身是否包含对话内容
        if soup.find('div', class_='plotFrame') or soup.find('div', class_='ys-collapse'):
            print(f"    章节页面本身包含对话内容")
            quest_urls[chapter_name] = chapter_url
        
        return quest_urls
        
    except Exception as e:
        print(f"    获取任务列表失败: {e}")
        return {}

def download_quest(url, quest_name, chapter_name, output_dir):
    """下载单个任务页面"""
    # 创建章节子目录
    chapter_dir = output_dir / sanitize_filename(chapter_name.split('·')[0])
    chapter_dir.mkdir(exist_ok=True)
    
    safe_name = sanitize_filename(quest_name)
    output_file = chapter_dir / f"{safe_name}.html"
    
    if output_file.exists():
        print(f"    已存在: {safe_name}.html")
        return True
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        print(f"    下载成功: {safe_name}.html")
        return True
        
    except Exception as e:
        print(f"    下载失败 {quest_name}: {e}")
        return False

def main():
    # 清理旧目录
    output_dir = Path("/Users/georgezhou/Downloads/genshin_bg/archon_quests")
    if output_dir.exists():
        import shutil
        shutil.rmtree(output_dir)
    output_dir.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("开始下载原神魔神任务页面（修复版）")
    print("=" * 60)
    
    # 获取所有章节URL
    chapter_urls = get_chapter_urls()
    print(f"\n找到 {len(chapter_urls)} 个章节")
    
    # 统计
    total_quests = 0
    success_count = 0
    failed_quests = []
    
    # 遍历每个章节
    for chapter_idx, (chapter_name, chapter_url) in enumerate(chapter_urls.items(), 1):
        print(f"\n[章节 {chapter_idx}/{len(chapter_urls)}] {chapter_name}")
        
        # 获取该章节下的所有任务
        quest_urls = get_quest_urls_from_chapter(chapter_url, chapter_name)
        
        if not quest_urls:
            print(f"  未找到具体任务，尝试直接下载章节页面...")
            if download_quest(chapter_url, chapter_name.split('·')[-1], chapter_name, output_dir):
                success_count += 1
                total_quests += 1
            else:
                failed_quests.append(f"{chapter_name}")
        else:
            print(f"  找到 {len(quest_urls)} 个任务")
            total_quests += len(quest_urls)
            
            # 下载每个具体任务
            for quest_idx, (quest_name, quest_url) in enumerate(quest_urls.items(), 1):
                print(f"  [{quest_idx}/{len(quest_urls)}] {quest_name}")
                
                if download_quest(quest_url, quest_name, chapter_name, output_dir):
                    success_count += 1
                else:
                    failed_quests.append(f"{chapter_name}/{quest_name}")
                
                time.sleep(0.3)
        
        time.sleep(0.5)
    
    # 输出总结
    print("\n" + "=" * 60)
    print(f"下载完成!")
    print(f"总任务数: {total_quests}")
    print(f"成功下载: {success_count}")
    print(f"失败数量: {len(failed_quests)}")
    
    if failed_quests:
        print(f"\n失败的任务:")
        for quest in failed_quests[:10]:
            print(f"  - {quest}")
        if len(failed_quests) > 10:
            print(f"  ... 还有 {len(failed_quests) - 10} 个")
    
    # 显示目录结构
    print("\n目录结构:")
    for chapter_dir in sorted(output_dir.iterdir()):
        if chapter_dir.is_dir():
            quest_files = list(chapter_dir.glob("*.html"))
            print(f"  {chapter_dir.name}/ ({len(quest_files)} 个文件)")

if __name__ == "__main__":
    main()