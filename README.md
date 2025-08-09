# Genshin Impact Legend Quest Dialogue Extractor

A Python tool to download and extract dialogue from Genshin Impact legend quest pages from the bilibili wiki.

## Features

- Downloads all character legend quest pages from the bilibili Genshin wiki
- Extracts structured dialogue with speaker names and section headers
- Preserves narrative descriptions and quest structure
- Properly handles Chinese text and special formatting

## Usage

### Download quest pages
```bash
python download_legend_quests.py
```

### Extract dialogue from all quest files
```bash
python extract_quest_dialogue.py --all
```

### Extract dialogue from specific files
```bash
python extract_quest_dialogue.py path/to/quest.html
```

### Show sample output
```bash
python extract_quest_dialogue.py --all --sample
```

## Output

Extracted dialogues are saved to `legend_quests/extracted_dialogues/` with filenames like `CharacterName_quest_dialogue.txt`.

Each file contains:
- Section headers (h2, h3, h4) preserved as markdown
- Speaker names with their dialogue
- Narrative descriptions
- Player dialogue choices marked as "旅行者（选项）"

## File Structure

```
genshin_bg/
├── download_legend_quests.py    # Main download script
├── extract_quest_dialogue.py    # Dialogue extraction script
├── legend_quests/               # Downloaded HTML files
│   └── extracted_dialogues/    # Extracted dialogue text files
└── .gitignore
```