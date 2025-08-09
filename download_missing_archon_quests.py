#!/usr/bin/env python3
"""
下载缺失的魔神任务页面
根据实际的wiki页面URL进行修正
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

def download_quest(url, quest_name, output_dir):
    """下载单个任务页面"""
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
    output_dir = Path("/Users/georgezhou/Downloads/genshin_bg/archon_quests")
    output_dir.mkdir(exist_ok=True)
    
    # 修正后的URL列表
    missing_quests = {
        # 序章
        "为了没有眼泪的明天": "https://wiki.biligame.com/ys/为了没有眼泪的明天",
        "巨龙与自由之歌": "https://wiki.biligame.com/ys/巨龙与自由之歌",
        
        # 第一章
        "我们终将重逢": "https://wiki.biligame.com/ys/我们终将重逢",
        
        # 第二章  
        "振袖秋风问红叶": "https://wiki.biligame.com/ys/振袖秋风问红叶",
        "不动鸣神，恒常乐土": "https://wiki.biligame.com/ys/不动鸣神，恒常乐土",
        "回响渊底的安魂曲": "https://wiki.biligame.com/ys/回响渊底的安魂曲",
        
        # 第三章
        "千朵玫瑰带来的黎明": "https://wiki.biligame.com/ys/千朵玫瑰带来的黎明",
        "赤土之王与三朝圣者": "https://wiki.biligame.com/ys/赤土之王与三朝圣者",
        "迷失者与呼唤之声": "https://wiki.biligame.com/ys/迷失者与呼唤之声",
        "月升之章": "https://wiki.biligame.com/ys/月升之章",
        "阿佉罗迦的葬礼之歌": "https://wiki.biligame.com/ys/阿佉罗迦的葬礼之歌",
        "有生灵的籽实": "https://wiki.biligame.com/ys/有生灵的籽实",
        
        # 第四章
        "白露与黑潮的序诗": "https://wiki.biligame.com/ys/白露与黑潮的序诗",
        "独舞者的序幕": "https://wiki.biligame.com/ys/独舞者的序幕",
        "罪人舞步旋": "https://wiki.biligame.com/ys/罪人舞步旋",
        "致水神，致正义": "https://wiki.biligame.com/ys/致水神，致正义",
        "灾厄的预演": "https://wiki.biligame.com/ys/灾厄的预演",
        "逆位的启示": "https://wiki.biligame.com/ys/逆位的启示",
        "一场本就无罪的欺瞒": "https://wiki.biligame.com/ys/一场本就无罪的欺瞒",
        "末日亦有明灯": "https://wiki.biligame.com/ys/末日亦有明灯",
        "审判舞台的谢幕": "https://wiki.biligame.com/ys/审判舞台的谢幕",
        "流血应该结束": "https://wiki.biligame.com/ys/流血应该结束",
        
        # 第五章
        "烈火的薪传": "https://wiki.biligame.com/ys/烈火的薪传",
        "虹的轨迹，苍的山道": "https://wiki.biligame.com/ys/虹的轨迹，苍的山道",
        "赋叙曲的尾声": "https://wiki.biligame.com/ys/赋叙曲的尾声",
        
        # 间章
        "红叶和明霄": "https://wiki.biligame.com/ys/红叶和明霄",
        "平危之人": "https://wiki.biligame.com/ys/平危之人",
        "千年古岩，不动如山": "https://wiki.biligame.com/ys/千年古岩，不动如山",
        "殊途同心": "https://wiki.biligame.com/ys/殊途同心",
        "百闻不如一剑": "https://wiki.biligame.com/ys/百闻不如一剑",
        "风涛岁月间": "https://wiki.biligame.com/ys/风涛岁月间",
        "幽铃深谷之中": "https://wiki.biligame.com/ys/幽铃深谷之中",
        "虎跃岩壑苍茫中": "https://wiki.biligame.com/ys/虎跃岩壑苍茫中",
        "昔日映霜之花": "https://wiki.biligame.com/ys/昔日映霜之花",
        "化尘归曾憎恨的故里": "https://wiki.biligame.com/ys/化尘归曾憎恨的故里"
    }
    
    print("=" * 50)
    print("开始下载缺失的魔神任务页面")
    print("=" * 50)
    print(f"\n准备下载 {len(missing_quests)} 个任务")
    
    success_count = 0
    failed_quests = []
    
    for i, (quest_name, url) in enumerate(missing_quests.items(), 1):
        print(f"\n[{i}/{len(missing_quests)}] 处理: {quest_name}")
        
        if download_quest(url, quest_name, output_dir):
            success_count += 1
        else:
            failed_quests.append(quest_name)
        
        time.sleep(0.5)
    
    print("\n" + "=" * 50)
    print(f"下载完成! 成功: {success_count}/{len(missing_quests)}")
    
    if failed_quests:
        print(f"\n失败的任务 ({len(failed_quests)}):")
        for quest in failed_quests:
            print(f"  - {quest}")
    
    print(f"\n文件保存在: {output_dir}")

if __name__ == "__main__":
    main()