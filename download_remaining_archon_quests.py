#!/usr/bin/env python3
"""
下载剩余的魔神任务页面（第四章、第五章、间章）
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

def get_quest_urls_from_chapter(chapter_url, chapter_name):
    """从章节页面获取具体任务URL"""
    print(f"  正在获取章节 [{chapter_name}] 的任务列表...")
    
    try:
        response = requests.get(chapter_url)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        quest_urls = {}
        
        # 查找任务链接 - 专门查找plotFrame或任务相关的链接
        content_div = soup.find('div', class_='mw-parser-output')
        if content_div:
            # 查找包含任务的表格或列表
            # 通常任务在wikitable表格中
            tables = content_div.find_all('table', class_='wikitable')
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    for cell in cells:
                        links = cell.find_all('a')
                        for link in links:
                            href = link.get('href')
                            text = link.get_text(strip=True)
                            
                            if href and '/ys/' in href and text:
                                # 过滤明显不是任务的链接
                                skip_keywords = ['分类', '模板', '讨论', '编辑', 'WIKI', '经验', 
                                               '精锻', '材料', '武器', '圣遗物', '角色', '冒险']
                                if any(skip in text for skip in skip_keywords):
                                    continue
                                
                                full_url = f"https://wiki.biligame.com{href}" if href.startswith('/') else href
                                quest_urls[text] = full_url
            
            # 如果表格中没找到，查找其他格式的链接
            if not quest_urls:
                links = content_div.find_all('a')
                for link in links:
                    href = link.get('href')
                    text = link.get_text(strip=True)
                    
                    if href and '/ys/' in href and text:
                        # 检查是否包含任务关键词
                        quest_keywords = ['序幕', '第', '幕', '之', '的', '与', '赋', '审判', 
                                        '罪人', '独舞', '致', '流血', '烈火', '虹', '平危']
                        if any(keyword in text for keyword in quest_keywords):
                            full_url = f"https://wiki.biligame.com{href}" if href.startswith('/') else href
                            quest_urls[text] = full_url
        
        # 检查页面是否本身包含对话内容
        if soup.find('div', class_='plotFrame') or soup.find('div', class_='ys-collapse'):
            print(f"    章节页面本身包含对话内容")
            quest_urls[chapter_name] = chapter_url
        
        return quest_urls
        
    except Exception as e:
        print(f"    获取任务列表失败: {e}")
        return {}

def download_quest(url, quest_name, chapter_name, output_dir):
    """下载单个任务页面"""
    chapter_dir = output_dir / sanitize_filename(chapter_name)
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
    output_dir = Path("/Users/georgezhou/Downloads/genshin_bg/archon_quests_v2")
    output_dir.mkdir(exist_ok=True)
    
    # 需要下载的章节
    remaining_chapters = {
        # 第四章（补充）
        "第四章-白露与黑潮的序诗": "https://wiki.biligame.com/ys/白露与黑潮的序诗",
        "第四章-罪人舞步旋": "https://wiki.biligame.com/ys/罪人舞步旋",
        "第四章-献给某人的蔷薇": "https://wiki.biligame.com/ys/献给某人的蔷薇",
        
        # 第五章
        "第五章-烈火的薪传": "https://wiki.biligame.com/ys/烈火的薪传",
        "第五章-虹的轨迹": "https://wiki.biligame.com/ys/虹的轨迹，苍的山道",
        "第五章-赋叙曲的尾声": "https://wiki.biligame.com/ys/赋叙曲的尾声",
        
        # 间章
        "间章-风起鹤归": "https://wiki.biligame.com/ys/风起鹤归",
        "间章-危途疑踪": "https://wiki.biligame.com/ys/危途疑踪",
        "间章-倾落伽蓝": "https://wiki.biligame.com/ys/倾落伽蓝",
    }
    
    print("=" * 60)
    print("下载剩余的魔神任务页面")
    print("=" * 60)
    
    total_quests = 0
    success_count = 0
    failed_quests = []
    
    for chapter_name, chapter_url in remaining_chapters.items():
        print(f"\n处理章节: {chapter_name}")
        
        # 获取该章节下的所有任务
        quest_urls = get_quest_urls_from_chapter(chapter_url, chapter_name)
        
        if not quest_urls:
            print(f"  未找到具体任务，尝试直接下载章节页面...")
            if download_quest(chapter_url, chapter_name.split('-')[1], chapter_name.split('-')[0], output_dir):
                success_count += 1
                total_quests += 1
            else:
                failed_quests.append(f"{chapter_name}")
        else:
            print(f"  找到 {len(quest_urls)} 个任务")
            total_quests += len(quest_urls)
            
            for quest_name, quest_url in quest_urls.items():
                print(f"  处理: {quest_name}")
                
                if download_quest(quest_url, quest_name, chapter_name.split('-')[0], output_dir):
                    success_count += 1
                else:
                    failed_quests.append(f"{chapter_name}/{quest_name}")
                
                time.sleep(0.3)
        
        time.sleep(0.5)
    
    print("\n" + "=" * 60)
    print(f"下载完成!")
    print(f"成功: {success_count}/{total_quests}")
    
    if failed_quests:
        print(f"\n失败的任务:")
        for quest in failed_quests:
            print(f"  - {quest}")
    
    # 显示最终目录结构
    print("\n最终目录结构:")
    for chapter_dir in sorted(output_dir.iterdir()):
        if chapter_dir.is_dir():
            quest_files = list(chapter_dir.glob("*.html"))
            print(f"  {chapter_dir.name}/ ({len(quest_files)} 个文件)")

if __name__ == "__main__":
    main()