#!/usr/bin/env python3
"""
清理魔神任务目录，移除非任务文件
"""

from pathlib import Path
import shutil

def is_quest_file(filename):
    """判断是否是任务文件"""
    # 非任务关键词（角色、材料、武器等）
    non_quest_keywords = [
        # 材料类
        '精锻用', '碎星铁矿', '秘华石', '千奇核心', '仙家符箓',
        '甜甜花酿鸡', '提瓦特煎蛋', '冒险阅历', '角色经验',
        '魔术口袋', '星间之泪', '金蔷薇种子', '水晶块', '夜泊石',
        '的指引', '的教导', '的哲学',  # 天赋材料
        '交易资金袋', '交易现场画片',  # 任务道具
        # 武器类
        '旅行剑', '反曲弓', '初始之翼', 
        # 书籍/道具类
        '旅行日志', '流浪者的足迹', '异世界行记', 
        # 角色名（单独的角色页面）
        '派蒙', '凝光', '申鹤', '白术', '魈', '七七', '北斗', 
        '刻晴', '行秋', '云堇', '留云借风真君', '烟绯', '夜兰',
        '荒泷一斗', '久岐忍', '纳西妲', '流浪者', '芙宁娜',
        '那维莱特', '莱欧斯利', '琳妮特', '林尼', '菲米尼',
        '克洛琳德', '夏洛蒂', '娜维娅', '希格雯', '阿蕾奇诺',
        '迪希雅', '达达利亚', '莫娜', '丝柯克',
        # NPC名
        '安托万', '薇娜', '伽拉蒂雅', '奥格劳', '莱克图尔',
        '伊丝黛莱', '约里奥', '伊莉米娅', '埃斯蒙德', '肯特',
        '沃恩', '埃塞尔雷德', '玛维斯', '翠斯塔', '莫莉',
        '西尔弗', '迈勒斯', '莫莱妮', '塞德娜', '吉沃尼',
        '贝妮蒂', '玫莉莎', '埃松', '约莲妮', '瑞安维尔',
        '黛丝蕾', '伊莎朵', '维钦佐', '阿凡', '赛芭',
        '阿桂', '百闻', '阿旭', '老章', '明俊', '朱陶',
        '丹羽', '亚卡巴', '泽田', '泽维尔', '古田', '宏达',
        '天目十五', '桂木', '御舆长正', '伊萨克',
        # 更多NPC
        '塞琉斯', '沃特玲', '海芭夏', '艾琳', '迪奥娜',
        '博来', '杜拉夫', '玛格丽特', '查尔斯', '霍夫曼',
        # 其他
        '公子的「神之眼」', '「女士」', '「新生活的开始」'
    ]
    
    # 任务相关关键词
    quest_keywords = [
        '天地万象', '为了没有眼泪', '巨龙与自由', '捕风',
        '独舞者', '罪人舞步旋', '白露与黑潮', '献给某人',
        '风起鹤归', '危途疑踪', '倾落伽蓝', '第一章', '第二章',
        '第三章', '第四章', '序章', '间章', '幕切'
    ]
    
    # 检查是否包含非任务关键词
    for keyword in non_quest_keywords:
        if keyword in filename:
            return False
    
    # 检查是否包含任务关键词
    for keyword in quest_keywords:
        if keyword in filename:
            return True
    
    # 默认保留（可能是任务文件）
    return True

def clean_directory(base_dir):
    """清理目录中的非任务文件"""
    base_path = Path(base_dir)
    removed_files = []
    kept_files = []
    
    for chapter_dir in base_path.iterdir():
        if chapter_dir.is_dir():
            for file in chapter_dir.glob("*.html"):
                if not is_quest_file(file.stem):
                    removed_files.append(str(file.relative_to(base_path)))
                    file.unlink()  # 删除文件
                else:
                    kept_files.append(str(file.relative_to(base_path)))
    
    return removed_files, kept_files

def main():
    base_dir = "/Users/georgezhou/Downloads/genshin_bg/archon_quests"
    
    print("=" * 60)
    print("清理魔神任务目录")
    print("=" * 60)
    
    removed_files, kept_files = clean_directory(base_dir)
    
    print(f"\n删除了 {len(removed_files)} 个非任务文件")
    if removed_files and len(removed_files) <= 20:
        print("\n删除的文件:")
        for file in removed_files[:20]:
            print(f"  - {file}")
        if len(removed_files) > 20:
            print(f"  ... 还有 {len(removed_files) - 20} 个文件")
    
    print(f"\n保留了 {len(kept_files)} 个任务文件")
    
    # 显示清理后的目录结构
    print("\n清理后的目录结构:")
    base_path = Path(base_dir)
    for chapter_dir in sorted(base_path.iterdir()):
        if chapter_dir.is_dir():
            quest_files = list(chapter_dir.glob("*.html"))
            if quest_files:
                print(f"  {chapter_dir.name}/ ({len(quest_files)} 个文件)")
                # 显示前几个文件名
                for file in sorted(quest_files)[:3]:
                    print(f"    - {file.name}")
                if len(quest_files) > 3:
                    print(f"    ... 还有 {len(quest_files) - 3} 个文件")

if __name__ == "__main__":
    main()