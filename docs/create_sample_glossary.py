"""
create_sample_glossary.py
샘플 용어집 Excel 파일(docs/glossary.xlsx) 생성 스크립트.
"""
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("pip install openpyxl 후 재실행하세요.")
    sys.exit(1)

TERMS = [
    # source,    ko,      ja,            en,            zh,       category
    ("드래곤",   "드래곤", "ドラゴン",     "Dragon",      "龙",     "몬스터"),
    ("마법사",   "마법사", "魔法使い",     "Mage",        "法师",    "직업"),
    ("기사",     "기사",   "騎士",         "Knight",      "骑士",    "직업"),
    ("검사",     "검사",   "剣士",         "Swordsman",   "剑士",    "직업"),
    ("궁수",     "궁수",   "弓使い",       "Archer",      "弓箭手",  "직업"),
    ("성기사",   "성기사", "聖騎士",       "Paladin",     "圣骑士",  "직업"),
    ("인벤토리", "인벤토리","インベントリ","Inventory",   "背包",    "UI"),
    ("장착",     "장착",   "装備",         "Equip",       "装备",    "UI"),
    ("강화",     "강화",   "強化",         "Enhance",     "强化",    "UI"),
    ("합성",     "합성",   "合成",         "Fuse",        "合成",    "UI"),
    ("길드",     "길드",   "ギルド",       "Guild",       "公会",    "시스템"),
    ("레이드",   "레이드", "レイド",       "Raid",        "副本",    "콘텐츠"),
    ("던전",     "던전",   "ダンジョン",   "Dungeon",     "地下城",  "콘텐츠"),
    ("보스",     "보스",   "ボス",         "Boss",        "BOSS",    "몬스터"),
    ("아이템",   "아이템", "アイテム",     "Item",        "道具",    "공통"),
    ("골드",     "골드",   "ゴールド",     "Gold",        "金币",    "재화"),
    ("다이아",   "다이아", "ダイヤ",       "Diamond",     "钻石",    "재화"),
    ("스킬",     "스킬",   "スキル",       "Skill",       "技能",    "전투"),
    ("궁극기",   "궁극기", "必殺技",       "Ultimate",    "终极技能","전투"),
    ("패시브",   "패시브", "パッシブ",     "Passive",     "被动",    "전투"),
    ("쿨타임",   "쿨타임", "クールタイム", "Cooldown",    "冷却时间","전투"),
    ("공격력",   "공격력", "攻撃力",       "ATK",         "攻击力",  "스탯"),
    ("방어력",   "방어력", "防御力",       "DEF",         "防御力",  "스탯"),
    ("체력",     "체력",   "HP",           "HP",          "生命值",  "스탯"),
    ("마나",     "마나",   "MP",           "MP",          "魔力",    "스탯"),
]

OUT = Path(__file__).parent / "glossary.xlsx"

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Glossary"

# 헤더 스타일
hdr_fill  = PatternFill("solid", fgColor="1F4E79")
hdr_font  = Font(color="FFFFFF", bold=True, size=10)
hdr_align = Alignment(horizontal="center", vertical="center")
thin = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"),  bottom=Side(style="thin"),
)

HEADERS = ["source", "ko", "ja", "en", "zh", "category"]
WIDTHS   = [15, 15, 18, 18, 18, 12]

for col, (h, w) in enumerate(zip(HEADERS, WIDTHS), start=1):
    c = ws.cell(row=1, column=col, value=h)
    c.font = hdr_font; c.fill = hdr_fill
    c.alignment = hdr_align; c.border = thin
    ws.column_dimensions[get_column_letter(col)].width = w

ws.row_dimensions[1].height = 22

# 데이터 행
alt_fill = PatternFill("solid", fgColor="EBF3FB")
for row_idx, row_data in enumerate(TERMS, start=2):
    fill = alt_fill if row_idx % 2 == 0 else None
    for col, val in enumerate(row_data, start=1):
        c = ws.cell(row=row_idx, column=col, value=val)
        c.border = thin
        c.alignment = Alignment(horizontal="left", vertical="center")
        if fill:
            c.fill = fill

ws.freeze_panes = "A2"
wb.save(str(OUT))
print(f"✅ 샘플 용어집 생성 완료: {OUT}  ({len(TERMS)}개 용어)")
