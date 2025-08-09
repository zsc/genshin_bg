#!/usr/bin/env python3
"""
下载原神魔神任务页面（三级结构）
1. 魔神任务主页面 -> 章节页面 -> 具体任务页面
"""

import requests
from bs4 import BeautifulSoup
import time
from pathlib import Path
import re

def sanitize_filename(name):
    """清理文件名"""
    # 移除或替换不适合文件名的字符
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
    
    # 查找所有任务章节链接
    # 通常在表格或列表中
    content_div = soup.find('div', class_='mw-parser-output')
    if content_div:
        links = content_div.find_all('a')
        for link in links:
            href = link.get('href')
            text = link.get_text(strip=True)
            
            # 过滤出章节链接（通常包含"第"、"章"、"序章"、"间章"等关键词）
            if href and '/ys/' in href and text:
                # 跳过一些明显不是章节的链接
                skip_keywords = ['分类', '模板', '讨论', '编辑', 'WIKI', '旅行者', '原神']
                if any(skip in text for skip in skip_keywords):
                    continue
                
                # 检查是否是章节链接
                chapter_keywords = ['序章', '第一章', '第二章', '第三章', '第四章', '第五章', 
                                  '间章', '白露与黑潮', '捕风的异乡人', '浮世浮生千岩间',
                                  '千手百眼', '穿越烟帷', '振袖秋风', '风起鹤归', '危途疑踪',
                                  '为了没有眼泪', '巨龙与自由', '不动鸣神', '无念无想',
                                  '千朵玫瑰', '迷梦与空幻', '赤土之王', '愿为一炊', '回响渊底',
                                  '罪人舞步旋', '献给某人的蔷薇', '烈火的薪传', '虹的轨迹']
                
                if any(keyword in text for keyword in chapter_keywords):
                    full_url = f"https://wiki.biligame.com{href}" if href.startswith('/') else href
                    chapter_urls[text] = full_url
    
    return chapter_urls

def get_quest_urls_from_chapter(chapter_url, chapter_name):
    """从章节页面获取具体任务URL"""
    print(f"  正在获取章节 [{chapter_name}] 的任务列表...")
    
    try:
        response = requests.get(chapter_url)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        quest_urls = {}
        
        # 查找任务链接
        content_div = soup.find('div', class_='mw-parser-output')
        if content_div:
            # 查找所有链接
            links = content_div.find_all('a')
            
            for link in links:
                href = link.get('href')
                text = link.get_text(strip=True)
                
                if href and '/ys/' in href and text:
                    # 过滤掉不需要的链接
                    skip_keywords = ['分类', '模板', '讨论', '编辑', 'WIKI', '旅行者酒馆',
                                    '魔神任务', '↑', '↓', '返回']
                    if any(skip in text for skip in skip_keywords):
                        continue
                    
                    # 检查是否是具体任务链接（通常包含具体的任务名称）
                    # 排除章节级别的链接
                    chapter_level_keywords = ['第一章', '第二章', '第三章', '第四章', '第五章', 
                                            '序章', '间章', '概述']
                    if not any(keyword in text for keyword in chapter_level_keywords):
                        # 检查是否看起来像任务名称
                        if len(text) > 2 and not text.isdigit():
                            full_url = f"https://wiki.biligame.com{href}" if href.startswith('/') else href
                            # 避免重复
                            if full_url != chapter_url:
                                quest_urls[text] = full_url
        
        # 特别处理可能直接包含内容的页面
        # 检查页面是否有plotFrame等对话元素
        if soup.find('div', class_='plotFrame') or soup.find('div', class_='ys-collapse'):
            # 这个页面本身就包含对话内容
            print(f"    章节页面本身包含对话内容")
            quest_urls[chapter_name] = chapter_url
        
        return quest_urls
        
    except Exception as e:
        print(f"    获取任务列表失败: {e}")
        return {}

def download_quest(url, quest_name, chapter_name, output_dir):
    """下载单个任务页面"""
    # 创建章节子目录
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
    # 创建输出目录
    output_dir = Path("/Users/georgezhou/Downloads/genshin_bg/archon_quests_v2")
    output_dir.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("开始下载原神魔神任务页面（三级结构）")
    print("=" * 60)
    
    # 第一步：获取所有章节URL
    chapter_urls = get_chapter_urls()
    print(f"\n找到 {len(chapter_urls)} 个章节")
    
    # 统计
    total_quests = 0
    success_count = 0
    failed_quests = []
    
    # 第二步：遍历每个章节，获取具体任务
    for chapter_idx, (chapter_name, chapter_url) in enumerate(chapter_urls.items(), 1):
        print(f"\n[章节 {chapter_idx}/{len(chapter_urls)}] {chapter_name}")
        
        # 获取该章节下的所有任务
        quest_urls = get_quest_urls_from_chapter(chapter_url, chapter_name)
        
        if not quest_urls:
            print(f"  未找到具体任务，尝试直接下载章节页面...")
            # 如果没有找到子任务，可能这个页面本身就是任务页面
            if download_quest(chapter_url, chapter_name, chapter_name, output_dir):
                success_count += 1
                total_quests += 1
            else:
                failed_quests.append(f"{chapter_name} (章节页面)")
        else:
            print(f"  找到 {len(quest_urls)} 个任务")
            total_quests += len(quest_urls)
            
            # 第三步：下载每个具体任务
            for quest_idx, (quest_name, quest_url) in enumerate(quest_urls.items(), 1):
                print(f"  [{quest_idx}/{len(quest_urls)}] {quest_name}")
                
                if download_quest(quest_url, quest_name, chapter_name, output_dir):
                    success_count += 1
                else:
                    failed_quests.append(f"{chapter_name}/{quest_name}")
                
                time.sleep(0.3)  # 避免请求过快
        
        time.sleep(0.5)  # 章节间延迟
    
    # 输出总结
    print("\n" + "=" * 60)
    print(f"下载完成!")
    print(f"总任务数: {total_quests}")
    print(f"成功下载: {success_count}")
    print(f"失败数量: {len(failed_quests)}")
    
    if failed_quests:
        print(f"\n失败的任务:")
        for quest in failed_quests:
            print(f"  - {quest}")
    
    print(f"\n文件保存在: {output_dir}")
    
    # 显示目录结构
    print("\n目录结构:")
    for chapter_dir in sorted(output_dir.iterdir()):
        if chapter_dir.is_dir():
            quest_files = list(chapter_dir.glob("*.html"))
            print(f"  {chapter_dir.name}/ ({len(quest_files)} 个文件)")

if __name__ == "__main__":
    main()