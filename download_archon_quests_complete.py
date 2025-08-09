#!/usr/bin/env python3
"""
完整下载原神魔神任务页面
正确处理章节和幕的关系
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

def get_all_archon_quests():
    """获取所有魔神任务的完整列表"""
    
    # 完整的魔神任务列表，基于wiki实际内容
    # 序章3幕，第一章4幕，第二章5幕（含序幕），第三章6幕，第四章6幕，第五章7幕（含幕间），间章4幕
    archon_quests = {
        "序章": [
            ("第一幕·捕风的异乡人", "https://wiki.biligame.com/ys/捕风的异乡人"),
            ("第二幕·为了没有眼泪的明天", "https://wiki.biligame.com/ys/为了没有眼泪的明天"),
            ("第三幕·巨龙与自由之歌", "https://wiki.biligame.com/ys/巨龙与自由之歌"),
        ],
        "第一章": [
            ("第一幕·浮世浮生千岩间", "https://wiki.biligame.com/ys/浮世浮生千岩间"),
            ("第二幕·辞行久远之躯", "https://wiki.biligame.com/ys/辞行久远之躯"),
            ("第三幕·迫近的客星", "https://wiki.biligame.com/ys/迫近的客星"),
            ("第四幕·我们终将重逢", "https://wiki.biligame.com/ys/我们终将重逢"),
        ],
        "第二章": [
            ("序幕·振袖秋风问红叶", "https://wiki.biligame.com/ys/振袖秋风问红叶"),
            ("第一幕·不动鸣神，恒常乐土", "https://wiki.biligame.com/ys/不动鸣神，恒常乐土"),
            ("第二幕·无念无想，泡影断灭", "https://wiki.biligame.com/ys/无念无想，泡影断灭"),
            ("第三幕·千手百眼，天下人间", "https://wiki.biligame.com/ys/千手百眼，天下人间"),
            ("第四幕·回响渊底的安魂曲", "https://wiki.biligame.com/ys/回响渊底的安魂曲"),
        ],
        "第三章": [
            ("第一幕·穿越烟帷与暗林", "https://wiki.biligame.com/ys/穿越烟帷与暗林"),
            ("第二幕·千朵玫瑰带来的黎明", "https://wiki.biligame.com/ys/千朵玫瑰带来的黎明"),
            ("第三幕·迷梦与空幻与欺骗", "https://wiki.biligame.com/ys/迷梦与空幻与欺骗"),
            ("第四幕·赤土之王与三朝圣者", "https://wiki.biligame.com/ys/赤土之王与三朝圣者"),
            ("第五幕·虚空鼓动，劫火高扬", "https://wiki.biligame.com/ys/虚空鼓动，劫火高扬"),
            ("第六幕·卡利贝尔", "https://wiki.biligame.com/ys/卡利贝尔"),
        ],
        "第四章": [
            ("第一幕·白露与黑潮的序诗", "https://wiki.biligame.com/ys/白露与黑潮的序诗"),
            ("第二幕·仿若无因飘落的轻雨", "https://wiki.biligame.com/ys/仿若无因飘落的轻雨"),
            ("第三幕·向深水中的晨星", "https://wiki.biligame.com/ys/向深水中的晨星"),
            ("第四幕·谕示胎动的终焉之刻", "https://wiki.biligame.com/ys/谕示胎动的终焉之刻"),
            ("第五幕·罪人舞步旋", "https://wiki.biligame.com/ys/罪人舞步旋"),
            ("第六幕·睡前故事", "https://wiki.biligame.com/ys/睡前故事"),
        ],
        "第五章": [
            ("第一幕·荣花与炎日之途", "https://wiki.biligame.com/ys/荣花与炎日之途"),
            ("第二幕·黑石湮落白石下", "https://wiki.biligame.com/ys/黑石湮落白石下"),
            ("第三幕·镜与谜烟的彼方", "https://wiki.biligame.com/ys/镜与谜烟的彼方"),
            ("第四幕·命定将焚的虹光", "https://wiki.biligame.com/ys/命定将焚的虹光"),
            ("幕间·万火归一", "https://wiki.biligame.com/ys/万火归一"),
            ("第五幕·炽烈的还魂诗", "https://wiki.biligame.com/ys/炽烈的还魂诗"),
            ("第六幕·你存在的时空", "https://wiki.biligame.com/ys/你存在的时空"),
        ],
        "间章": [
            ("第一幕·风起鹤归", "https://wiki.biligame.com/ys/风起鹤归"),
            ("第二幕·危途疑踪", "https://wiki.biligame.com/ys/危途疑踪"),
            ("第三幕·倾落伽蓝", "https://wiki.biligame.com/ys/倾落伽蓝"),
            ("第四幕·悖理", "https://wiki.biligame.com/ys/悖理"),
        ],
    }
    
    return archon_quests

def check_page_exists(url):
    """检查页面是否存在并返回实际内容URL"""
    try:
        response = requests.get(url, allow_redirects=True)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 检查页面是否包含剧情内容
        has_content = (
            soup.find('div', class_='plotFrame') or 
            soup.find('div', class_='ys-collapse') or
            soup.find('div', class_='mw-parser-output') and '任务描述' in response.text
        )
        
        if has_content:
            return url, True
            
        # 检查是否是跳转页面（包含任务列表）
        content_div = soup.find('div', class_='mw-parser-output')
        if content_div:
            # 查找具体任务链接
            links = content_div.find_all('a')
            for link in links:
                href = link.get('href')
                text = link.get_text(strip=True)
                if href and '/ys/' in href and ('幕' in text or '序幕' in text):
                    full_url = f"https://wiki.biligame.com{href}" if href.startswith('/') else href
                    return full_url, True
        
        return url, False
        
    except Exception as e:
        print(f"    检查失败: {e}")
        return url, False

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
    
    # 检查并获取实际URL
    actual_url, exists = check_page_exists(url)
    if not exists:
        print(f"    页面不存在或无内容: {quest_name}")
        return False
    
    if actual_url != url:
        print(f"    跳转到: {actual_url}")
    
    try:
        response = requests.get(actual_url)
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
    print("完整下载原神魔神任务页面")
    print("=" * 60)
    
    # 获取所有任务
    all_quests = get_all_archon_quests()
    
    # 统计
    total_quests = sum(len(quests) for quests in all_quests.values())
    print(f"\n准备下载 {len(all_quests)} 个章节，共 {total_quests} 个任务")
    
    success_count = 0
    failed_quests = []
    
    # 遍历每个章节
    for chapter_name, quests in all_quests.items():
        print(f"\n[{chapter_name}] ({len(quests)} 个任务)")
        
        for quest_idx, (quest_name, quest_url) in enumerate(quests, 1):
            print(f"  [{quest_idx}/{len(quests)}] {quest_name}")
            
            if download_quest(quest_url, quest_name, chapter_name, output_dir):
                success_count += 1
            else:
                failed_quests.append(f"{chapter_name}/{quest_name}")
            
            time.sleep(0.5)  # 避免请求过快
    
    # 输出总结
    print("\n" + "=" * 60)
    print(f"下载完成!")
    print(f"成功: {success_count}/{total_quests}")
    
    if failed_quests:
        print(f"\n失败的任务 ({len(failed_quests)}):")
        for quest in failed_quests[:10]:
            print(f"  - {quest}")
        if len(failed_quests) > 10:
            print(f"  ... 还有 {len(failed_quests) - 10} 个")
    
    # 显示目录结构
    print("\n最终目录结构:")
    for chapter_dir in sorted(output_dir.iterdir()):
        if chapter_dir.is_dir():
            quest_files = list(chapter_dir.glob("*.html"))
            if quest_files:
                print(f"  {chapter_dir.name}/ ({len(quest_files)} 个文件)")
                for file in sorted(quest_files)[:3]:
                    print(f"    - {file.name}")
                if len(quest_files) > 3:
                    print(f"    ... 还有 {len(quest_files) - 3} 个文件")

if __name__ == "__main__":
    main()