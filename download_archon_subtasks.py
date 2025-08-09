#!/usr/bin/env python3
"""
下载魔神任务的子任务页面
这些页面包含实际的对话内容
"""

import requests
from bs4 import BeautifulSoup
import time
from pathlib import Path
import re

def sanitize_filename(name):
    """清理文件名"""
    name = re.sub(r'[<>:"/\\|?*#]', '_', name)
    name = name.strip()
    return name

def extract_subtask_links(html_file):
    """从主任务页面提取子任务链接"""
    with open(html_file, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')
    
    subtasks = []
    
    # 查找所有"详细任务内容，请查阅页面"的链接
    content_div = soup.find('div', class_='mw-parser-output')
    if content_div:
        # 查找包含"详细任务内容"的div
        tishi_divs = content_div.find_all('div', class_='tishi')
        for div in tishi_divs:
            if '详细任务内容' in div.get_text():
                # 找到链接
                link = div.find('a')
                if link:
                    href = link.get('href')
                    text = link.get_text(strip=True)
                    if href:
                        full_url = f"https://wiki.biligame.com{href}" if href.startswith('/') else href
                        subtasks.append((text, full_url))
    
    # 如果没找到，尝试其他模式
    if not subtasks:
        # 查找所有指向任务页面的链接
        links = content_div.find_all('a') if content_div else []
        for link in links:
            href = link.get('href')
            text = link.get_text(strip=True)
            
            # 检查是否是任务链接（通常在h2/h3标题下）
            parent = link.parent
            if parent and ('详细任务内容' in parent.get_text() or 
                          parent.name in ['h2', 'h3', 'h4'] or
                          parent.get('class') and 'tishi' in parent.get('class', [])):
                if href and '/ys/' in href and text:
                    # 排除明显的非任务链接
                    skip_patterns = ['分类:', '模板:', '讨论:', '编辑', 'WIKI', '魔神任务']
                    if not any(pattern in text for pattern in skip_patterns):
                        full_url = f"https://wiki.biligame.com{href}" if href.startswith('/') else href
                        subtasks.append((text, full_url))
    
    return subtasks

def download_subtask(url, task_name, chapter_name, act_name, output_dir):
    """下载子任务页面"""
    # 创建章节和幕的子目录
    chapter_dir = output_dir / sanitize_filename(chapter_name)
    act_dir = chapter_dir / sanitize_filename(act_name)
    act_dir.mkdir(parents=True, exist_ok=True)
    
    safe_name = sanitize_filename(task_name)
    output_file = act_dir / f"{safe_name}.html"
    
    if output_file.exists():
        print(f"      已存在: {safe_name}.html")
        return True
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        print(f"      下载成功: {safe_name}.html")
        return True
        
    except Exception as e:
        print(f"      下载失败 {task_name}: {e}")
        return False

def process_all_archon_quests():
    """处理所有魔神任务，下载子任务页面"""
    base_dir = Path("/Users/georgezhou/Downloads/genshin_bg/archon_quests")
    
    if not base_dir.exists():
        print(f"目录不存在: {base_dir}")
        return
    
    print("=" * 60)
    print("下载魔神任务子任务页面")
    print("=" * 60)
    
    total_subtasks = 0
    success_count = 0
    failed_subtasks = []
    
    # 遍历所有章节目录
    for chapter_dir in sorted(base_dir.iterdir()):
        if not chapter_dir.is_dir():
            continue
        
        chapter_name = chapter_dir.name
        print(f"\n[{chapter_name}]")
        
        # 遍历章节中的所有HTML文件
        html_files = list(chapter_dir.glob("*.html"))
        for html_file in sorted(html_files):
            act_name = html_file.stem
            print(f"  {act_name}:")
            
            # 提取子任务链接
            subtasks = extract_subtask_links(html_file)
            
            if not subtasks:
                print(f"    未找到子任务链接")
                continue
            
            print(f"    找到 {len(subtasks)} 个子任务")
            total_subtasks += len(subtasks)
            
            # 下载每个子任务
            for subtask_name, subtask_url in subtasks:
                if download_subtask(subtask_url, subtask_name, chapter_name, act_name, base_dir):
                    success_count += 1
                else:
                    failed_subtasks.append(f"{chapter_name}/{act_name}/{subtask_name}")
                
                time.sleep(0.3)  # 避免请求过快
    
    # 输出总结
    print("\n" + "=" * 60)
    print(f"下载完成!")
    print(f"成功: {success_count}/{total_subtasks}")
    
    if failed_subtasks:
        print(f"\n失败的子任务 ({len(failed_subtasks)}):")
        for task in failed_subtasks[:10]:
            print(f"  - {task}")
        if len(failed_subtasks) > 10:
            print(f"  ... 还有 {len(failed_subtasks) - 10} 个")
    
    # 显示目录结构
    print("\n目录结构更新:")
    for chapter_dir in sorted(base_dir.iterdir()):
        if chapter_dir.is_dir():
            # 统计该章节下的子任务文件
            subtask_count = sum(1 for _ in chapter_dir.rglob("*.html") if _ .parent != chapter_dir)
            main_count = len(list(chapter_dir.glob("*.html")))
            if subtask_count > 0:
                print(f"  {chapter_dir.name}/: {main_count} 个主任务, {subtask_count} 个子任务文件")

def main():
    process_all_archon_quests()

if __name__ == "__main__":
    main()