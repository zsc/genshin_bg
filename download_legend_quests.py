#!/usr/bin/env python3
import requests
import time
import os
from pathlib import Path

# Character name mapping (Chinese to English)
character_mapping = {
    "安柏": "Amber",
    "凯亚": "Kaeya", 
    "丽莎": "Lisa",
    "雷泽": "Razor",
    "迪卢克": "Diluc",
    "可莉": "Klee",
    "琴": "Jean",
    "温迪": "Venti",
    "莫娜": "Mona",
    "阿贝多": "Albedo",
    "优菈": "Eula",
    "香菱": "Xiangling",
    "行秋": "Xingqiu",
    "达达利亚": "Tartaglia",
    "钟离": "Zhongli",
    "甘雨": "Ganyu",
    "魈": "Xiao",
    "胡桃": "HuTao",
    "夜兰": "Yelan",
    "白术": "Baizhu",
    "闲云": "Xianyun",
    "神里绫华": "KamisatoAyaka",
    "宵宫": "Yoimiya",
    "雷电将军": "RaidenShogun",
    "珊瑚宫心海": "SangonomiyaKokomi",
    "荒泷一斗": "AratakiItto",
    "八重神子": "YaeMiko",
    "神里绫人": "KamisatoAyato",
    "枫原万叶": "KaedeharaKazuha",
    "提纳里": "Tighnari",
    "妮露": "Nilou",
    "赛诺": "Cyno",
    "纳西妲": "Nahida",
    "艾尔海森": "Alhaitham",
    "迪希雅": "Dehya",
    "林尼": "Lyney",
    "那维莱特": "Neuvillette",
    "莱欧斯利": "Wriothesley",
    "芙宁娜": "Furina",
    "娜维娅": "Navia",
    "千织": "Chiori",
    "阿蕾奇诺": "Arlecchino",
    "克洛琳德": "Clorinde",
    "希格雯": "Sigewinne",
    "艾梅莉埃": "Emilie",
    "穆拉塔": "Murata",
    "基尼奇": "Kinich",
    "玛拉妮": "Mualani",
    "卡齐娜": "Kachina",
    "恰斯卡": "Chasca",
    "希诺宁": "Xilonen",
    "欧洛伦": "Ororon",
    "奇塔莉": "Citlali",
    "梦见月瑞希": "Mavuika"
}

# Quest URLs (character -> quest paths)
quest_urls = {
    "安柏": ["风、勇气和翅膀"],
    "凯亚": ["海盗秘宝"],
    "丽莎": ["麻烦的工作"],
    "雷泽": ["卢皮卡的意义"],
    "迪卢克": ["暗夜英雄的不在场证明"],
    "可莉": ["真正的宝物"],
    "琴": ["骑士团长的一日假期"],
    "温迪": ["若你困于无风之地"],
    "莫娜": ["在此世的星空之外"],
    "阿贝多": ["旅行者观察报告"],
    "优菈": ["浪花不再归海"],
    "香菱": ["蒙德食遇之旅"],
    "行秋": ["江湖不问出处"],
    "达达利亚": ["独眼小宝总动员"],
    "钟离": ["盐花", "匪石"],
    "甘雨": ["云之海，人之海"],
    "魈": ["槐柯胡蝶，傩佑之梦"],
    "胡桃": ["奈何蝶飞去"],
    "夜兰": ["棋生断处"],
    "白术": ["「医心」"],
    "闲云": ["闲鹤之章"],
    "神里绫华": ["鹤与白兔的诉说"],
    "宵宫": ["如梦如电的隽永", "拾星之旅"],
    "雷电将军": ["影照浮世风流", "须臾百梦"],
    "珊瑚宫心海": ["兵戈梦去，春草如茵"],
    "荒泷一斗": ["赤金魂"],
    "八重神子": ["鸣神御祓祈愿祭"],
    "神里绫人": ["梧桐一叶落"],
    "枫原万叶": ["陌野不识故人"],
    "梦见月瑞希": ["食梦者的忧郁"],
    "提纳里": ["没有答案的课题"],
    "妮露": ["致智慧者"],
    "赛诺": ["沉沙归寂", "守诺者"],
    "纳西妲": ["余温", "归乡"],
    "艾尔海森": ["乌合的虚像"],
    "迪希雅": ["「狮之血」"],
    "林尼": ["被遗忘的怪盗"],
    "那维莱特": ["往日留痕"],
    "莱欧斯利": ["于怨嗟之地重生"],
    "芙宁娜": ["「水的女儿」"],
    "娜维娅": ["共渡潮落"],
    "千织": ["当他们谈起今夜"],
    "阿蕾奇诺": ["炉火熄灭之际"],
    "克洛琳德": ["公正的裁决与选择"],
    "希格雯": ["绮想秘境"],
    "艾梅莉埃": ["芳香万里"],
}

def download_page(url, filename):
    """Download a page and save it as HTML"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        print(f"✓ Downloaded: {filename}")
        return True
    except Exception as e:
        print(f"✗ Failed to download {url}: {e}")
        return False

def main():
    base_url = "https://wiki.biligame.com/ys/"
    output_dir = Path("/Users/georgezhou/Downloads/genshin_bg/legend_quests")
    output_dir.mkdir(exist_ok=True)
    
    total = 0
    success = 0
    
    for chinese_name, quest_paths in quest_urls.items():
        english_name = character_mapping.get(chinese_name, chinese_name)
        
        for idx, quest_path in enumerate(quest_paths):
            # Create filename
            if len(quest_paths) > 1:
                filename = f"{english_name}_quest_{idx+1}.html"
            else:
                filename = f"{english_name}_quest.html"
            
            filepath = output_dir / filename
            url = base_url + quest_path
            
            print(f"Downloading {chinese_name} - {quest_path}...")
            if download_page(url, filepath):
                success += 1
            total += 1
            
            # Be polite to the server
            time.sleep(1)
    
    print(f"\nDownload complete: {success}/{total} pages downloaded successfully")

if __name__ == "__main__":
    main()