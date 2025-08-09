#!/usr/bin/env python3
"""
下载原神魔神任务（主线任务）页面
从 https://wiki.biligame.com/ys/魔神任务 获取所有任务链接并下载
"""

import requests
from bs4 import BeautifulSoup
import time
from pathlib import Path
import re

def get_archon_quest_urls():
    """获取所有魔神任务的URL"""
    
    # 魔神任务主页面
    main_url = "https://wiki.biligame.com/ys/魔神任务"
    
    print(f"正在获取魔神任务列表...")
    response = requests.get(main_url)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')
    
    quest_urls = {}
    
    # 查找所有任务链接
    # 魔神任务通常在表格中列出
    tables = soup.find_all('table', class_='wikitable')
    
    for table in tables:
        rows = table.find_all('tr')
        for row in rows:
            # 查找包含任务链接的单元格
            cells = row.find_all(['td', 'th'])
            for cell in cells:
                links = cell.find_all('a')
                for link in links:
                    href = link.get('href')
                    if href and '/ys/' in href and '魔神任务' not in href:
                        # 获取任务名称
                        quest_name = link.get_text(strip=True)
                        if quest_name and not any(skip in quest_name for skip in ['分类', '模板', '讨论', '编辑']):
                            full_url = f"https://wiki.biligame.com{href}" if href.startswith('/') else href
                            quest_urls[quest_name] = full_url
    
    # 手动添加主要章节（根据wiki结构）
    main_chapters = {
        # 序章
        "捕风的异乡人": "https://wiki.biligame.com/ys/捕风的异乡人",
        "泪无陨落之时": "https://wiki.biligame.com/ys/泪无陨落之时", 
        "龙与自由之歌": "https://wiki.biligame.com/ys/龙与自由之歌",
        
        # 第一章
        "浮世浮生千岩间": "https://wiki.biligame.com/ys/浮世浮生千岩间",
        "辞行久远之躯": "https://wiki.biligame.com/ys/辞行久远之躯",
        "迫近的客星": "https://wiki.biligame.com/ys/迫近的客星",
        "俯仰之间": "https://wiki.biligame.com/ys/俯仰之间",
        
        # 第二章
        "千手百眼，天下人间": "https://wiki.biligame.com/ys/千手百眼，天下人间",
        "无念无想，泡影断灭": "https://wiki.biligame.com/ys/无念无想，泡影断灭",
        "千手百眼的浮世": "https://wiki.biligame.com/ys/千手百眼的浮世",
        "愿为一炊之梦": "https://wiki.biligame.com/ys/愿为一炊之梦",
        
        # 第三章
        "穿越烟帷与暗林": "https://wiki.biligame.com/ys/穿越烟帷与暗林",
        "破晓的拾枝者": "https://wiki.biligame.com/ys/破晓的拾枝者",
        "迷梦与空幻与欺骗": "https://wiki.biligame.com/ys/迷梦与空幻与欺骗",
        "月升之章": "https://wiki.biligame.com/ys/月升之章",
        "阿佉罗朝阳": "https://wiki.biligame.com/ys/阿佉罗朝阳",
        "生长之偈": "https://wiki.biligame.com/ys/生长之偈",
        
        # 第四章
        "序幕白露与黑潮的序诗": "https://wiki.biligame.com/ys/白露与黑潮的序诗",
        "罪人舞步旋": "https://wiki.biligame.com/ys/罪人舞步旋",
        "献给某人的蔷薇": "https://wiki.biligame.com/ys/献给某人的蔷薇",
        "审判之日": "https://wiki.biligame.com/ys/审判之日",
        "死兆星号": "https://wiki.biligame.com/ys/死兆星号",
        "终幕谢幕时拥抱": "https://wiki.biligame.com/ys/谢幕时拥抱",
        "无罪者之罚": "https://wiki.biligame.com/ys/无罪者之罚",
        
        # 第五章
        "往事尚黑，黎明将白": "https://wiki.biligame.com/ys/往事尚黑，黎明将白",
        "不灭的灵魂与炽烈的心": "https://wiki.biligame.com/ys/不灭的灵魂与炽烈的心",
        "虹的轨迹": "https://wiki.biligame.com/ys/虹的轨迹",
        
        # 间章
        "风起鹤归": "https://wiki.biligame.com/ys/风起鹤归",
        "危途疑踪": "https://wiki.biligame.com/ys/危途疑踪",
        "倾落伽蓝": "https://wiki.biligame.com/ys/倾落伽蓝",
        "换世之业": "https://wiki.biligame.com/ys/换世之业",
        "灵矶宫势": "https://wiki.biligame.com/ys/灵矶宫势"
    }
    
    # 合并URL
    quest_urls.update(main_chapters)
    
    return quest_urls

def follow_redirect(url):
    """处理页面跳转，获取最终URL"""
    try:
        response = requests.get(url, allow_redirects=True)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 检查是否有跳转提示（如"白露与黑潮的序诗"页面）
        # 查找包含"任务列表"或直接跳转的链接
        content_div = soup.find('div', class_='mw-parser-output')
        if content_div:
            # 查找第一个任务链接
            links = content_div.find_all('a')
            for link in links:
                href = link.get('href')
                text = link.get_text(strip=True)
                # 查找像"独舞者的序幕"这样的具体任务链接
                if href and '/ys/' in href and ('序幕' in text or '第' in text or '幕' in text):
                    if not any(skip in text for skip in ['分类', '模板', '讨论', '编辑', '魔神任务']):
                        final_url = f"https://wiki.biligame.com{href}" if href.startswith('/') else href
                        return final_url, text
        
        # 如果没有找到跳转，返回原URL
        return url, None
        
    except Exception as e:
        print(f"处理跳转失败 {url}: {e}")
        return url, None

def sanitize_filename(name):
    """清理文件名"""
    # 移除或替换不适合文件名的字符
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    name = name.strip()
    return name

def download_archon_quest(url, quest_name, output_dir):
    """下载单个魔神任务页面"""
    
    # 首先检查是否需要跳转
    final_url, redirected_name = follow_redirect(url)
    
    if redirected_name:
        print(f"  {quest_name} -> 跳转到: {redirected_name}")
        quest_name = redirected_name
        url = final_url
    
    # 清理文件名
    safe_name = sanitize_filename(quest_name)
    output_file = output_dir / f"{safe_name}.html"
    
    if output_file.exists():
        print(f"  已存在: {safe_name}.html")
        return True
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        print(f"  下载成功: {safe_name}.html")
        return True
        
    except Exception as e:
        print(f"  下载失败 {quest_name}: {e}")
        return False

def main():
    # 创建输出目录
    output_dir = Path("/Users/georgezhou/Downloads/genshin_bg/archon_quests")
    output_dir.mkdir(exist_ok=True)
    
    print("=" * 50)
    print("开始下载原神魔神任务页面")
    print("=" * 50)
    
    # 获取所有任务URL
    quest_urls = get_archon_quest_urls()
    
    print(f"\n找到 {len(quest_urls)} 个魔神任务")
    
    # 下载每个任务
    success_count = 0
    failed_quests = []
    
    for i, (quest_name, url) in enumerate(quest_urls.items(), 1):
        print(f"\n[{i}/{len(quest_urls)}] 处理: {quest_name}")
        
        if download_archon_quest(url, quest_name, output_dir):
            success_count += 1
        else:
            failed_quests.append(quest_name)
        
        # 避免请求过快
        time.sleep(0.5)
    
    # 输出总结
    print("\n" + "=" * 50)
    print(f"下载完成! 成功: {success_count}/{len(quest_urls)}")
    
    if failed_quests:
        print(f"\n失败的任务 ({len(failed_quests)}):")
        for quest in failed_quests:
            print(f"  - {quest}")
    
    print(f"\n文件保存在: {output_dir}")

if __name__ == "__main__":
    main()