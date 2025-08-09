#!/usr/bin/env python3
"""
提取魔神任务对话
基于传说任务提取脚本的经验
"""

import sys
from bs4 import BeautifulSoup, NavigableString
import re
from pathlib import Path
import argparse

def clean_text(text):
    """清理文本，移除多余空格和特殊字符"""
    if not text:
        return ""
    # 移除图标占位符和多余空格
    text = re.sub(r'[\xa0\u00a0]+', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def should_skip_text(text):
    """检查是否是需要跳过的wiki页头页脚内容"""
    skip_patterns = [
        '旅行者酒馆',
        'CC BY-NC-SA',
        'CC BY',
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
        '编辑'
    ]
    
    for pattern in skip_patterns:
        if pattern in text:
            return True
    return False

def split_dialogue_by_speakers(text):
    """分离同一行的多个说话人对话"""
    # 匹配说话人名称（中文字符，可能带中间点）后跟冒号
    speakers = re.findall(r'[\u4e00-\u9fff]+[·]?[\u4e00-\u9fff]*[：:]', text)
    
    if len(speakers) <= 1:
        return [text]  # 无需分离
    
    # 按说话人模式分割，保留分隔符
    parts = re.split(r'([\u4e00-\u9fff]+[·]?[\u4e00-\u9fff]*[：:])', text)
    
    result = []
    for i in range(1, len(parts), 2):
        if i < len(parts) - 1:
            speaker = parts[i]
            dialogue = parts[i + 1].strip()
            if dialogue:
                result.append(speaker + dialogue)
    
    return result if result else [text]

def extract_structured_dialogue(html_file):
    """从魔神任务HTML提取结构化对话"""
    
    with open(html_file, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')
    
    results = []
    
    # 获取主要内容区域
    main_content = soup.find('div', class_='sectionMain')
    if not main_content:
        # 尝试其他可能的内容区域
        main_content = soup.find('div', id='bodyContent')
        if not main_content:
            main_content = soup.find('div', class_='mw-parser-output')
            if not main_content:
                main_content = soup
    
    # 处理所有内容元素
    for elem in main_content.descendants:
        if elem.name in ['h2', 'h3', 'h4']:
            header_text = elem.get_text(strip=True)
            # 跳过导航标题
            if 'WIKI功能' in header_text or '目录' in header_text or not header_text:
                continue
                
            # 添加章节标题
            if elem.name == 'h2':
                results.append(f"\n## {header_text}")
            elif elem.name == 'h3':
                results.append(f"\n### {header_text}")
            elif elem.name == 'h4':
                results.append(f"\n#### {header_text}")
                
        elif elem.name == 'div':
            # 检查特殊说明（独立div）
            if elem.parent and elem.parent.name in ['div', 'body'] and not elem.get('class'):
                div_text = elem.get_text(strip=True)
                if div_text and ('游戏内没有对话' in div_text or '可能为过场' in div_text):
                    if div_text not in results:
                        results.append(div_text)
            
            # 检查可折叠内容区域
            if 'ys-collapse-content' in elem.get('class', []):
                # 提取可折叠区域的所有对话
                for p in elem.find_all('p'):
                    # 处理p标签内容，保留br作为换行
                    lines = []
                    current_line = []
                    
                    for child in p.children:
                        if isinstance(child, NavigableString):
                            text = clean_text(str(child))
                            if text:
                                current_line.append(text)
                        elif child.name == 'br':
                            # 遇到br标签，保存当前行并开始新行
                            if current_line:
                                lines.append(''.join(current_line))
                                current_line = []
                        else:
                            text = clean_text(child.get_text())
                            if text:
                                current_line.append(text)
                    
                    # 不要忘记最后一行
                    if current_line:
                        lines.append(''.join(current_line))
                    
                    # 添加每一行到结果
                    for line in lines:
                        if line.strip() and line not in results and not should_skip_text(line):
                            results.append(line)
                
                # 获取可能在p标签外的直接文本内容
                for content in elem.contents:
                    if isinstance(content, NavigableString):
                        text = clean_text(str(content))
                        if text and text not in results and not any(text in r for r in results[-5:] if r) and not should_skip_text(text):
                            results.append(text)
            
            # 检查plotFrame对话框
            if 'plotFrame' in elem.get('class', []):
                # 获取对话选项（玩家选择）
                options = elem.find_all('div', class_='plotOptions')
                for option in options:
                    text = clean_text(option.get_text())
                    if text:
                        results.append(f"旅行者（选项）：{text}")
                
                # 获取content divs（响应）
                contents = elem.find_all('div', class_='content')
                for content in contents:
                    if content.get_text(strip=True):
                        # 检查是否有p标签 - 特殊处理它们
                        p_tags = content.find_all('p')
                        if p_tags:
                            for p in p_tags:
                                # 处理p标签内容，保留br作为换行
                                lines = []
                                current_line = []
                                
                                for child in p.children:
                                    if isinstance(child, NavigableString):
                                        text = clean_text(str(child))
                                        if text:
                                            current_line.append(text)
                                    elif child.name == 'br':
                                        if current_line:
                                            lines.append(''.join(current_line))
                                            current_line = []
                                    else:
                                        text = clean_text(child.get_text())
                                        if text:
                                            current_line.append(text)
                                
                                if current_line:
                                    lines.append(''.join(current_line))
                                
                                for line in lines:
                                    if line.strip() and line not in results and not should_skip_text(line):
                                        results.append(line)
                        
                        # 处理不在p标签中的直接内容
                        for child in content.children:
                            if isinstance(child, NavigableString):
                                text = clean_text(str(child))
                                if text and text not in ['—', '——'] and text not in results and not should_skip_text(text):
                                    # 检查是否包含多个说话人在一行
                                    split_lines = split_dialogue_by_speakers(text)
                                    for line in split_lines:
                                        if line not in results and not should_skip_text(line):
                                            results.append(line)
                            elif child.name not in ['p', 'br', 'hr', 'span']:
                                text = clean_text(child.get_text())
                                if text and text not in ['—', '——'] and text not in results and not should_skip_text(text):
                                    split_lines = split_dialogue_by_speakers(text)
                                    for line in split_lines:
                                        if line not in results and not should_skip_text(line):
                                            results.append(line)
                            elif child.name == 'span':
                                text = clean_text(child.get_text())
                                if text and '::' not in text and text not in results and not should_skip_text(text):
                                    split_lines = split_dialogue_by_speakers(text)
                                    for line in split_lines:
                                        if line not in results and not should_skip_text(line):
                                            results.append(line)
        
        elif elem.name == 'font':
            # 提取font标签中的叙述文本
            text = elem.get_text(strip=True)
            if text and text not in results and not any(text in r for r in results[-5:] if r) and not should_skip_text(text):
                results.append(text)
        
        elif elem.name == 'li':
            # 从列表项获取对话
            text = clean_text(elem.get_text())
            if text and ('：' in text or '：' in text) and not should_skip_text(text):
                if text not in results and not any(text in r for r in results[-10:] if r):
                    results.append(text)
        
        elif elem.name == 'p':
            # 检查段落中的对话和叙述
            text = clean_text(elem.get_text())
            if text and (('：' in text or '：' in text) or (elem.parent and 'ys-collapse' in elem.parent.get('class', []))) and not should_skip_text(text):
                if text not in results:
                    # 检查是否包含多个说话人在一行
                    split_lines = split_dialogue_by_speakers(text)
                    for line in split_lines:
                        if line not in results and not should_skip_text(line):
                            results.append(line)
    
    # 去重并保持顺序，同时最终过滤
    seen = set()
    unique_results = []
    for item in results:
        if item not in seen and not should_skip_text(item):
            seen.add(item)
            unique_results.append(item)
    
    return unique_results

def process_single_file(html_file, show_sample=True):
    """处理单个HTML文件并提取对话"""
    if not Path(html_file).exists():
        print(f"文件不存在: {html_file}")
        return False
    
    dialogues = extract_structured_dialogue(html_file)
    
    # 创建输出目录
    output_dir = Path(html_file).parent / "extracted_dialogues"
    output_dir.mkdir(exist_ok=True)
    
    # 输出对话
    output_file = Path(html_file).stem + "_dialogue.txt"
    output_path = output_dir / output_file
    
    with open(output_path, 'w', encoding='utf-8') as f:
        for line in dialogues:
            f.write(line + '\n')
    
    print(f"[{Path(html_file).stem}] 提取了 {len(dialogues)} 行 -> {output_path.name}")
    
    if show_sample:
        # 显示前30行作为示例
        print("\n=== 前30行 ===")
        for i, line in enumerate(dialogues[:30], 1):
            print(f"{line}")
    
    return True

def process_act_dialogues(chapter_dir, act_name):
    """处理一个幕的所有对话（包括主文件和子任务）"""
    act_file = chapter_dir / f"{act_name}.html"
    
    if not act_file.exists():
        return []
    
    all_dialogues = []
    
    # 读取主文件内容，检查是否包含"详细任务内容，请查阅页面"
    with open(act_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 如果主文件包含"详细任务内容，请查阅页面"，说明需要使用子任务
    if re.search(r'详细任务内容，请查阅页面', content):
        # 需要使用子任务
        act_dir = chapter_dir / act_name
        if act_dir.exists() and act_dir.is_dir():
            # 有子任务目录，获取所有子任务文件
            subtask_files = sorted(act_dir.glob("*.html"))
            if subtask_files:
                # 有子任务文件，使用子任务内容
                print(f"  {act_name}: 找到 {len(subtask_files)} 个子任务")
                all_dialogues.append(f"# {act_name}")
                
                for subtask_file in subtask_files:
                    subtask_name = subtask_file.stem
                    subtask_dialogues = extract_structured_dialogue(subtask_file)
                    if subtask_dialogues:
                        all_dialogues.append(f"\n## {subtask_name}")
                        all_dialogues.extend(subtask_dialogues)
                        print(f"    - {subtask_name}: {len(subtask_dialogues)} 行")
                
                return all_dialogues
            else:
                print(f"  {act_name}: 需要子任务但未找到子任务文件")
                return []
        else:
            print(f"  {act_name}: 需要子任务但未找到子任务目录")
            return []
    
    # 主文件不包含"详细任务内容，请查阅页面"，直接从主文件提取
    main_dialogues = extract_structured_dialogue(act_file)
    all_dialogues = main_dialogues
    print(f"  {act_name}: 从主文件提取 {len(main_dialogues)} 行")
    
    return all_dialogues

def process_chapter(chapter_dir):
    """处理一个章节的所有幕"""
    chapter_name = chapter_dir.name
    print(f"\n处理章节: {chapter_name}")
    
    # 创建章节对话输出目录
    output_dir = chapter_dir / "dialogues_by_act"
    output_dir.mkdir(exist_ok=True)
    
    # 查找所有幕文件
    act_files = []
    for html_file in chapter_dir.glob("*.html"):
        filename = html_file.stem
        if any(keyword in filename for keyword in ['第一幕', '第二幕', '第三幕', '第四幕', '第五幕', '第六幕', '序幕']):
            act_files.append(filename)
    
    # 处理特殊情况（整章合并的文件）
    if not act_files:
        # 可能是像"流沙如泪的神殿"这样的单独任务
        for html_file in chapter_dir.glob("*.html"):
            act_files.append(html_file.stem)
    
    act_files.sort()
    
    for act_name in act_files:
        dialogues = process_act_dialogues(chapter_dir, act_name)
        
        if dialogues:
            # 保存对话
            output_file = output_dir / f"{act_name}_对话.txt"
            with open(output_file, 'w', encoding='utf-8') as f:
                for line in dialogues:
                    f.write(line + '\n')
            print(f"  保存: {output_file.name} ({len(dialogues)} 行)")
    
    return len(act_files)

def process_directory(directory_path, show_sample=False):
    """处理archon_quests目录，按章节-幕组织对话"""
    dir_path = Path(directory_path)
    if not dir_path.exists():
        print(f"目录不存在: {directory_path}")
        return
    
    print("=" * 60)
    print("按章节-幕组织魔神任务对话")
    print("=" * 60)
    
    # 遍历所有章节目录
    chapter_dirs = [d for d in dir_path.iterdir() if d.is_dir()]
    chapter_dirs.sort()
    
    total_acts = 0
    for chapter_dir in chapter_dirs:
        if not any(skip in chapter_dir.name for skip in ['extracted_dialogues', 'dialogues_by_act']):
            acts_count = process_chapter(chapter_dir)
            total_acts += acts_count
    
    print("\n" + "=" * 60)
    print(f"处理完成！共处理 {len(chapter_dirs)} 个章节，{total_acts} 个幕")
    
    # 显示统计
    print("\n各章节整理结果:")
    for chapter_dir in chapter_dirs:
        if not any(skip in chapter_dir.name for skip in ['extracted_dialogues', 'dialogues_by_act']):
            dialogue_dir = chapter_dir / "dialogues_by_act"
            if dialogue_dir.exists():
                dialogue_files = list(dialogue_dir.glob("*.txt"))
                if dialogue_files:
                    total_lines = sum(len(open(f, 'r', encoding='utf-8').readlines()) for f in dialogue_files)
                    print(f"  {chapter_dir.name}: {len(dialogue_files)} 个幕文件，共 {total_lines} 行对话")

def main():
    parser = argparse.ArgumentParser(description='提取原神魔神任务对话')
    parser.add_argument('files', nargs='*', help='要处理的HTML文件（如果没有，处理archon_quests目录）')
    parser.add_argument('--all', action='store_true', help='处理archon_quests/中的所有HTML文件')
    parser.add_argument('--sample', action='store_true', help='显示每个文件的示例输出')
    
    args = parser.parse_args()
    
    if args.all or (not args.files):
        # 处理archon_quests目录中的所有HTML文件
        quest_dir = Path("/Users/georgezhou/Downloads/genshin_bg/archon_quests")
        process_directory(quest_dir, show_sample=args.sample)
    
    elif args.files:
        # 处理指定的文件
        for file_path in args.files:
            process_single_file(file_path, show_sample=True)

if __name__ == "__main__":
    main()