# 原神传说任务对话提取工具

从 bilibili wiki 下载并提取原神传说任务页面中的对话文本。

## 项目功能

- 批量下载所有角色传说任务页面（51个）
- 提取结构化对话，包含说话人姓名和章节标题
- 保留叙述性描述和任务结构
- 正确处理中文文本和特殊格式
- 自动过滤wiki页头页脚等无关内容

## 使用方法

### 下载传说任务页面
```bash
python download_legend_quests.py
```
从 bilibili wiki 下载所有传说任务HTML页面，使用英文角色名作为文件前缀。

### 提取所有任务对话
```bash
python extract_quest_dialogue.py --all
```

### 提取特定文件对话
```bash
python extract_quest_dialogue.py path/to/quest.html
```

### 显示示例输出
```bash
python extract_quest_dialogue.py --all --sample
```

## 输出说明

提取的对话保存在 `legend_quests/extracted_dialogues/` 目录，文件名格式为 `CharacterName_quest_dialogue.txt`。

每个文件包含：
- 章节标题（如 `### 1.1.前往千手百眼神像`）
- 角色对话（格式：`角色名：对话内容`）
- 叙述性描述文本
- 玩家选项（标记为 `旅行者（选项）：`）

## 文件结构

```
genshin_bg/
├── download_legend_quests.py      # 下载脚本
├── extract_quest_dialogue.py      # 对话提取脚本
├── legend_quests/                  # 下载的HTML文件（51个）
│   └── extracted_dialogues/       # 提取的对话文本文件
├── .gitignore
└── README.md
```

## 技术细节

### 对话提取逻辑
- 优先查找 `sectionMain` div 作为主要内容区
- 处理多种HTML结构：
  - `plotFrame` - 互动对话框
  - `ys-collapse-content` - 可折叠内容
  - `h2/h3/h4` - 章节标题
  - `font` 标签 - 叙述文本
- 自动分离同一行的多个说话人对话
- 正确处理 `<br/>` 标签作为换行符

### 过滤规则
自动过滤以下wiki相关内容：
- 页头信息（旅行者酒馆、CC BY-NC-SA等）
- 页脚信息（皖ICP证、更新日期等）
- 导航元素（WIKI功能、目录等）

## 依赖

- Python 3.x
- BeautifulSoup4
- requests

## 注意事项

- 部分任务页面可能因wiki更新而需要调整提取逻辑
- 如遇到新的HTML结构，可能需要更新提取规则