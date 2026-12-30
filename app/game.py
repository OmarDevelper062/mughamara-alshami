# -*- coding: utf-8 -*-
"""مغامرة الشامي — لعبة منصات عربية سورية أصلية بـ Pygame.
ملف واحد مكتمل ذاتيًا: لا ملفات خارجية عدا مكتبة pygame.
التحكم: أسهم/A,D مشي، مسافة/W قفز، Shift ركض، P إيقاف، R إعادة، M صوت،
F11 ملء الشاشة، N ملاحظات التحديث، Esc إيقاف مؤقت/رجوع (ولا يخرج من اللعبة).
النافذة قابلة للتكبير.
"""
import json
import math
import os
import random
import struct
import subprocess
import sys
import tempfile
import threading
import urllib.request

import pygame

W, H = 1280, 720
FPS = 60
GRAV = 2200.0
VERSION = "1.4"
UPDATE_INFO_URL = ("https://raw.githubusercontent.com/OmarDevelper062/"
                   "mughamara-alshami/main/version.json")


# ملاحظات التحديث: أضف إصدارًا جديدًا في أول القائمة عند كل تحديث.
PATCH_NOTES = [
    {
        "version": "1.4",
        "title": "إصلاح شكل المتجر",
        "title_en": "Shop layout fixes",
        "items": [
            "إصلاح تداخل الكلام داخل بطاقات المتجر: الاسم والوصف والسعر صار لكل واحد مكانه",
            "إصلاح أزرار أقسام المتجر (الخاصيات والسكنات والثيمات) حتى ما يطلع الكلام برا الزر",
            "شريط خاصيات جديد أثناء اللعب: خانة واضحة لكل خاصية فيها رقم الزر والاسم والعدد، وبتضوي لما تكون مفعّلة",
            "إصلاح تداخل المحفظة واسم المرحلة وعدد الليرات بالشريط العلوي أثناء اللعب",
        ],
        "items_en": [
            "Fixed overlapping text inside shop cards: name, description, and price each have their own space",
            "Fixed the shop section tabs (Powers, Skins, Themes) so text no longer spills out of the buttons",
            "A new powers bar during play: a clear slot for each power with its key, name, and count, lit up while active",
            "Fixed the wallet, level name, and lira count overlapping in the top bar during play",
        ],
    },
    {
        "version": "1.3",
        "title": "متجر الشامي",
        "title_en": "AlShami Shop",
        "items": [
            "متجر جديد داخل اللعبة من زر «المتجر» في القائمة الرئيسية",
            "محفظة ليرات دائمة: الليرات اللي بتجمعها بتنحفظ وبتقدر تصرفها بالمتجر",
            "خاصيات جديدة: قلب إضافي، درع حماية، تجميد الأعداء، مضاعفة الليرات، مغناطيس ليرات، وإنقاذ عند انتهاء القلوب",
            "سكنات للبطل: الشامي الكلاسيكي، البطل، النينجا، والذهبي",
            "ثيمات تغيّر شكل اللعبة: الغروب، الليل، والربيع",
            "استعمل الخاصيات أثناء اللعب بمفاتيح 1 إلى 5، وزر F لتجميد الأعداء",
        ],
        "items_en": [
            "A new in-game shop from the Shop button in the main menu",
            "A permanent lira wallet: liras you collect are saved and can be spent in the shop",
            "New powers: extra heart, protection shield, freeze enemies, double liras, lira magnet, and revive when hearts run out",
            "Hero skins: Classic Shami, Hero, Ninja, and Golden",
            "Themes that change the game look: Sunset, Night, and Spring",
            "Use powers during play with keys 1 to 5, and F to freeze enemies",
        ],
    },
    {
        "version": "1.2",
        "title": "شاشة الإعدادات",
        "title_en": "Settings screen",
        "items": [
            "شاشة إعدادات كاملة من زر Esc أثناء اللعب أو من القائمة الرئيسية",
            "تعديل صوت المؤثرات والموسيقى والكتم، وتبديل اللغة بين العربية والإنجليزية",
            "إعدادات جرافيك: ملء الشاشة وحجم النافذة وجودة الرسم",
            "حفظ كل الإعدادات تلقائيًا لتبقى كما هي عند فتح اللعبة من جديد",
        ],
        "items_en": [
            "A full settings screen from Esc during play or from the main menu",
            "Adjust effects and music volume, mute, and switch between Arabic and English",
            "Graphics settings: fullscreen, window size, and drawing quality",
            "All settings are saved automatically and kept when you reopen the game",
        ],
    },
    {
        "version": "1.1.1",
        "title": "إصلاح زر Esc",
        "title_en": "Esc key fix",
        "items": [
            "إصلاح زر Esc فلا يخرج من اللعبة، بل يوقف مؤقتًا أثناء اللعب ويرجع في القوائم",
            "الخروج من اللعبة صار بزر خروج واضح في القائمة الرئيسية أو إغلاق النافذة",
        ],
        "items_en": [
            "Fixed the Esc key so it no longer quits the game; it pauses during play and goes back in menus",
            "Quitting is now done with a clear Exit button in the main menu or by closing the window",
        ],
    },
    {
        "version": "1.1",
        "title": "دعم اللغة الإنجليزية",
        "title_en": "English language support",
        "items": [
            "دعم اللغة الإنجليزية مع حرية الاختيار بين العربية والإنجليزية من شاشة البداية",
            "حفظ اختيار اللغة تلقائيًا ليبقى كما هو عند إغلاق اللعبة وفتحها من جديد",
            "ترجمة كاملة لكل نصوص الواجهة وملاحظات التحديث",
        ],
        "items_en": [
            "English language support, with free choice between Arabic and English from the start screen",
            "Your language choice is saved automatically and kept when you close and reopen the game",
            "Full translation of all interface text and patch notes",
        ],
    },
    {
        "version": "1.0",
        "title": "الإصدار الأول — إطلاق اللعبة",
        "title_en": "First release — game launch",
        "items": [
            "إطلاق لعبة مغامرة الشامي بثلاث مراحل: أزقة الشام، سوق الحميدية، وقلعة حلب",
            "جمع الليرات الذهبية، وسندويشة الفلافل للحماية، وكاسة الشاي لقلب إضافي",
            "أعداء جدد: جرذان السوق والعقارب والنحل الطائر",
            "مثبّت ويندوز بصفحات تثبيت واختيار مكان التثبيت واختصار سطح المكتب",
            "دعم ملء الشاشة بزر F11 وتكبير النافذة بسحب أطرافها",
            "إصلاح اهتزاز اللاعب وتحسين نعومة الحركة والقفز والكاميرا",
            "تحديث تلقائي داخل اللعبة بزر U عند نزول إصدار جديد",
            "صفحة ملاحظات التحديث لعرض إضافات وإصلاحات كل إصدار",
        ],
        "items_en": [
            "Launch of Mughamara AlShami with three levels: Damascus Alleys, Souq al-Hamidiyah, and Aleppo Citadel",
            "Collect gold liras, a falafel sandwich for protection, and a cup of tea for an extra heart",
            "New enemies: market rats, scorpions, and flying bees",
            "Windows installer with setup pages, install-location choice, and a desktop shortcut",
            "Fullscreen with F11 and a resizable window you can drag by its edges",
            "Fixed player jitter and improved movement, jumping, and camera smoothness",
            "Automatic in-game updates with the U key when a new version is released",
            "Patch notes page showing the additions and fixes in every version",
        ],
    },
]

def _version_tuple(v):
    try:
        return tuple(int(x) for x in str(v).strip().lstrip("v").split("."))
    except ValueError:
        return (0,)


# ---------------------------------------------------------------- اللغات
TEXTS = {
    "ar": {
        "title": "مغامرة الشامي",
        "subtitle": "لعبة منصات عربية سورية",
        "tagline": "اقفز فوق أزقة الشام، واجمع الليرات في سوق الحميدية، ووصل لقلعة حلب",
        "start": "ابدأ اللعب",
        "shop_button": "المتجر",
        "shop_title": "متجر الشامي",
        "wallet": "محفظتك: {coins} ليرة",
        "shop_powers": "الخاصيات",
        "shop_skins": "السكنات",
        "shop_themes": "الثيمات",
        "shop_hint": "الأسهم للاختيار  •  Enter شراء/تفعيل  •  Tab تبديل القسم  •  Esc رجوع",
        "owned": "عندك: {n}",
        "equipped": "مفعّل ✓",
        "equip": "فعّل",
        "buy": "{price} ليرة",
        "not_enough": "ليراتك ما بتكفي!",
        "bought": "اشتريت {name}!",
        "power_heart": "قلب إضافي",
        "power_heart_desc": "زر 1: قلب إضافي أثناء اللعب",
        "power_shield": "درع الحماية",
        "power_shield_desc": "زر 2: درع يحميك من ضربة",
        "power_freeze": "تجميد الأعداء",
        "power_freeze_desc": "زر 3 أو F: يوقف الأعداء 5 ثوانٍ",
        "power_double": "مضاعفة الليرات",
        "power_double_desc": "زر 4: الليرات ضعفين لباقي الجولة",
        "power_magnet": "مغناطيس الليرات",
        "power_magnet_desc": "زر 5: يجذب الليرات 20 ثانية",
        "power_revive": "إنقاذ",
        "power_revive_desc": "قلبين تلقائيًا إذا خلصت قلوبك",
        "skin_classic": "الشامي الكلاسيكي",
        "skin_classic_desc": "الطربوش والصديرية الأصلية",
        "skin_hero": "البطل",
        "skin_hero_desc": "عباية زرقا وحمرا كبطل خارق",
        "skin_ninja": "النينجا",
        "skin_ninja_desc": "لبس أسود وقناع غامض",
        "skin_golden": "الذهبي",
        "skin_golden_desc": "طربوش وصديرية من ذهب",
        "theme_default": "الشام النهارية",
        "theme_default_desc": "سماء كل مرحلة الأصلية",
        "theme_sunset": "الغروب",
        "theme_sunset_desc": "سماء برتقالية دافية",
        "theme_night": "الليل",
        "theme_night_desc": "سماء ليلية وقمر ونجوم",
        "theme_spring": "الربيع",
        "theme_spring_desc": "سماء خضرا منعشة",
        "free": "مجاني",
        "hud_powers": "1 قلب({heart})  2 درع({shield})  3/F تجميد({freeze})  4 مضاعفة({double})  5 مغناطيس({magnet})  إنقاذ({revive})",
        "power_heart_short": "قلب", "power_shield_short": "درع",
        "power_freeze_short": "تجميد", "power_double_short": "مضاعفة",
        "power_magnet_short": "مغناطيس", "power_revive_short": "إنقاذ",
        "power_auto": "تلقائي",
        "revived": "الإنقاذ اشتغل! رجع لك قلبين",
        "frozen": "تجمّد الأعداء!",
        "shield_on": "الدرع مفعّل",
        "double_on": "الليرات صارت ضعفين!",
        "magnet_on": "المغناطيس مفعّل",
        "patch_button": "ملاحظات التحديث",
        "settings_button": "الإعدادات",
        "settings_title": "الإعدادات",
        "resume_button": "متابعة",
        "main_menu_button": "القائمة الرئيسية",
        "sfx_volume": "المؤثرات",
        "music_volume": "الموسيقى",
        "mute": "كتم الصوت",
        "language": "اللغة",
        "fullscreen": "ملء الشاشة",
        "window_size": "حجم النافذة",
        "quality": "جودة الرسم",
        "on": "تشغيل",
        "off": "إيقاف",
        "quality_high": "عالية",
        "quality_low": "منخفضة",
        "settings_hint": "الأسهم للاختيار والتعديل   •   Esc للرجوع",
        "quit_button": "خروج",
        "menu_keys": "Enter للبدء   •   S للمتجر   •   N لملاحظات التحديث   •   L للغة   •   Esc للإعدادات",
        "controls_move": "الأسهم أو A/D للمشي   •   مسافة أو W للقفز   •   Shift للركض",
        "controls_other": "Esc أو P إيقاف مؤقت   •   R إعادة المرحلة   •   M الصوت",
        "controls_screen": "F11 ملء الشاشة   •   كبّر النافذة بسحب أطرافها",
        "update_available": "في تحديث جديد {version}! اضغط U للتحديث",
        "update_downloading": "عم ينزّل التحديث {percent}%",
        "update_error": "فشل تنزيل التحديث، جرّب U مرة ثانية",
        "patch_title": "ملاحظات التحديث",
        "patch_subtitle": "شو الجديد بكل إصدار؟",
        "patch_version": "الإصدار {version} — {title}",
        "patch_scroll": "مرّر بالأسهم أو عجلة الماوس",
        "back": "رجوع",
        "falafel_shield": "حماية الفلافل",
        "pause_title": "إيقاف مؤقت",
        "pause_resume": "اضغط Esc أو P للمتابعة",
        "pause_restart": "R لإعادة المرحلة",
        "clear_title": "أحسنت! خلصت المرحلة",
        "clear_next": "اضغط Enter للمرحلة التالية",
        "clear_result": "اضغط Enter للنتيجة",
        "coins": "الليرات: {coins}",
        "over_title": "انتهت اللعبة",
        "over_coins": "جمعت {coins} ليرة",
        "play_again": "اضغط Enter للعب من جديد",
        "win_title": "فزت! بطل الشام",
        "time": "الوقت: {time}",
    },
    "en": {
        "title": "Mughamara AlShami",
        "subtitle": "A Syrian Arabic platformer",
        "tagline": "Jump through Damascus, collect liras in the souq, reach Aleppo Citadel",
        "start": "Start Game",
        "shop_button": "Shop",
        "shop_title": "AlShami Shop",
        "wallet": "Wallet: {coins} liras",
        "shop_powers": "Powers",
        "shop_skins": "Skins",
        "shop_themes": "Themes",
        "shop_hint": "Arrows select  •  Enter buy/equip  •  Tab section  •  Esc back",
        "owned": "Owned: {n}",
        "equipped": "Equipped ✓",
        "equip": "Equip",
        "buy": "{price} liras",
        "not_enough": "Not enough liras!",
        "bought": "Bought {name}!",
        "power_heart": "Extra Heart",
        "power_heart_desc": "Key 1: gain a heart in play",
        "power_shield": "Protection Shield",
        "power_shield_desc": "Key 2: shield blocks one hit",
        "power_freeze": "Freeze Enemies",
        "power_freeze_desc": "Key 3/F: stop enemies 5s",
        "power_double": "Double Liras",
        "power_double_desc": "Key 4: double liras this run",
        "power_magnet": "Lira Magnet",
        "power_magnet_desc": "Key 5: attract liras 20s",
        "power_revive": "Revive",
        "power_revive_desc": "Two hearts back automatically",
        "skin_classic": "Classic Shami",
        "skin_classic_desc": "The original tarboush and vest",
        "skin_hero": "Hero",
        "skin_hero_desc": "A blue and red superhero cape",
        "skin_ninja": "Ninja",
        "skin_ninja_desc": "Black outfit and a mysterious mask",
        "skin_golden": "Golden",
        "skin_golden_desc": "A tarboush and vest of gold",
        "theme_default": "Daytime Damascus",
        "theme_default_desc": "Each level's original sky",
        "theme_sunset": "Sunset",
        "theme_sunset_desc": "A warm orange sky",
        "theme_night": "Night",
        "theme_night_desc": "A night sky with moon and stars",
        "theme_spring": "Spring",
        "theme_spring_desc": "A fresh green sky",
        "free": "Free",
        "hud_powers": "1 Heart({heart})  2 Shield({shield})  3/F Freeze({freeze})  4 Double({double})  5 Magnet({magnet})  Revive({revive})",
        "power_heart_short": "Heart", "power_shield_short": "Shield",
        "power_freeze_short": "Freeze", "power_double_short": "Double",
        "power_magnet_short": "Magnet", "power_revive_short": "Revive",
        "power_auto": "Auto",
        "revived": "Revive worked! Two hearts back",
        "frozen": "Enemies frozen!",
        "shield_on": "Shield active",
        "double_on": "Liras are doubled!",
        "magnet_on": "Magnet active",
        "patch_button": "Patch Notes",
        "settings_button": "Settings",
        "settings_title": "Settings",
        "resume_button": "Resume",
        "main_menu_button": "Main Menu",
        "sfx_volume": "Effects",
        "music_volume": "Music",
        "mute": "Mute",
        "language": "Language",
        "fullscreen": "Fullscreen",
        "window_size": "Window size",
        "quality": "Drawing quality",
        "on": "On",
        "off": "Off",
        "quality_high": "High",
        "quality_low": "Low",
        "settings_hint": "Arrows to select and adjust   •   Esc to go back",
        "quit_button": "Exit",
        "menu_keys": "Enter to start   •   S shop   •   N patch notes   •   L language   •   Esc settings",
        "controls_move": "Arrows or A/D to move   •   Space or W to jump   •   Shift to run",
        "controls_other": "Esc or P pause   •   R restart level   •   M sound",
        "controls_screen": "F11 fullscreen   •   Drag the window edges to resize",
        "update_available": "A new update {version} is available! Press U to update",
        "update_downloading": "Downloading update {percent}%",
        "update_error": "Update download failed, press U to try again",
        "patch_title": "Patch Notes",
        "patch_subtitle": "What is new in each version?",
        "patch_version": "Version {version} — {title}",
        "patch_scroll": "Scroll with the arrow keys or mouse wheel",
        "back": "Back",
        "falafel_shield": "Falafel shield",
        "pause_title": "Paused",
        "pause_resume": "Press Esc or P to resume",
        "pause_restart": "R to restart the level",
        "clear_title": "Well done! Level complete",
        "clear_next": "Press Enter for the next level",
        "clear_result": "Press Enter for the result",
        "coins": "Liras: {coins}",
        "over_title": "Game Over",
        "over_coins": "You collected {coins} liras",
        "play_again": "Press Enter to play again",
        "win_title": "You won! Hero of Damascus",
        "time": "Time: {time}",
    },
}


def settings_path():
    """مسار ملف الإعدادات في مجلد المستخدم (قابل للكتابة دائمًا)."""
    override = os.environ.get("MUGHAMARA_SETTINGS")
    if override:
        return override
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        return os.path.join(base, "MughamaraAlShami", "settings.json")
    return os.path.join(os.path.expanduser("~"), ".mughamara-alshami", "settings.json")


# ---------------------------------------------------------------- المتجر
SHOP_POWERS = [
    ("heart", 25, "♥"), ("shield", 30, "◉"), ("freeze", 20, "❄"),
    ("double", 40, "×2"), ("magnet", 35, "◎"), ("revive", 60, "✚"),
]
SHOP_SKINS = [
    ("classic", 0, "★"), ("hero", 80, "⚑"), ("ninja", 120, "☾"), ("golden", 250, "♛"),
]
SHOP_THEMES = [
    ("default", 0, "☀"), ("sunset", 60, "◐"), ("night", 90, "☾"), ("spring", 140, "❀"),
]
SKIN_COLORS = {
    "classic": {"vest": (128, 30, 44), "shirt": (250, 246, 235), "belt": (190, 40, 45),
                "hat": (205, 32, 42), "hat2": (225, 52, 60), "pants": (240, 236, 225), "cape": None},
    "hero": {"vest": (30, 80, 200), "shirt": (40, 110, 235), "belt": (245, 195, 70),
             "hat": (30, 80, 200), "hat2": (60, 130, 245), "pants": (35, 60, 160), "cape": (205, 32, 42)},
    "ninja": {"vest": (35, 35, 45), "shirt": (45, 45, 58), "belt": (205, 32, 42),
              "hat": (25, 25, 32), "hat2": (45, 45, 58), "pants": (35, 35, 45), "cape": None},
    "golden": {"vest": (212, 160, 32), "shirt": (255, 225, 130), "belt": (160, 110, 10),
               "hat": (232, 184, 48), "hat2": (255, 215, 90), "pants": (240, 210, 120), "cape": (255, 240, 190)},
}
THEME_SKIES = {
    "sunset": ((250, 140, 70), (255, 205, 150)),
    "night": ((16, 22, 58), (52, 62, 110)),
    "spring": ((90, 200, 170), (215, 250, 225)),
}

DEFAULT_SETTINGS = {
    "language": "ar",
    "sfx_volume": 0.8,
    "music_volume": 0.5,
    "muted": False,
    "fullscreen": False,
    "window_size": [1280, 720],
    "quality": "high",
    "wallet": 0,
    "inventory": {"heart": 0, "shield": 0, "freeze": 0, "double": 0, "magnet": 0, "revive": 0},
    "skins_owned": ["classic"],
    "skin": "classic",
    "themes_owned": ["default"],
    "theme": "default",
}
WINDOW_SIZES = [(1280, 720), (1600, 900), (1920, 1080)]


def load_settings():
    settings = dict(DEFAULT_SETTINGS)
    try:
        with open(settings_path(), encoding="utf-8") as f:
            saved = json.load(f)
        if isinstance(saved, dict):
            settings.update({k: v for k, v in saved.items() if k in DEFAULT_SETTINGS})
    except Exception:
        pass
    if settings["language"] not in TEXTS:
        settings["language"] = "ar"
    for key in ("sfx_volume", "music_volume"):
        try:
            settings[key] = max(0.0, min(1.0, float(settings[key])))
        except (TypeError, ValueError):
            settings[key] = DEFAULT_SETTINGS[key]
    settings["muted"] = bool(settings["muted"])
    settings["fullscreen"] = bool(settings["fullscreen"])
    try:
        size = tuple(int(x) for x in settings["window_size"])
    except (TypeError, ValueError):
        size = (1280, 720)
    settings["window_size"] = list(size if size in WINDOW_SIZES else (1280, 720))
    if settings["quality"] not in ("high", "low"):
        settings["quality"] = "high"
    try:
        settings["wallet"] = max(0, int(settings["wallet"]))
    except (TypeError, ValueError):
        settings["wallet"] = 0
    inv = settings["inventory"] if isinstance(settings["inventory"], dict) else {}
    settings["inventory"] = {k: max(0, int(inv.get(k, 0) or 0))
                             for k, _, _ in SHOP_POWERS}
    skin_ids = [k for k, _, _ in SHOP_SKINS]
    theme_ids = [k for k, _, _ in SHOP_THEMES]
    settings["skins_owned"] = [k for k in settings["skins_owned"] if k in skin_ids] \
        if isinstance(settings["skins_owned"], list) else []
    if "classic" not in settings["skins_owned"]:
        settings["skins_owned"].append("classic")
    if settings["skin"] not in settings["skins_owned"]:
        settings["skin"] = "classic"
    settings["themes_owned"] = [k for k in settings["themes_owned"] if k in theme_ids] \
        if isinstance(settings["themes_owned"], list) else []
    if "default" not in settings["themes_owned"]:
        settings["themes_owned"].append("default")
    if settings["theme"] not in settings["themes_owned"]:
        settings["theme"] = "default"
    return settings


def save_settings(settings):
    try:
        path = settings_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(settings, f)
    except Exception:
        pass


def load_language():
    return load_settings()["language"]


def save_language(lang):
    settings = load_settings()
    settings["language"] = lang
    save_settings(settings)

# ---------------------------------------------------------------- عربي صحيح
# تشكيل الحروف العربية بصيغ العرض (Presentation Forms) + عكس الاتجاه،
# بدون أي مكتبة خارجية، لتعمل العربية مقروءة على ويندوز بخط Tahoma/Arial.
_FORMS = {
    "ء": ("\uFE80",), "آ": ("\uFE81", "\uFE82"), "أ": ("\uFE83", "\uFE84"),
    "ؤ": ("\uFE85", "\uFE86"), "إ": ("\uFE87", "\uFE88"),
    "ئ": ("\uFE89", "\uFE8A", "\uFE8B", "\uFE8C"), "ا": ("\uFE8D", "\uFE8E"),
    "ب": ("\uFE8F", "\uFE90", "\uFE91", "\uFE92"), "ة": ("\uFE93", "\uFE94"),
    "ت": ("\uFE95", "\uFE96", "\uFE97", "\uFE98"), "ث": ("\uFE99", "\uFE9A", "\uFE9B", "\uFE9C"),
    "ج": ("\uFE9D", "\uFE9E", "\uFE9F", "\uFEA0"), "ح": ("\uFEA1", "\uFEA2", "\uFEA3", "\uFEA4"),
    "خ": ("\uFEA5", "\uFEA6", "\uFEA7", "\uFEA8"), "د": ("\uFEA9", "\uFEAA"),
    "ذ": ("\uFEAB", "\uFEAC"), "ر": ("\uFEAD", "\uFEAE"), "ز": ("\uFEAF", "\uFEB0"),
    "س": ("\uFEB1", "\uFEB2", "\uFEB3", "\uFEB4"), "ش": ("\uFEB5", "\uFEB6", "\uFEB7", "\uFEB8"),
    "ص": ("\uFEB9", "\uFEBA", "\uFEBB", "\uFEBC"), "ض": ("\uFEBD", "\uFEBE", "\uFEBF", "\uFEC0"),
    "ط": ("\uFEC1", "\uFEC2", "\uFEC3", "\uFEC4"), "ظ": ("\uFEC5", "\uFEC6", "\uFEC7", "\uFEC8"),
    "ع": ("\uFEC9", "\uFECA", "\uFECB", "\uFECC"), "غ": ("\uFECD", "\uFECE", "\uFECF", "\uFED0"),
    "ف": ("\uFED1", "\uFED2", "\uFED3", "\uFED4"), "ق": ("\uFED5", "\uFED6", "\uFED7", "\uFED8"),
    "ك": ("\uFED9", "\uFEDA", "\uFEDB", "\uFEDC"), "ل": ("\uFEDD", "\uFEDE", "\uFEDF", "\uFEE0"),
    "م": ("\uFEE1", "\uFEE2", "\uFEE3", "\uFEE4"), "ن": ("\uFEE5", "\uFEE6", "\uFEE7", "\uFEE8"),
    "ه": ("\uFEE9", "\uFEEA", "\uFEEB", "\uFEEC"), "و": ("\uFEED", "\uFEEE"),
    "ى": ("\uFEEF", "\uFEF0"), "ي": ("\uFEF1", "\uFEF2", "\uFEF3", "\uFEF4"),
}
_RIGHT_JOIN = set("اأإآدذرزوؤةى")  # تتصل بما قبلها فقط


def ar(text):
    """شكّل النص العربي واعكسه للعرض RTL، مع إبقاء الأرقام/اللاتيني بترتيبه."""
    out = []
    n = len(text)
    for i, ch in enumerate(text):
        if ch not in _FORMS:
            out.append(ch)
            continue
        prev = text[i - 1] if i > 0 else ""
        nxt = text[i + 1] if i + 1 < n else ""
        joins_prev = prev in _FORMS and prev not in _RIGHT_JOIN and prev != "ء"
        joins_next = ch not in _RIGHT_JOIN and ch != "ء" and nxt in _FORMS
        forms = _FORMS[ch]
        if len(forms) == 4:
            idx = 3 if (joins_prev and joins_next) else 2 if joins_next else 1 if joins_prev else 0
        elif len(forms) == 2:
            idx = 1 if joins_prev else 0
        else:
            idx = 0
        out.append(forms[idx])
    shaped = "".join(out)[::-1]
    # إعادة عكس مقاطع الأرقام والحروف اللاتينية حتى تُقرأ بترتيبها
    res, buf = [], ""
    for ch in shaped:
        if ch.isascii() and (ch.isalnum() or ch in ".:/+-"):
            buf += ch
        else:
            if buf:
                res.append(buf[::-1]); buf = ""
            res.append(ch)
    if buf:
        res.append(buf[::-1])
    return "".join(res)


def load_font(size, bold=True):
    for name in ("tahoma", "arial", "segoe ui", "noto kufi arabic", "noto sans arabic"):
        path = pygame.font.match_font(name, bold=bold)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)


# ---------------------------------------------------------------- الأصوات
def tone(freq, dur=0.15, vol=0.35, slide=0.0, rate=22050):
    frames = int(rate * dur)
    data = bytearray()
    for i in range(frames):
        t = i / rate
        f = freq + slide * t
        env = 1.0 - i / frames
        s = int(32767 * vol * env * math.sin(2 * math.pi * f * t))
        data += struct.pack("<h", max(-32768, min(32767, s)))
    return pygame.mixer.Sound(buffer=bytes(data))


def music_loop(rate=22050):
    """موسيقى خلفية خفيفة مولّدة: تتابع نغمات هادئ على مقام حجاز تقريبي."""
    notes = [293.66, 311.13, 370.0, 392.0, 440.0, 392.0, 370.0, 311.13,
             293.66, 311.13, 370.0, 440.0, 466.16, 440.0, 392.0, 370.0]
    step = 0.42
    frames = int(rate * step * len(notes))
    data = bytearray()
    for i in range(frames):
        t = i / rate
        idx = int(t / step) % len(notes)
        lt = t - idx * step
        env = math.exp(-3.0 * lt)
        s = 0.16 * env * math.sin(2 * math.pi * notes[idx] * t)
        s += 0.07 * math.sin(2 * math.pi * (notes[idx] / 2) * t)  # باص خفيف
        data += struct.pack("<h", int(32767 * max(-1.0, min(1.0, s))))
    return pygame.mixer.Sound(buffer=bytes(data))


# ---------------------------------------------------------------- المراحل
def make_level(idx):
    rng = random.Random(1000 + idx * 77)
    names = [("أزقة الشام", "Damascus Alleys"), ("سوق الحميدية", "Souq al-Hamidiyah"),
             ("قلعة حلب", "Aleppo Citadel")]
    widths = [3400, 3800, 4200]
    width = widths[idx]
    ground_y = 620
    plats = [pygame.Rect(0, ground_y, width, H - ground_y)]
    x = 420
    while x < width - 500:
        y = rng.choice([500, 430, 360, 470, 400])
        w = rng.choice([180, 240, 300])
        plats.append(pygame.Rect(x, y, w, 34))
        if rng.random() < 0.6:
            plats.append(pygame.Rect(x + w + 90, y - 110, 170, 30))
        x += w + rng.choice([260, 340, 420])
    coins = []
    for p in plats[1:]:
        for cx in range(p.x + 30, p.right - 20, 55):
            coins.append([cx, p.y - 42, False])
    for cx in range(600, width - 400, 700):
        coins.append([cx, ground_y - 60, False])
    kinds = [["rat", "bee"], ["rat", "scorpion", "bee"], ["scorpion", "bee", "rat"]][idx]
    enemies = []
    ex = 900
    i = 0
    while ex < width - 600:
        kind = kinds[i % len(kinds)]
        y = ground_y - 46 if kind != "bee" else rng.choice([330, 400])
        enemies.append({"kind": kind, "x": float(ex), "y": float(y),
                        "x0": ex - 130, "x1": ex + 130, "dir": 1,
                        "speed": 70 + idx * 25 + (30 if kind == "bee" else 0),
                        "alive": True, "phase": rng.uniform(0, 6)})
        ex += rng.choice([520, 640, 760]); i += 1
    powers = [
        {"kind": "falafel", "x": width // 3, "y": 300, "taken": False},
        {"kind": "tea", "x": 2 * width // 3, "y": 300, "taken": False},
    ]
    return {"name": names[idx][0], "name_en": names[idx][1], "width": width, "ground_y": ground_y,
            "plats": plats, "coins": coins, "enemies": enemies,
            "powers": powers, "goal_x": width - 260}


# ---------------------------------------------------------------- اللعبة
class Game:
    def __init__(self, screen):
        self.screen = screen
        self.font_big = load_font(72)
        self.font_mid = load_font(40)
        self.font_small = load_font(27)
        self.font_hud = load_font(30)
        self.font_name = load_font(27)
        self.font_desc = load_font(23)
        self.font_hint = load_font(22)
        self.font_slot = load_font(21)
        self.font_key = load_font(17)
        self.settings = load_settings()
        self.muted = self.settings["muted"]
        self.sounds = {}
        self.music = None
        try:
            pygame.mixer.init(22050, -16, 1, 512)
            self.sounds = {
                "jump": tone(420, 0.16, 0.3, slide=900),
                "coin": tone(1180, 0.14, 0.3, slide=700),
                "hurt": tone(220, 0.25, 0.4, slide=-500),
                "stomp": tone(300, 0.15, 0.4, slide=-700),
                "power": tone(660, 0.3, 0.35, slide=900),
                "win": tone(784, 0.5, 0.35, slide=500),
            }
            self.music = music_loop()
            self.music.play(loops=-1)
        except pygame.error:
            self.sounds, self.music = {}, None
        self.lang = self.settings["language"]
        self.apply_audio_settings()
        self.state = "menu"   # menu / shop / patch / settings / play / pause / clear / over / win
        self.wallet = self.settings["wallet"]
        self.inventory = dict(self.settings["inventory"])
        self.skins_owned = list(self.settings["skins_owned"])
        self.skin = self.settings["skin"]
        self.themes_owned = list(self.settings["themes_owned"])
        self.theme = self.settings["theme"]
        self.shop_tab = 0          # 0 powers / 1 skins / 2 themes
        self.shop_index = 0
        self.shop_msg = ""
        self.shop_msg_t = 0.0
        self.shield_on = False
        self.freeze_t = 0.0
        self.double_on = False
        self.magnet_t = 0.0
        self.toast = ""
        self.toast_t = 0.0
        self.settings_return = "menu"
        self.settings_index = 0
        self.pause_index = 0
        self.display_request = None   # يستهلكه main: ("fullscreen", bool) أو ("window", (w, h))
        self.patch_scroll = 0.0
        self.mouse_pos = (0, 0)
        self.start_button = pygame.Rect(W // 2 - 170, 292, 340, 60)
        self.shop_button = pygame.Rect(W // 2 - 170, 360, 340, 54)
        self.patch_button = pygame.Rect(W // 2 - 170, 422, 340, 50)
        self.settings_button = pygame.Rect(W // 2 - 170, 480, 340, 50)
        self.shop_back_button = pygame.Rect(W // 2 - 130, 634, 260, 48)
        self.pause_buttons = [pygame.Rect(W // 2 - 190, 300 + i * 78, 380, 62)
                              for i in range(3)]
        self.settings_back_button = pygame.Rect(W // 2 - 130, 632, 260, 54)
        self.patch_back_button = pygame.Rect(W // 2 - 130, 632, 260, 54)
        self.quit_button = pygame.Rect(22, 72, 140, 46)
        self.lang_ar_button = pygame.Rect(W - 312, 72, 140, 46)
        self.lang_en_button = pygame.Rect(W - 162, 72, 140, 46)
        self.level_idx = 0
        self.hearts = 3
        self.coins_total = 0
        self.time = 0.0
        self.load_level(0)
        # تحديث تلقائي: فحص بخيط خلفي لا يجمّد الواجهة
        self.update_version = None
        self.update_url = None
        self.update_state = "idle"   # idle/available/downloading/error/ready
        self.download_progress = 0.0
        self.installer_path = None
        self.quit_requested = False
        threading.Thread(target=self._check_update, daemon=True).start()

    # ---------- حالة
    def load_level(self, idx):
        self.level_idx = idx
        self.lv = make_level(idx)
        self.px, self.py = 120.0, float(self.lv["ground_y"] - 84)  # قدماه على الأرض تمامًا
        self.vx = self.vy = 0.0
        self.pw, self.ph = 46, 84
        self.on_ground = True
        self.facing = 1
        self.walk_phase = 0.0
        self.cam = 0.0
        self.invuln = 0.0
        self.big = 0.0
        self.level_time = 0.0
        self.coyote = 0.0        # مهلة قفز قصيرة بعد ترك الحافة
        self.jump_buffer = 0.0   # تذكّر ضغطة القفز قبل الهبوط بقليل
        self.jump_held = False
        self.jump_cut = False
        self.anim_speed = 0.0    # السرعة الأفقية الفعلية للأنيميشن

    def start_game(self):
        self.hearts = 3
        self.coins_total = 0
        self.shield_on = False
        self.freeze_t = 0.0
        self.double_on = False
        self.magnet_t = 0.0
        self.time = 0.0
        self.load_level(0)
        self.state = "play"

    def play(self, name):
        if not self.muted and name in self.sounds:
            self.sounds[name].play()

    def apply_audio_settings(self):
        for sound in self.sounds.values():
            sound.set_volume(0.0 if self.muted else self.settings["sfx_volume"])
        if self.music:
            self.music.set_volume(0.0 if self.muted else self.settings["music_volume"])

    def save_all_settings(self):
        self.settings["language"] = self.lang
        self.settings["muted"] = self.muted
        self.settings["wallet"] = self.wallet
        self.settings["inventory"] = dict(self.inventory)
        self.settings["skins_owned"] = list(self.skins_owned)
        self.settings["skin"] = self.skin
        self.settings["themes_owned"] = list(self.themes_owned)
        self.settings["theme"] = self.theme
        save_settings(self.settings)

    # ---------- المتجر
    def shop_items(self):
        return (SHOP_POWERS, SHOP_SKINS, SHOP_THEMES)[self.shop_tab]

    def shop_card_rect(self, i):
        cols = 3
        cw, ch, gap = 372, 168, 20
        x0 = (W - (cols * cw + (cols - 1) * gap)) // 2
        return pygame.Rect(x0 + (i % cols) * (cw + gap),
                           212 + (i // cols) * (ch + gap), cw, ch)

    def shop_tab_rect(self, i):
        return pygame.Rect(W // 2 - 344 + i * 234, 142, 220, 54)

    def open_shop(self):
        self.state = "shop"
        self.shop_msg = ""
        self.play("coin")

    def shop_activate(self, i):
        items = self.shop_items()
        if not (0 <= i < len(items)):
            return
        self.shop_index = i
        key, price, _ico = items[i]
        if self.shop_tab == 0:
            if self.wallet < price:
                self.shop_msg = self.t("not_enough")
                self.play("hurt")
                return
            self.wallet -= price
            self.inventory[key] += 1
            self.shop_msg = self.t("bought", name=self.t("power_" + key))
            self.play("power")
        else:
            owned = self.skins_owned if self.shop_tab == 1 else self.themes_owned
            prefix = "skin_" if self.shop_tab == 1 else "theme_"
            if key not in owned:
                if self.wallet < price:
                    self.shop_msg = self.t("not_enough")
                    self.play("hurt")
                    return
                self.wallet -= price
                owned.append(key)
                self.shop_msg = self.t("bought", name=self.t(prefix + key))
                self.play("power")
            if self.shop_tab == 1:
                self.skin = key
            else:
                self.theme = key
            self.play("coin")
        self.shop_msg_t = 2.5
        self.save_all_settings()

    def add_liras(self, n):
        if self.double_on:
            n *= 2
        self.coins_total += n
        self.wallet += n
        self.save_all_settings()

    def use_power(self, kind):
        if self.state != "play":
            return
        if kind == "heart" and self.hearts >= 5:
            return
        if kind == "shield" and self.shield_on:
            return
        if kind == "double" and self.double_on:
            return
        if self.inventory.get(kind, 0) <= 0:
            self.play("hurt")
            return
        self.inventory[kind] -= 1
        if kind == "heart":
            self.hearts = min(5, self.hearts + 1)
        elif kind == "shield":
            self.shield_on = True
            self.toast = self.t("shield_on")
        elif kind == "freeze":
            self.freeze_t = 5.0
            self.toast = self.t("frozen")
        elif kind == "double":
            self.double_on = True
            self.toast = self.t("double_on")
        elif kind == "magnet":
            self.magnet_t = 20.0
            self.toast = self.t("magnet_on")
        self.toast_t = 2.0
        self.play("power")
        self.save_all_settings()

    def open_settings(self, return_to):
        self.settings_return = return_to
        self.settings_index = 0
        self.state = "settings"
        self.play("coin")

    def settings_rows(self):
        """صفوف الإعدادات: (المفتاح، مستطيل الصف، مستطيل منزلق أو None)."""
        rows = []
        keys = ["sfx_volume", "music_volume", "mute", "language",
                "fullscreen", "window_size", "quality"]
        for i, key in enumerate(keys):
            rect = pygame.Rect(300, 168 + i * 62, 680, 52)
            slider = pygame.Rect(500, rect.centery - 7, 230, 14) \
                if key in ("sfx_volume", "music_volume") else None
            rows.append((key, rect, slider))
        return rows

    def adjust_setting(self, key, direction):
        """direction: -1/+1 للأسهم والأزرار، أو قيمة منزلق 0..1 عند direction=None مع value."""
        if key in ("sfx_volume", "music_volume"):
            self.settings[key] = round(max(0.0, min(1.0,
                                        self.settings[key] + direction * 0.1)), 2)
            self.apply_audio_settings()
            self.play("coin")
        elif key == "mute":
            self.muted = not self.muted
            self.apply_audio_settings()
        elif key == "language":
            self.set_language("en" if self.lang == "ar" else "ar")
            return  # set_language يحفظ بنفسه
        elif key == "fullscreen":
            self.settings["fullscreen"] = not self.settings["fullscreen"]
            self.display_request = ("fullscreen", self.settings["fullscreen"])
        elif key == "window_size":
            current = tuple(self.settings["window_size"])
            idx = WINDOW_SIZES.index(current) if current in WINDOW_SIZES else 0
            size = WINDOW_SIZES[(idx + direction) % len(WINDOW_SIZES)]
            self.settings["window_size"] = list(size)
            if not self.settings["fullscreen"]:
                self.display_request = ("window", size)
        elif key == "quality":
            self.settings["quality"] = ("low" if self.settings["quality"] == "high"
                                        else "high")
        self.save_all_settings()

    def t(self, key, **kw):
        return TEXTS[self.lang][key].format(**kw)

    def level_name(self):
        return self.lv["name"] if self.lang == "ar" else self.lv["name_en"]

    def set_language(self, lang):
        if lang in TEXTS and lang != self.lang:
            self.lang = lang
            self.save_all_settings()
            pygame.display.set_caption(self.t("title"))
            self.play("coin")

    # ---------- تحديث تلقائي
    def _check_update(self):
        try:
            req = urllib.request.Request(UPDATE_INFO_URL,
                                         headers={"User-Agent": "MughamaraAlShami"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                info = json.loads(resp.read().decode("utf-8"))
            if _version_tuple(info.get("version", "0")) > _version_tuple(VERSION) \
                    and info.get("url"):
                self.update_version = str(info["version"])
                self.update_url = str(info["url"])
                self.update_state = "available"
        except Exception:
            pass  # لا شبكة أو خطأ: تجاهل بصمت

    def _download_update(self):
        try:
            dest = os.path.join(tempfile.gettempdir(), "MughamaraAlShami-Setup.exe")
            req = urllib.request.Request(self.update_url,
                                         headers={"User-Agent": "MughamaraAlShami"})
            with urllib.request.urlopen(req, timeout=30) as resp, open(dest, "wb") as f:
                total = int(resp.headers.get("Content-Length") or 0)
                done = 0
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    f.write(chunk)
                    done += len(chunk)
                    if total:
                        self.download_progress = done / total
            self.installer_path = dest
            self.update_state = "ready"
        except Exception:
            self.update_state = "error"

    def start_update_download(self):
        if self.update_state in ("available", "error") and self.update_url:
            self.update_state = "downloading"
            self.download_progress = 0.0
            threading.Thread(target=self._download_update, daemon=True).start()

    def _launch_installer(self):
        try:
            subprocess.Popen([self.installer_path], close_fds=True)
        except Exception:
            self.update_state = "error"
            return
        self.quit_requested = True

    def _patch_content_height(self):
        total = 24
        for entry in PATCH_NOTES:
            total += 58
            items = entry["items"] if self.lang == "ar" else entry["items_en"]
            for item in items:
                total += 34 * len(self._wrap_text(item, self.font_small, 840)) + 8
            total += 26
        return total

    def _patch_max_scroll(self):
        return max(0.0, self._patch_content_height() - 400)

    def _clamp_patch_scroll(self):
        self.patch_scroll = max(0.0, min(self.patch_scroll, self._patch_max_scroll()))

    def activate_pause_option(self):
        if self.pause_index == 0:
            self.state = "play"
        elif self.pause_index == 1:
            self.open_settings("pause")
        else:
            self.state = "menu"
        self.play("coin")

    def handle_event(self, ev):
        if ev.type == pygame.MOUSEMOTION:
            self.mouse_pos = ev.pos
            return True
        if ev.type == pygame.MOUSEWHEEL and self.state == "patch":
            self.patch_scroll -= ev.y * 46
            self._clamp_patch_scroll()
            return True
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self.mouse_pos = ev.pos
            if self.state == "menu" and self.quit_button.collidepoint(ev.pos):
                self.quit_requested = True
                return False
            elif self.state == "menu" and self.lang_ar_button.collidepoint(ev.pos):
                self.set_language("ar")
            elif self.state == "menu" and self.lang_en_button.collidepoint(ev.pos):
                self.set_language("en")
            elif self.state == "menu" and self.patch_button.collidepoint(ev.pos):
                self.state = "patch"
                self.patch_scroll = 0.0
                self.play("coin")
            elif self.state == "menu" and self.shop_button.collidepoint(ev.pos):
                self.open_shop()
            elif self.state == "shop":
                if self.shop_back_button.collidepoint(ev.pos):
                    self.state = "menu"
                    self.play("coin")
                else:
                    for i in range(3):
                        if self.shop_tab_rect(i).collidepoint(ev.pos):
                            self.shop_tab = i
                            self.shop_index = 0
                            self.play("coin")
                            break
                    else:
                        for i in range(len(self.shop_items())):
                            if self.shop_card_rect(i).collidepoint(ev.pos):
                                self.shop_activate(i)
                                break
            elif self.state == "menu" and self.start_button.collidepoint(ev.pos):
                self.start_game()
            elif self.state == "menu" and self.settings_button.collidepoint(ev.pos):
                self.open_settings("menu")
            elif self.state == "pause":
                for i, rect in enumerate(self.pause_buttons):
                    if rect.collidepoint(ev.pos):
                        self.pause_index = i
                        self.activate_pause_option()
                        break
            elif self.state == "settings":
                if self.settings_back_button.collidepoint(ev.pos):
                    self.state = self.settings_return
                    self.play("coin")
                else:
                    for i, (key, rect, slider) in enumerate(self.settings_rows()):
                        if not rect.collidepoint(ev.pos):
                            continue
                        self.settings_index = i
                        if slider is not None:
                            minus = pygame.Rect(slider.x - 48, rect.y + 6, 40, 40)
                            plus = pygame.Rect(slider.right + 8, rect.y + 6, 40, 40)
                            if minus.collidepoint(ev.pos):
                                self.adjust_setting(key, -1)
                            elif plus.collidepoint(ev.pos):
                                self.adjust_setting(key, 1)
                            elif slider.collidepoint(ev.pos):
                                self.settings[key] = round(max(0.0, min(1.0,
                                    (ev.pos[0] - slider.x) / slider.w)), 2)
                                self.apply_audio_settings()
                                self.save_all_settings()
                                self.play("coin")
                        else:
                            self.adjust_setting(key, 1)
                        break
            elif self.state == "patch" and self.patch_back_button.collidepoint(ev.pos):
                self.state = "menu"
                self.play("coin")
            return True
        if ev.type != pygame.KEYDOWN:
            return True
        if self.state == "patch":
            if ev.key in (pygame.K_ESCAPE, pygame.K_b):
                self.state = "menu"
            elif ev.key == pygame.K_DOWN:
                self.patch_scroll += 46
            elif ev.key == pygame.K_UP:
                self.patch_scroll -= 46
            elif ev.key == pygame.K_PAGEDOWN:
                self.patch_scroll += 360
            elif ev.key == pygame.K_PAGEUP:
                self.patch_scroll -= 360
            elif ev.key == pygame.K_HOME:
                self.patch_scroll = 0.0
            elif ev.key == pygame.K_END:
                self.patch_scroll = self._patch_max_scroll()
            self._clamp_patch_scroll()
            return True
        if self.state == "shop":
            items = self.shop_items()
            if ev.key == pygame.K_ESCAPE:
                self.state = "menu"
            elif ev.key == pygame.K_TAB:
                self.shop_tab = (self.shop_tab + 1) % 3
                self.shop_index = 0
                self.play("coin")
            elif ev.key in (pygame.K_LEFT, pygame.K_RIGHT):
                step = -1 if ev.key == pygame.K_LEFT else 1
                if self.lang == "ar":
                    step = -step
                self.shop_index = (self.shop_index + step) % len(items)
            elif ev.key == pygame.K_DOWN:
                self.shop_index = min(len(items) - 1, self.shop_index + 3)
            elif ev.key == pygame.K_UP:
                self.shop_index = max(0, self.shop_index - 3)
            elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.shop_activate(self.shop_index)
            return True
        if self.state == "settings":
            rows = self.settings_rows()
            if ev.key == pygame.K_ESCAPE:
                self.state = self.settings_return
            elif ev.key == pygame.K_DOWN:
                self.settings_index = (self.settings_index + 1) % len(rows)
            elif ev.key == pygame.K_UP:
                self.settings_index = (self.settings_index - 1) % len(rows)
            elif ev.key in (pygame.K_LEFT, pygame.K_RIGHT):
                direction = -1 if ev.key == pygame.K_LEFT else 1
                if self.lang == "ar":
                    direction = -direction
                self.adjust_setting(rows[self.settings_index][0], direction)
            elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.adjust_setting(rows[self.settings_index][0], 1)
            return True
        if self.state == "pause" and ev.key in (pygame.K_DOWN, pygame.K_UP):
            step = 1 if ev.key == pygame.K_DOWN else -1
            self.pause_index = (self.pause_index + step) % len(self.pause_buttons)
            return True
        if ev.key == pygame.K_ESCAPE:
            # Esc لا يخرج من اللعبة أبدًا: إيقاف أثناء اللعب، استئناف من الإيقاف،
            # وإعدادات من القائمة الرئيسية
            if self.state == "play":
                self.pause_index = 0
                self.state = "pause"
            elif self.state == "pause":
                self.state = "play"
            elif self.state == "menu":
                self.open_settings("menu")
            return True
        if ev.key == pygame.K_m:
            self.muted = not self.muted
            self.apply_audio_settings()
            self.save_all_settings()
        if ev.key == pygame.K_l and self.state == "menu":
            self.set_language("en" if self.lang == "ar" else "ar")
        elif ev.key == pygame.K_u and self.state == "menu":
            self.start_update_download()
        elif self.state == "menu" and ev.key == pygame.K_s:
            self.open_shop()
        elif self.state == "play" and ev.key in (pygame.K_1, pygame.K_2, pygame.K_3,
                                                   pygame.K_4, pygame.K_5, pygame.K_f):
            kind = {pygame.K_1: "heart", pygame.K_2: "shield", pygame.K_3: "freeze",
                    pygame.K_4: "double", pygame.K_5: "magnet",
                    pygame.K_f: "freeze"}[ev.key]
            self.use_power(kind)
        elif self.state == "menu" and ev.key == pygame.K_n:
            self.state = "patch"
            self.patch_scroll = 0.0
            self.play("coin")
        elif self.state == "menu" and ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self.start_game()
        elif self.state == "play" and ev.key == pygame.K_p:
            self.pause_index = 0
            self.state = "pause"
        elif self.state == "pause" and ev.key == pygame.K_p:
            self.state = "play"
        elif self.state == "pause" and ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.activate_pause_option()
        elif self.state in ("play", "pause") and ev.key == pygame.K_r:
            self.load_level(self.level_idx); self.state = "play"
        elif self.state == "clear" and ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.level_idx >= 2:
                self.state = "win"; self.play("win")
            else:
                self.load_level(self.level_idx + 1); self.state = "play"
        elif self.state in ("over", "win") and ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.start_game()
        return True

    # ---------- تحديث
    def _overlap(self, p):
        """تداخل AABB بإحداثيات float بدون تقريب Rect (سبب الاهتزاز سابقًا)."""
        return (self.px < p.right and self.px + self.pw > p.left
                and self.py < p.bottom and self.py + self.ph > p.top)

    def _physics_step(self, h, move, run):
        # سرعة أفقية ناعمة: تسارع واحتكاك بدل البدء/الوقف الفوري
        max_speed = 460.0 if run else 300.0
        accel = 2800.0 if self.on_ground else 1900.0
        if move:
            self.vx += move * accel * h
            self.vx = max(-max_speed, min(max_speed, self.vx))
            self.facing = move
        else:
            friction = (3200.0 if self.on_ground else 350.0) * h
            if abs(self.vx) <= friction:
                self.vx = 0.0
            else:
                self.vx -= friction if self.vx > 0 else -friction
        self.vy = min(self.vy + GRAV * h, 1400.0)

        # حركة أفقية + تصادم جوانب (مع تجاهل زاوية المنصة عند الهبوط عليها)
        prev_bottom = self.py + self.ph
        prev_top = self.py
        self.px += self.vx * h
        for p in self.lv["plats"][1:]:  # الأرضية الكاملة لا تعالج جانبيًا
            if self._overlap(p):
                if self.vy >= 0 and prev_bottom <= p.top + 12:
                    continue  # هابط على سطحها: يعالجه محور Y لا الجانب
                if self.vy <= 0 and prev_top >= p.bottom - 12:
                    continue  # صاعد من تحتها: يعالجه محور Y
                if self.vx > 0:
                    self.px = float(p.left - self.pw)
                elif self.vx < 0:
                    self.px = float(p.right)
                else:
                    # متداخل بدون حركة أفقية: ادفعه لأقرب جانب
                    if self.px + self.pw / 2 < p.left + p.w / 2:
                        self.px = float(p.left - self.pw)
                    else:
                        self.px = float(p.right)
                self.vx = 0.0
        clamped = max(10.0, min(self.px, self.lv["width"] - self.pw - 10.0))
        if clamped != self.px:
            self.vx = 0.0
        self.px = clamped

        # حركة عمودية + تصادم أعلى/أسفل بثبات على الأرض بدون اهتزاز
        prev_top, prev_bottom = self.py, self.py + self.ph
        self.py += self.vy * h
        was_grounded = self.on_ground
        self.on_ground = False
        for p in self.lv["plats"]:
            if not (self.px < p.right and self.px + self.pw > p.left):
                continue
            if self.vy >= 0 and prev_bottom <= p.top + 1.0 and self.py + self.ph >= p.top:
                self.py = float(p.top - self.ph)
                self.vy = 0.0
                self.on_ground = True
            elif self.vy < 0 and prev_top >= p.bottom - 1.0 and self.py <= p.bottom:
                self.py = float(p.bottom)
                self.vy = 0.0
            elif self._overlap(p):
                # تداخل عميق غير متوقع: أخرجه من أقرب سطح عمودي
                if self.py + self.ph / 2 < p.top + p.h / 2:
                    self.py = float(p.top - self.ph)
                    self.vy = 0.0
                    self.on_ground = True
                else:
                    self.py = float(p.bottom)
                    self.vy = max(self.vy, 0.0)
        if self.on_ground:
            self.coyote = 0.10
        elif was_grounded and self.vy >= 0:
            pass  # coyote يُنقَص في update

    def update(self, dt, keys):
        if self.update_state == "ready" and self.installer_path:
            self._launch_installer()
        if self.state != "play":
            return
        self.time += dt
        self.level_time += dt
        self.invuln = max(0.0, self.invuln - dt)
        self.big = max(0.0, self.big - dt)
        self.freeze_t = max(0.0, self.freeze_t - dt)
        self.magnet_t = max(0.0, self.magnet_t - dt)
        self.toast_t = max(0.0, self.toast_t - dt)
        self.shop_msg_t = max(0.0, self.shop_msg_t - dt)
        self.coyote = max(0.0, self.coyote - dt)
        self.jump_buffer = max(0.0, self.jump_buffer - dt)
        run = pygame.K_LSHIFT in keys or pygame.K_RSHIFT in keys
        move = 0
        if pygame.K_LEFT in keys or pygame.K_a in keys:
            move -= 1
        if pygame.K_RIGHT in keys or pygame.K_d in keys:
            move += 1
        # قفز بحافة الضغطة + buffering + coyote: لا قفز تلقائي عند إبقاء الزر
        jump_down = (pygame.K_SPACE in keys or pygame.K_w in keys
                     or pygame.K_UP in keys)
        if jump_down and not self.jump_held:
            self.jump_buffer = 0.12
        if not jump_down and self.jump_held and self.vy < -380 and not self.jump_cut:
            self.vy *= 0.45   # قفزة قصيرة عند ترك الزر مبكرًا
            self.jump_cut = True
        self.jump_held = jump_down
        if self.jump_buffer > 0 and (self.on_ground or self.coyote > 0):
            self.vy = -1020.0
            self.on_ground = False
            self.coyote = 0.0
            self.jump_buffer = 0.0
            self.jump_cut = False
            self.play("jump")

        start_x = self.px
        steps = max(1, int(dt / (1 / 120)) + 1)   # خطوات فرعية ضد الاختراق
        h = dt / steps
        for _ in range(steps):
            self._physics_step(h, move, run)
        dx = self.px - start_x
        self.anim_speed = dx / dt if dt > 0 else 0.0
        if self.on_ground and abs(dx) > 0.01:
            self.walk_phase += abs(dx) * 0.055   # الأنيميشن مرتبط بالمسافة الفعلية

        # كاميرا ناعمة لا تنقل اهتزاز اللاعب
        target_cam = max(0.0, min(self.px - W * 0.38, self.lv["width"] - W))
        self.cam += (target_cam - self.cam) * min(1.0, dt * 7.0)
        if abs(target_cam - self.cam) < 0.5:
            self.cam = target_cam
        prect = pygame.Rect(round(self.px), round(self.py), self.pw, self.ph)
        center = (self.px + self.pw / 2, self.py + self.ph / 2)

        for c in self.lv["coins"]:
            if c[2]:
                continue
            if self.magnet_t > 0:
                dx, dy = center[0] - c[0], center[1] - c[1]
                dist = math.hypot(dx, dy)
                if 1 < dist < 300:
                    pull = 560 * dt / dist
                    c[0] += dx * pull
                    c[1] += dy * pull
            if abs(c[0] - center[0]) < 48 and abs(c[1] - center[1]) < 62:
                c[2] = True
                self.add_liras(1)
                self.play("coin")

        for pw in self.lv["powers"]:
            if not pw["taken"] and abs(pw["x"] - center[0]) < 56 and abs(pw["y"] - center[1]) < 76:
                pw["taken"] = True
                self.play("power")
                if pw["kind"] == "falafel":
                    self.big = 14.0
                else:
                    self.hearts = min(5, self.hearts + 1)

        for e in self.lv["enemies"]:
            if not e["alive"]:
                continue
            if self.freeze_t <= 0:
                e["phase"] += dt * 6
                e["x"] += e["dir"] * e["speed"] * dt
            if e["x"] < e["x0"] or e["x"] > e["x1"]:
                e["dir"] *= -1
                e["x"] = max(e["x0"], min(e["x"], e["x1"]))
            ey = e["y"] + (math.sin(e["phase"]) * 26 if e["kind"] == "bee" else 0)
            erect = pygame.Rect(e["x"], ey, 58, 44)
            if prect.colliderect(erect):
                if self.vy > 120 and prect.bottom - erect.top < 34:
                    e["alive"] = False
                    self.vy = -640
                    self.add_liras(2)
                    self.play("stomp")
                elif self.invuln <= 0:
                    if self.shield_on:
                        self.shield_on = False
                    elif self.big > 0:
                        self.big = 0
                    else:
                        self.hearts -= 1
                    self.invuln = 1.6
                    self.vy = -520
                    self.play("hurt")
                    if self.hearts <= 0:
                        if self.inventory.get("revive", 0) > 0:
                            self.inventory["revive"] -= 1
                            self.hearts = 2
                            self.invuln = 3.0
                            self.toast = self.t("revived")
                            self.toast_t = 2.5
                            self.play("power")
                            self.save_all_settings()
                        else:
                            self.state = "over"

        if self.px + self.pw >= self.lv["goal_x"]:
            self.state = "clear"
            self.play("win")

    # ---------- رسم مساعد
    def _render(self, s, font, color, arabic=None):
        if arabic is None:
            arabic = self.lang == "ar"
        return font.render(ar(s) if arabic else s, True, color)

    def text(self, s, font, color, cx, cy, shadow=True, arabic=None):
        img = self._render(s, font, color, arabic)
        r = img.get_rect(center=(cx, cy))
        if shadow:
            sh = self._render(s, font, (40, 20, 5), arabic)
            self.screen.blit(sh, r.move(3, 3))
        self.screen.blit(img, r)
        return r

    def text_right(self, s, font, color, right_x, cy, shadow=True):
        surf = self._render(s, font, color)
        x = right_x - surf.get_width()
        y = cy - surf.get_height() // 2
        if shadow:
            self.screen.blit(self._render(s, font, (20, 14, 30)), (x + 2, y + 2))
        self.screen.blit(surf, (x, y))
        return surf.get_width()

    def text_left(self, s, font, color, left_x, cy, shadow=True):
        surf = self._render(s, font, color)
        y = cy - surf.get_height() // 2
        if shadow:
            self.screen.blit(self._render(s, font, (20, 14, 30)), (left_x + 2, y + 2))
        self.screen.blit(surf, (left_x, y))
        return surf.get_width()

    def _wrap_text(self, s, font, max_width):
        words, lines, current = s.split(), [], ""
        for word in words:
            trial = f"{current} {word}".strip()
            measured = ar(trial) if self.lang == "ar" else trial
            if current and font.size(measured)[0] > max_width:
                lines.append(current)
                current = word
            else:
                current = trial
        if current:
            lines.append(current)
        return lines or [""]


    def _text_w(self, s, font, arabic=None):
        if arabic is None:
            arabic = self.lang == "ar"
        return font.size(ar(s) if arabic else s)[0]

    def _fit_font(self, s, fonts, max_width, arabic=None):
        for font in fonts:
            if self._text_w(s, font, arabic) <= max_width:
                return font
        return fonts[-1]

    def draw_patch_notes(self):
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((14, 12, 34, 218))
        self.screen.blit(veil, (0, 0))
        panel = pygame.Rect(120, 42, 1040, 636)
        pygame.draw.rect(self.screen, (28, 24, 52), panel, border_radius=28)
        pygame.draw.rect(self.screen, (245, 195, 70), panel, 4, border_radius=28)
        self.text(self.t("patch_title"), self.font_big, (255, 215, 80), W // 2, 98)
        self.text(self.t("patch_subtitle"), self.font_small, (220, 230, 245), W // 2, 148)
        view = pygame.Rect(170, 178, 940, 400)
        old_clip = self.screen.get_clip()
        self.screen.set_clip(view)
        y = view.top + 24 - self.patch_scroll
        for entry in PATCH_NOTES:
            title = entry["title"] if self.lang == "ar" else entry["title_en"]
            heading = self.t("patch_version", version=entry["version"], title=title)
            if view.top - 60 < y < view.bottom + 40:
                pygame.draw.rect(self.screen, (52, 42, 86),
                                 (190, int(y - 27), 900, 54), border_radius=16)
                hfont = self.font_mid
                if hfont.size(ar(heading) if self.lang == "ar" else heading)[0] > 840:
                    hfont = self.font_hud
                if self.lang == "ar":
                    self.text_right(heading, hfont, (255, 215, 80), 1060, y, shadow=False)
                else:
                    self.text_left(heading, hfont, (255, 215, 80), 220, y, shadow=False)
            y += 58
            items = entry["items"] if self.lang == "ar" else entry["items_en"]
            for item in items:
                for line_no, line in enumerate(self._wrap_text(item, self.font_small, 840)):
                    if view.top - 30 < y < view.bottom + 30:
                        if self.lang == "ar":
                            self.text_right(line, self.font_small, (240, 244, 255), 1035, y)
                            if line_no == 0:
                                pygame.draw.circle(self.screen, (245, 179, 1), (1062, int(y)), 6)
                        else:
                            self.text_left(line, self.font_small, (240, 244, 255), 245, y)
                            if line_no == 0:
                                pygame.draw.circle(self.screen, (245, 179, 1), (218, int(y)), 6)
                    y += 34
                y += 8
            y += 26
        self.screen.set_clip(old_clip)
        max_scroll = self._patch_max_scroll()
        if max_scroll > 0:
            track = pygame.Rect(132, 178, 10, 400)
            pygame.draw.rect(self.screen, (70, 62, 105), track, border_radius=5)
            thumb_h = max(54, int(400 * 400 / self._patch_content_height()))
            thumb_y = track.top + int((400 - thumb_h) * self.patch_scroll / max_scroll)
            pygame.draw.rect(self.screen, (245, 179, 1),
                             (132, thumb_y, 10, thumb_h), border_radius=5)
            self.text(self.t("patch_scroll"), self.font_small,
                      (190, 205, 230), W // 2, 602)
        hover = self.patch_back_button.collidepoint(self.mouse_pos)
        pygame.draw.rect(self.screen, (255, 205, 55) if hover else (245, 179, 1),
                         self.patch_back_button, border_radius=27)
        pygame.draw.rect(self.screen, (120, 74, 0), self.patch_back_button, 4, border_radius=27)
        self.text(self.t("back"), self.font_mid, (58, 28, 0), W // 2, 660, shadow=False)

    def draw_settings(self):
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((14, 12, 34, 218))
        self.screen.blit(veil, (0, 0))
        panel = pygame.Rect(240, 42, 800, 636)
        pygame.draw.rect(self.screen, (28, 24, 52), panel, border_radius=28)
        pygame.draw.rect(self.screen, (245, 195, 70), panel, 4, border_radius=28)
        self.text(self.t("settings_title"), self.font_big, (255, 215, 80), W // 2, 102)
        labels = {"sfx_volume": "sfx_volume", "music_volume": "music_volume",
                  "mute": "mute", "language": "language",
                  "fullscreen": "fullscreen", "window_size": "window_size",
                  "quality": "quality"}
        for i, (key, rect, slider) in enumerate(self.settings_rows()):
            selected = i == self.settings_index
            hover = rect.collidepoint(self.mouse_pos)
            pygame.draw.rect(self.screen,
                             (74, 62, 128) if selected else
                             (58, 48, 102) if hover else (40, 34, 74),
                             rect, border_radius=16)
            if selected:
                pygame.draw.rect(self.screen, (245, 195, 70), rect, 3, border_radius=16)
            label = self.t(labels[key])
            if self.lang == "ar":
                self.text_right(label, self.font_hud, (255, 240, 200), 950, rect.centery)
            else:
                self.text_left(label, self.font_hud, (255, 240, 200), 330, rect.centery)
            if slider is not None:
                value = self.settings[key]
                pygame.draw.rect(self.screen, (24, 20, 44), slider, border_radius=7)
                fill = pygame.Rect(slider.x, slider.y, int(slider.w * value), slider.h)
                pygame.draw.rect(self.screen, (245, 179, 1), fill, border_radius=7)
                knob_x = slider.x + int(slider.w * value)
                pygame.draw.circle(self.screen, (255, 225, 120), (knob_x, slider.centery), 13)
                pygame.draw.circle(self.screen, (120, 74, 0), (knob_x, slider.centery), 13, 3)
                for sign, bx in (("-", slider.x - 48), ("+", slider.right + 8)):
                    btn = pygame.Rect(bx, rect.y + 6, 40, 40)
                    pygame.draw.rect(self.screen, (52, 42, 96), btn, border_radius=12)
                    pygame.draw.rect(self.screen, (245, 195, 70), btn, 2, border_radius=12)
                    self.text(sign, self.font_mid, (255, 235, 170),
                              btn.centerx, btn.centery, shadow=False, arabic=False)
                self.text(f"{int(value * 100)}%", self.font_small, (220, 230, 245),
                          880 if self.lang == "en" else 400, rect.centery,
                          shadow=False, arabic=False)
            else:
                if key == "mute":
                    value_text = self.t("on") if self.muted else self.t("off")
                elif key == "language":
                    value_text = "عربي" if self.lang == "ar" else "English"
                elif key == "fullscreen":
                    value_text = self.t("on") if self.settings["fullscreen"] else self.t("off")
                elif key == "window_size":
                    w, h = self.settings["window_size"]
                    value_text = f"{w}×{h}"
                else:
                    value_text = self.t("quality_high" if self.settings["quality"] == "high"
                                        else "quality_low")
                self.text(value_text, self.font_hud, (255, 215, 80), 650, rect.centery,
                          shadow=False, arabic=(self.lang == "ar" and key != "window_size"))
        self.text(self.t("settings_hint"), self.font_small, (190, 205, 230), W // 2, 612)
        hover = self.settings_back_button.collidepoint(self.mouse_pos)
        pygame.draw.rect(self.screen, (255, 205, 55) if hover else (245, 179, 1),
                         self.settings_back_button, border_radius=27)
        pygame.draw.rect(self.screen, (120, 74, 0), self.settings_back_button, 4,
                         border_radius=27)
        self.text(self.t("back"), self.font_mid, (58, 28, 0), W // 2,
                  self.settings_back_button.centery, shadow=False)

    def draw_shop(self):
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((14, 12, 34, 238))
        self.screen.blit(veil, (0, 0))
        self.text(self.t("shop_title"), self.font_big, (255, 215, 80), W // 2, 44)
        # محفظة داخل كبسولة مقاسة على قدّ النص حتى ما تتداخل العملة مع الكلام
        wallet_txt = self.t("wallet", coins=self.wallet)
        tw = self._text_w(wallet_txt, self.font_hud)
        pill = pygame.Rect(W // 2 - (tw + 76) // 2, 86, tw + 76, 44)
        pygame.draw.rect(self.screen, (40, 34, 74), pill, border_radius=22)
        pygame.draw.rect(self.screen, (245, 195, 70), pill, 2, border_radius=22)
        pygame.draw.ellipse(self.screen, (245, 190, 40), (pill.x + 14, pill.y + 7, 22, 30))
        pygame.draw.ellipse(self.screen, (255, 220, 90), (pill.x + 14, pill.y + 7, 22, 30), 3)
        self.text(wallet_txt, self.font_hud, (255, 225, 120),
                  pill.centerx + 16, pill.centery, shadow=False)
        tab_keys = ["shop_powers", "shop_skins", "shop_themes"]
        for i, tkey in enumerate(tab_keys):
            rect = self.shop_tab_rect(i)
            selected = i == self.shop_tab
            hover = rect.collidepoint(self.mouse_pos)
            pygame.draw.rect(self.screen,
                             (245, 179, 1) if selected else
                             (74, 62, 128) if hover else (52, 42, 96),
                             rect, border_radius=27)
            pygame.draw.rect(self.screen, (245, 195, 70), rect, 3, border_radius=27)
            tab_font = self._fit_font(self.t(tkey),
                                      [self.font_hud, self.font_name, self.font_desc],
                                      rect.w - 36)
            self.text(self.t(tkey), tab_font,
                      (58, 28, 0) if selected else (255, 235, 170),
                      rect.centerx, rect.centery, shadow=False)
        prefixes = ["power_", "skin_", "theme_"]
        for i, (key, price, ico) in enumerate(self.shop_items()):
            rect = self.shop_card_rect(i)
            selected = i == self.shop_index
            hover = rect.collidepoint(self.mouse_pos)
            pygame.draw.rect(self.screen,
                             (74, 62, 128) if selected else
                             (58, 48, 102) if hover else (40, 34, 74),
                             rect, border_radius=20)
            pygame.draw.rect(self.screen, (245, 195, 70) if selected else (90, 78, 140),
                             rect, 4 if selected else 2, border_radius=20)
            # أيقونة داخل دائرة بزاوية البطاقة
            pygame.draw.circle(self.screen, (28, 24, 52), (rect.x + 44, rect.y + 42), 29)
            pygame.draw.circle(self.screen, (245, 195, 70), (rect.x + 44, rect.y + 42), 29, 2)
            ico_font = self._fit_font(ico, [self.font_hud, self.font_name, self.font_desc],
                                      46, arabic=False)
            self.text(ico, ico_font, (255, 255, 255), rect.x + 44, rect.y + 42,
                      shadow=False, arabic=False)
            name = self.t(prefixes[self.shop_tab] + key)
            desc = self.t(prefixes[self.shop_tab] + key + "_desc")
            name_font = self._fit_font(name, [self.font_hud, self.font_name, self.font_desc],
                                       rect.w - 112)
            lines = self._wrap_text(desc, self.font_desc, rect.w - 112)[:2]
            if self.lang == "ar":
                self.text_right(name, name_font, (255, 240, 200),
                                rect.right - 20, rect.y + 38, shadow=False)
                for j, line in enumerate(lines):
                    self.text_right(line, self.font_desc, (210, 220, 240),
                                    rect.right - 20, rect.y + 70 + j * 26, shadow=False)
            else:
                self.text_left(name, name_font, (255, 240, 200),
                               rect.x + 86, rect.y + 38, shadow=False)
                for j, line in enumerate(lines):
                    self.text_left(line, self.font_desc, (210, 220, 240),
                                   rect.x + 86, rect.y + 70 + j * 26, shadow=False)
            if self.shop_tab == 0:
                status = self.t("owned", n=self.inventory[key])
                action = self.t("buy", price=price)
                afford = self.wallet >= price
            else:
                owned = self.skins_owned if self.shop_tab == 1 else self.themes_owned
                current = self.skin if self.shop_tab == 1 else self.theme
                if key == current:
                    status, action, afford = "", self.t("equipped"), True
                elif key in owned:
                    status, action, afford = "", self.t("equip"), True
                else:
                    status = ""
                    action = self.t("free") if price == 0 else self.t("buy", price=price)
                    afford = self.wallet >= price
            btn = pygame.Rect(rect.right - 162, rect.bottom - 56, 142, 44)
            if status:
                st_font = self._fit_font(status, [self.font_desc, self.font_hint],
                                         btn.x - rect.x - 36)
                self.text_left(status, st_font, (160, 240, 150),
                               rect.x + 20, btn.centery, shadow=False)
            pygame.draw.rect(self.screen,
                             (245, 179, 1) if afford else (90, 84, 100),
                             btn, border_radius=22)
            act_font = self._fit_font(action, [self.font_desc, self.font_hint, self.font_key], btn.w - 24)
            self.text(action, act_font,
                      (58, 28, 0) if afford else (200, 200, 210),
                      btn.centerx, btn.centery, shadow=False)
        if self.shop_msg_t > 0 and self.shop_msg:
            mw = self._text_w(self.shop_msg, self.font_desc) + 44
            mpill = pygame.Rect(W // 2 - mw // 2, 570, mw, 32)
            pygame.draw.rect(self.screen, (24, 60, 40), mpill, border_radius=17)
            pygame.draw.rect(self.screen, (120, 220, 140), mpill, 2, border_radius=17)
            self.text(self.shop_msg, self.font_desc, (160, 240, 150),
                      W // 2, mpill.centery, shadow=False)
        hint_font = self._fit_font(self.t("shop_hint"),
                                   [self.font_hint, self.font_key], W - 80)
        self.text(self.t("shop_hint"), hint_font, (190, 205, 230), W // 2, 617,
                  shadow=False)
        hover = self.shop_back_button.collidepoint(self.mouse_pos)
        pygame.draw.rect(self.screen, (255, 205, 55) if hover else (245, 179, 1),
                         self.shop_back_button, border_radius=24)
        pygame.draw.rect(self.screen, (120, 74, 0), self.shop_back_button, 4,
                         border_radius=24)
        self.text(self.t("back"), self.font_hud, (58, 28, 0), W // 2,
                  self.shop_back_button.centery, shadow=False)

    def draw_pause_menu(self):
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((18, 14, 38, 190))
        self.screen.blit(veil, (0, 0))
        self.text(self.t("pause_title"), self.font_big, (255, 215, 80), W // 2, 210)
        labels = [self.t("resume_button"), self.t("settings_button"),
                  self.t("main_menu_button")]
        for i, (rect, label) in enumerate(zip(self.pause_buttons, labels)):
            selected = i == self.pause_index
            hover = rect.collidepoint(self.mouse_pos)
            pygame.draw.rect(self.screen,
                             (245, 179, 1) if selected else
                             (74, 62, 128) if hover else (52, 42, 96),
                             rect, border_radius=31)
            pygame.draw.rect(self.screen, (245, 195, 70), rect, 3, border_radius=31)
            self.text(label, self.font_mid,
                      (58, 28, 0) if selected else (255, 235, 170),
                      rect.centerx, rect.centery, shadow=False)
        self.text(self.t("pause_resume"), self.font_small, (220, 230, 245), W // 2, 560)
        self.text(self.t("pause_restart"), self.font_small, (220, 230, 245), W // 2, 600)

    def draw_background(self):
        idx = self.level_idx
        skies = [((70, 150, 230), (190, 230, 250)), ((90, 120, 190), (240, 210, 160)),
                 ((60, 130, 215), (200, 235, 245))]
        top, bot = THEME_SKIES.get(self.theme, skies[idx])
        for i in range(24):
            c = tuple(int(top[j] + (bot[j] - top[j]) * i / 23) for j in range(3))
            pygame.draw.rect(self.screen, c, (0, i * H // 24, W, H // 24 + 1))
        if self.theme == "night":
            for i in range(70):
                sx = (i * 173 + 41) % W
                sy = (i * 97 + 23) % 300
                pygame.draw.circle(self.screen, (255, 250, 220), (sx, sy), 2)
            pygame.draw.circle(self.screen, (245, 242, 225), (1120, 105), 42)
            pygame.draw.circle(self.screen, top, (1142, 92), 36)
        else:
            pygame.draw.circle(self.screen, (255, 236, 150), (1120, 105), 52)
            pygame.draw.circle(self.screen, (255, 248, 200), (1120, 105), 40)
        cam = round(self.cam)
        # مبانٍ بعيدة (بارالاكس)
        for i in range(14):
            bx = int(i * 260 - (cam * 0.3) % 260) - 200
            bh = 190 + (i * 53) % 130
            pygame.draw.rect(self.screen, (196, 168, 128), (bx, 620 - bh, 210, bh))
            pygame.draw.polygon(self.screen, (150, 118, 84),
                                [(bx - 8, 620 - bh), (bx + 105, 620 - bh - 52), (bx + 218, 620 - bh)])
            for wy in range(620 - bh + 36, 590, 58):
                pygame.draw.rect(self.screen, (110, 84, 58), (bx + 34, wy, 30, 42),
                                 border_top_left_radius=14, border_top_right_radius=14)
                pygame.draw.rect(self.screen, (110, 84, 58), (bx + 130, wy, 30, 42),
                                 border_top_left_radius=14, border_top_right_radius=14)
        if idx == 0:      # أزقة الشام: أقواس وفوانيس
            for i in range(7):
                ax = int(i * 420 - (cam * 0.55) % 420) - 160
                pygame.draw.rect(self.screen, (170, 140, 102), (ax, 250, 46, 370))
                pygame.draw.rect(self.screen, (170, 140, 102), (ax + 250, 250, 46, 370))
                pygame.draw.arc(self.screen, (170, 140, 102), (ax, 130, 296, 260), 0, math.pi, 40)
                lx = ax + 148
                pygame.draw.line(self.screen, (60, 40, 20), (lx, 168), (lx, 216), 4)
                pygame.draw.polygon(self.screen, (255, 190, 70),
                                    [(lx - 20, 216), (lx + 20, 216), (lx + 13, 262), (lx - 13, 262)])
                pygame.draw.circle(self.screen, (255, 230, 150), (lx, 240), 10)
        elif idx == 1:    # سوق الحميدية: سقف مقبب وبسطات
            pygame.draw.rect(self.screen, (120, 92, 66), (0, 0, W, 86))
            for i in range(10):
                ax = int(i * 300 - (cam * 0.5) % 300) - 120
                pygame.draw.arc(self.screen, (150, 118, 84), (ax, 10, 280, 190), math.pi, 2 * math.pi, 26)
                pygame.draw.line(self.screen, (60, 40, 20), (ax + 140, 86), (ax + 140, 128), 4)
                pygame.draw.polygon(self.screen, (255, 190, 70),
                                    [(ax + 122, 128), (ax + 158, 128), (ax + 150, 168), (ax + 130, 168)])
            for i in range(8):
                sx = int(i * 380 - (cam * 0.7) % 380) - 140
                pygame.draw.rect(self.screen, (140, 96, 58), (sx, 520, 230, 100))
                for s in range(6):
                    col = (196, 60, 52) if s % 2 == 0 else (245, 235, 210)
                    pygame.draw.polygon(self.screen, col,
                                        [(sx + s * 40, 520), (sx + s * 40 + 40, 520),
                                         (sx + s * 40 + 30, 472), (sx + s * 40 + 10, 472)])
                for j, col in enumerate([(240, 170, 40), (210, 70, 60), (90, 170, 80)]):
                    pygame.draw.circle(self.screen, col, (sx + 45 + j * 70, 545), 20)
        else:             # قلعة حلب على تل
            hx = int(760 - cam * 0.25) % 1700 - 300
            pygame.draw.polygon(self.screen, (168, 150, 104),
                                [(hx - 320, 620), (hx + 120, 300), (hx + 560, 620)])
            pygame.draw.rect(self.screen, (186, 160, 116), (hx - 40, 190, 320, 150))
            for tx in (hx - 70, hx + 250):
                pygame.draw.rect(self.screen, (176, 148, 106), (tx, 140, 64, 200))
                for b in range(4):
                    pygame.draw.rect(self.screen, (176, 148, 106), (tx + b * 17, 122, 11, 20))
            for b in range(10):
                pygame.draw.rect(self.screen, (186, 160, 116), (hx - 36 + b * 33, 172, 18, 20))
            pygame.draw.rect(self.screen, (90, 66, 42), (hx + 96, 262, 48, 78),
                             border_top_left_radius=22, border_top_right_radius=22)
            pygame.draw.line(self.screen, (70, 50, 30), (hx + 120, 122), (hx + 120, 66), 5)
            pygame.draw.polygon(self.screen, (210, 50, 45),
                                [(hx + 120, 66), (hx + 176, 80), (hx + 120, 96)])

    def draw_platforms(self):
        cam = round(self.cam)
        for p in self.lv["plats"]:
            r = p.move(-cam, 0)
            if r.right < 0 or r.left > W:
                continue
            pygame.draw.rect(self.screen, (176, 150, 112), r)
            pygame.draw.rect(self.screen, (205, 182, 140), (r.x, r.y, r.w, 12))
            pygame.draw.rect(self.screen, (120, 96, 66), r, 3)
            for bx in range(r.x + 26, r.right - 10, 64):
                pygame.draw.line(self.screen, (146, 120, 88), (bx, r.y + 14), (bx, r.bottom - 4), 3)

    def draw_goal(self):
        gx = self.lv["goal_x"] - round(self.cam)
        gy = self.lv["ground_y"]
        if -200 < gx < W + 200:
            pygame.draw.line(self.screen, (90, 66, 42), (gx + 60, gy), (gx + 60, gy - 210), 7)
            wave = math.sin(pygame.time.get_ticks() / 220) * 8
            pygame.draw.polygon(self.screen, (38, 160, 90),
                                [(gx + 60, gy - 210), (gx + 150, gy - 188 + wave), (gx + 60, gy - 164)])
            pygame.draw.ellipse(self.screen, (150, 150, 160), (gx - 70, gy - 34, 220, 44))
            pygame.draw.ellipse(self.screen, (80, 190, 235), (gx - 58, gy - 30, 196, 34))
            pygame.draw.rect(self.screen, (130, 130, 142), (gx + 28, gy - 92, 26, 66))
            for a in (-0.9, -0.45, 0, 0.45, 0.9):
                pts = []
                for t in range(13):
                    tt = t / 12
                    pts.append((gx + 41 + math.sin(a) * 95 * tt,
                                gy - 92 - 78 * tt + 105 * tt * tt))
                pygame.draw.lines(self.screen, (120, 210, 245), False, pts, 4)

    def draw_items(self):
        cam = round(self.cam)
        tick = pygame.time.get_ticks() / 300
        for c in self.lv["coins"]:
            if c[2]:
                continue
            x, y = c[0] - cam, c[1] + math.sin(tick + c[0]) * 4
            if -40 < x < W + 40:
                wdt = max(5, int(15 * abs(math.cos(tick + c[0] / 90))))
                pygame.draw.ellipse(self.screen, (245, 190, 40), (x - wdt, y - 16, wdt * 2, 32))
                pygame.draw.ellipse(self.screen, (255, 220, 90), (x - wdt, y - 16, wdt * 2, 32), 3)
        for pw in self.lv["powers"]:
            if pw["taken"]:
                continue
            x, y = pw["x"] - cam, pw["y"] + math.sin(tick * 1.4) * 7
            if not (-80 < x < W + 80):
                continue
            pygame.draw.circle(self.screen, (255, 240, 170), (int(x), int(y)), 36, 3)
            if pw["kind"] == "falafel":
                pygame.draw.ellipse(self.screen, (238, 205, 150), (x - 34, y - 16, 68, 34))
                for dx in (-18, 0, 18):
                    pygame.draw.circle(self.screen, (120, 140, 60), (int(x + dx), int(y - 6)), 11)
                pygame.draw.ellipse(self.screen, (90, 170, 80), (x - 30, y - 20, 60, 16))
            else:
                pygame.draw.polygon(self.screen, (250, 250, 250),
                                    [(x - 20, y - 22), (x + 20, y - 22), (x + 13, y + 24), (x - 13, y + 24)])
                pygame.draw.polygon(self.screen, (196, 120, 40),
                                    [(x - 17, y - 10), (x + 17, y - 10), (x + 13, y + 22), (x - 13, y + 22)])
                pygame.draw.arc(self.screen, (250, 250, 250), (x + 12, y - 14, 26, 30), -1.2, 1.2, 5)

    def draw_enemy(self, e):
        x = e["x"] - round(self.cam)
        y = e["y"] + (math.sin(e["phase"]) * 26 if e["kind"] == "bee" else 0)
        if not (-90 < x < W + 90):
            return
        d = e["dir"]
        if e["kind"] == "rat":
            pygame.draw.ellipse(self.screen, (120, 116, 124), (x, y + 12, 58, 32))
            pygame.draw.circle(self.screen, (140, 136, 144), (int(x + 29 + d * 24), int(y + 22)), 15)
            pygame.draw.circle(self.screen, (235, 180, 190), (int(x + 22 + d * 22), int(y + 8)), 8)
            pygame.draw.circle(self.screen, (20, 20, 20), (int(x + 34 + d * 26), int(y + 19)), 3)
            pygame.draw.arc(self.screen, (220, 160, 170), (x - 34 if d > 0 else x + 50, y + 6, 44, 34),
                            0.4, 2.6, 4)
            for lx in (12, 40):
                pygame.draw.line(self.screen, (90, 86, 94), (x + lx, y + 42), (x + lx - 6, y + 50), 5)
        elif e["kind"] == "scorpion":
            pygame.draw.ellipse(self.screen, (150, 96, 44), (x + 6, y + 20, 48, 24))
            pygame.draw.circle(self.screen, (170, 112, 54), (int(x + 30 + d * 26), int(y + 30)), 12)
            for s in (-1, 1):
                pygame.draw.circle(self.screen, (170, 112, 54),
                                   (int(x + 34 + d * 38), int(y + 30 + s * 13)), 9)
            pts = [(x + 30 - d * 22, y + 26), (x + 30 - d * 46, y + 6),
                   (x + 30 - d * 40, y - 18), (x + 30 - d * 22, y - 24)]
            pygame.draw.lines(self.screen, (150, 96, 44), False, pts, 8)
            pygame.draw.polygon(self.screen, (90, 52, 24),
                                [(x + 30 - d * 22, y - 30), (x + 30 - d * 12, y - 18),
                                 (x + 30 - d * 30, y - 14)])
            for lx in (14, 30, 44):
                pygame.draw.line(self.screen, (120, 74, 34), (x + lx, y + 42), (x + lx - 7, y + 52), 5)
        else:  # bee
            flap = math.sin(e["phase"] * 4) * 10
            pygame.draw.ellipse(self.screen, (240, 250, 255), (x + 8, y - 16 - flap, 34, 20))
            pygame.draw.ellipse(self.screen, (250, 205, 45), (x + 4, y, 52, 36))
            for sx in (18, 32):
                pygame.draw.rect(self.screen, (45, 38, 30), (x + sx, y + 2, 9, 32))
            pygame.draw.circle(self.screen, (30, 30, 30), (int(x + 30 + d * 18), int(y + 14)), 4)
            pygame.draw.polygon(self.screen, (45, 38, 30),
                                [(x + 30 - d * 26, y + 14), (x + 30 - d * 42, y + 19),
                                 (x + 30 - d * 26, y + 24)])
        if self.freeze_t > 0:
            ice = pygame.Surface((74, 74), pygame.SRCALPHA)
            ice.fill((150, 220, 255, 110))
            self.screen.blit(ice, (x - 8, y - 22))
            pygame.draw.rect(self.screen, (190, 235, 255), (x - 8, y - 22, 74, 74), 3,
                             border_radius=12)

    def draw_hero(self):
        if self.invuln > 0 and int(pygame.time.get_ticks() / 110) % 2 == 0:
            return  # وميض الحماية
        s = 1.32 if self.big > 0 else 1.0
        cx = round(self.px - round(self.cam) + self.pw / 2)
        feet = round(self.py + self.ph)
        f = self.facing
        moving = abs(self.anim_speed) > 25 and self.on_ground
        swing = math.sin(self.walk_phase) * (16 if moving else 0)
        col = SKIN_COLORS.get(self.skin, SKIN_COLORS["classic"])
        if col["cape"]:
            pygame.draw.polygon(self.screen, col["cape"],
                                [(cx - f * 16 * s, feet - 74 * s),
                                 (cx - f * 52 * s, feet - 18 * s),
                                 (cx - f * 8 * s, feet - 26 * s)])
        # أرجل وحذاء
        for side, sw in ((-1, swing), (1, -swing)):
            hip = (cx + side * 10 * s, feet - 34 * s)
            foot = (cx + side * 12 * s + (sw if self.on_ground else side * 8), feet - 4)
            pygame.draw.line(self.screen, col["pants"], hip, foot, int(13 * s))
            pygame.draw.ellipse(self.screen, (120, 74, 40),
                                (foot[0] - 11 * s + f * 4, feet - 10 * s, 26 * s, 11 * s))
        # جسم وصديرية مطرزة
        body = pygame.Rect(cx - 21 * s, feet - 76 * s, 42 * s, 46 * s)
        pygame.draw.rect(self.screen, col["shirt"], body, border_radius=int(12 * s))
        pygame.draw.polygon(self.screen, col["vest"],
                            [(cx - 21 * s, feet - 76 * s), (cx - 4 * s, feet - 76 * s),
                             (cx - 8 * s, feet - 30 * s), (cx - 21 * s, feet - 30 * s)])
        pygame.draw.polygon(self.screen, col["vest"],
                            [(cx + 21 * s, feet - 76 * s), (cx + 4 * s, feet - 76 * s),
                             (cx + 8 * s, feet - 30 * s), (cx + 21 * s, feet - 30 * s)])
        for gy in range(3):
            pygame.draw.circle(self.screen, (245, 195, 70),
                               (int(cx - 14 * s), int(feet - (66 - gy * 14) * s)), max(2, int(3 * s)))
            pygame.draw.circle(self.screen, (245, 195, 70),
                               (int(cx + 14 * s), int(feet - (66 - gy * 14) * s)), max(2, int(3 * s)))
        pygame.draw.rect(self.screen, col["belt"], (cx - 22 * s, feet - 36 * s, 44 * s, 9 * s))
        # ذراعان
        for side, sw in ((-1, -swing), (1, swing)):
            sh = (cx + side * 20 * s, feet - 70 * s)
            hand = (cx + side * 30 * s + (sw * 0.7 if self.on_ground else side * 4),
                    feet - (46 if self.on_ground else 84) * s)
            pygame.draw.line(self.screen, col["shirt"], sh, hand, int(11 * s))
            pygame.draw.circle(self.screen, (244, 194, 152), (int(hand[0]), int(hand[1])), int(7 * s))
        # رأس ووجه
        hy = feet - 96 * s
        pygame.draw.circle(self.screen, (244, 194, 152), (int(cx), int(hy)), int(21 * s))
        pygame.draw.circle(self.screen, (52, 36, 28), (int(cx - 18 * s), int(hy - 4 * s)), int(7 * s))
        pygame.draw.circle(self.screen, (52, 36, 28), (int(cx + 18 * s), int(hy - 4 * s)), int(7 * s))
        pygame.draw.circle(self.screen, (30, 24, 20), (int(cx + f * 8 * s), int(hy - 2 * s)), max(2, int(3.4 * s)))
        pygame.draw.arc(self.screen, (150, 84, 60),
                        (cx - 9 * s + f * 5 * s, hy + 2 * s, 18 * s, 13 * s), 3.4, 6.0, 3)
        pygame.draw.circle(self.screen, (248, 170, 150), (int(cx - 13 * s), int(hy + 7 * s)), int(5 * s))
        if self.skin == "ninja":
            pygame.draw.rect(self.screen, (25, 25, 32),
                             (cx - 20 * s, hy - 8 * s, 40 * s, 13 * s),
                             border_radius=int(6 * s))
            pygame.draw.circle(self.screen, (255, 255, 255),
                               (int(cx + f * 8 * s), int(hy - 2 * s)), max(2, int(3 * s)))
        if self.shield_on:
            pygame.draw.circle(self.screen, (120, 220, 255),
                               (int(cx), int(feet - 52 * s)), int(58 * s), 4)
        # طربوش أحمر مع شرّابة
        pygame.draw.polygon(self.screen, col["hat"],
                            [(cx - 19 * s, hy - 14 * s), (cx - 14 * s, hy - 44 * s),
                             (cx + 14 * s, hy - 44 * s), (cx + 19 * s, hy - 14 * s)])
        pygame.draw.ellipse(self.screen, col["hat2"],
                            (cx - 14 * s, hy - 50 * s, 28 * s, 12 * s))
        tx = cx - f * 12 * s
        pygame.draw.line(self.screen, (40, 34, 60), (cx, hy - 46 * s), (tx, hy - 26 * s), 4)
        pygame.draw.circle(self.screen, (40, 34, 60), (int(tx), int(hy - 22 * s)), int(6 * s))

    def draw_hud(self):
        pygame.draw.rect(self.screen, (30, 24, 44), (0, 0, W, 58))
        pygame.draw.line(self.screen, (245, 195, 70), (0, 58), (W, 58), 4)
        for i in range(self.hearts):
            hx, hy = 44 + i * 42, 29
            pygame.draw.circle(self.screen, (232, 52, 72), (hx - 9, hy - 5), 11)
            pygame.draw.circle(self.screen, (232, 52, 72), (hx + 9, hy - 5), 11)
            pygame.draw.polygon(self.screen, (232, 52, 72),
                                [(hx - 19, hy - 1), (hx + 19, hy - 1), (hx, hy + 20)])
        # ليرات الجولة ثم المحفظة بعدها مباشرة (مقاسة، بدون تداخل)
        coin_x = 44 + max(self.hearts, 3) * 42 + 14
        pygame.draw.ellipse(self.screen, (245, 190, 40), (coin_x, 13, 24, 32))
        pygame.draw.ellipse(self.screen, (255, 220, 90), (coin_x, 13, 24, 32), 3)
        coins_txt = str(self.coins_total)
        self.text_left(coins_txt, self.font_hud, (255, 225, 120),
                       coin_x + 32, 30, shadow=False)
        wallet_x = coin_x + 32 + self._text_w(coins_txt, self.font_hud, arabic=False) + 26
        wallet_txt = self.t("wallet", coins=self.wallet)
        wallet_font = self._fit_font(wallet_txt, [self.font_desc, self.font_hint], 300)
        self.text_left(wallet_txt, wallet_font, (255, 225, 120),
                       wallet_x, 30, shadow=False)
        wallet_end = wallet_x + self._text_w(wallet_txt, wallet_font)
        mm, ss = divmod(int(self.time), 60)
        time_txt = f"{mm:02d}:{ss:02d}"
        self.text_right(time_txt, self.font_hud, (255, 255, 255), W - 24, 30,
                        shadow=False)
        # اسم المرحلة بالنص بين المحفظة والوقت، ويصغر إذا ضاق المكان
        level_txt = self.level_name()
        avail = (W - 130) - wallet_end - 24
        level_font = self._fit_font(level_txt,
                                    [self.font_hud, self.font_name, self.font_desc],
                                    max(avail, 80))
        self.text(level_txt, level_font, (255, 255, 255),
                  (wallet_end + W - 130) // 2, 30, shadow=False)
        if self.big > 0:
            shield_txt = self.t("falafel_shield")
            sw = self._text_w(shield_txt, self.font_desc)
            pill = pygame.Rect(W - sw - 56, 68, sw + 32, 38)
            pygame.draw.rect(self.screen, (24, 60, 40), pill, border_radius=19)
            pygame.draw.rect(self.screen, (120, 220, 140), pill, 2, border_radius=19)
            self.text(shield_txt, self.font_desc, (160, 240, 150),
                      pill.centerx, pill.centery, shadow=False)
        if self.state in ("play", "pause"):
            self.draw_powers_bar()
        if self.toast_t > 0 and self.toast:
            self.text(self.toast, self.font_mid, (160, 240, 255), W // 2, 108)

    def draw_powers_bar(self):
        """شريط خاصيات: خانة مستقلة لكل خاصية (زر + أيقونة + اسم + عدد)."""
        keys = {"heart": "1", "shield": "2", "freeze": "3/F",
                "double": "4", "magnet": "5", "revive": self.t("power_auto")}
        active = {"heart": False, "shield": self.shield_on,
                  "freeze": self.freeze_t > 0, "double": self.double_on,
                  "magnet": self.magnet_t > 0, "revive": False}
        timers = {"freeze": self.freeze_t, "magnet": self.magnet_t}
        slot_w, slot_h, gap = 196, 58, 10
        x0 = (W - (6 * slot_w + 5 * gap)) // 2
        y = H - slot_h - 10
        for i, (key, _price, ico) in enumerate(SHOP_POWERS):
            rect = pygame.Rect(x0 + i * (slot_w + gap), y, slot_w, slot_h)
            count = self.inventory.get(key, 0)
            is_active = active.get(key, False)
            bg = pygame.Surface((slot_w, slot_h), pygame.SRCALPHA)
            bg.fill((46, 90, 60, 235) if is_active else (30, 24, 44, 225))
            self.screen.blit(bg, rect.topleft)
            border = (120, 240, 150) if is_active else                 (245, 195, 70) if count > 0 else (110, 100, 130)
            pygame.draw.rect(self.screen, border, rect, 3 if is_active else 2,
                             border_radius=14)
            # شارة رقم الزر
            key_txt = keys[key]
            kw = self._text_w(key_txt, self.font_key, arabic=False) + 16
            badge = pygame.Rect(rect.x + 8, rect.y + 7, max(kw, 30), 24)
            pygame.draw.rect(self.screen, (245, 240, 220), badge, border_radius=7)
            pygame.draw.rect(self.screen, (150, 120, 70), badge, 2, border_radius=7)
            self.text(key_txt, self.font_key, (58, 40, 10),
                      badge.centerx, badge.centery, shadow=False,
                      arabic=(key == "revive" and self.lang == "ar"))
            # عدّاد الملكية / الوقت المتبقي
            if key in timers and timers[key] > 0:
                count_txt = f"{int(math.ceil(timers[key]))}s"
            else:
                count_txt = f"×{count}"
            cw = self._text_w(count_txt, self.font_key, arabic=False) + 18
            cbadge = pygame.Rect(rect.right - cw - 8, rect.y + 7, cw, 24)
            pygame.draw.rect(self.screen,
                             (245, 179, 1) if count > 0 or is_active else (80, 74, 96),
                             cbadge, border_radius=12)
            self.text(count_txt, self.font_key,
                      (58, 28, 0) if count > 0 or is_active else (200, 200, 210),
                      cbadge.centerx, cbadge.centery, shadow=False, arabic=False)
            # الأيقونة والاسم بسطر واحد تحت الشارات
            name = self.t("power_" + key + "_short")
            label = f"{ico} {name}"
            lab_font = self._fit_font(label, [self.font_slot, self.font_hint],
                                      slot_w - 20)
            color = (255, 255, 255) if count > 0 or is_active else (170, 165, 185)
            self.text(label, lab_font, color, rect.centerx, rect.y + 43,
                      shadow=False)

    def overlay(self, title, lines, color=(255, 215, 80)):
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((18, 14, 38, 168))
        self.screen.blit(veil, (0, 0))
        self.text(title, self.font_big, color, W // 2, 240)
        y = 350
        for line in lines:
            self.text(line, self.font_mid, (255, 255, 255), W // 2, y)
            y += 62

    def draw(self):
        self.draw_background()
        self.draw_platforms()
        self.draw_goal()
        self.draw_items()
        for e in self.lv["enemies"]:
            if e["alive"]:
                self.draw_enemy(e)
        self.draw_hero()
        if self.state not in ("menu", "shop", "patch", "settings"):
            self.draw_hud()
        if self.state == "menu":
            veil = pygame.Surface((W, H), pygame.SRCALPHA)
            veil.fill((18, 14, 38, 120))
            self.screen.blit(veil, (0, 0))
            hover = self.quit_button.collidepoint(self.mouse_pos)
            pygame.draw.rect(self.screen,
                             (150, 52, 62) if hover else (110, 38, 48),
                             self.quit_button, border_radius=23)
            pygame.draw.rect(self.screen, (245, 195, 70), self.quit_button, 3,
                             border_radius=23)
            self.text(self.t("quit_button"), self.font_small, (255, 235, 220),
                      self.quit_button.centerx, self.quit_button.centery,
                      shadow=False)
            for rect, label, code in ((self.lang_ar_button, "عربي", "ar"),
                                      (self.lang_en_button, "English", "en")):
                selected = self.lang == code
                hover = rect.collidepoint(self.mouse_pos)
                pygame.draw.rect(self.screen,
                                 (245, 179, 1) if selected else
                                 (74, 62, 128) if hover else (52, 42, 96),
                                 rect, border_radius=23)
                pygame.draw.rect(self.screen, (245, 195, 70), rect, 3, border_radius=23)
                self.text(label, self.font_small,
                          (58, 28, 0) if selected else (255, 235, 170),
                          rect.centerx, rect.centery, shadow=False,
                          arabic=(code == "ar"))
            self.text(self.t("title"), self.font_big, (255, 215, 80), W // 2, 142)
            self.text(self.t("subtitle"), self.font_mid, (255, 255, 255), W // 2, 218)
            self.text(self.t("tagline"), self.font_small, (230, 240, 255), W // 2, 276)
            hover = self.start_button.collidepoint(self.mouse_pos)
            pygame.draw.rect(self.screen, (255, 205, 55) if hover else (245, 179, 1),
                             self.start_button, border_radius=36)
            pygame.draw.rect(self.screen, (120, 74, 0), self.start_button, 4, border_radius=36)
            self.text(self.t("start"), self.font_mid, (58, 28, 0), W // 2,
                      self.start_button.centery, shadow=False)
            hover = self.shop_button.collidepoint(self.mouse_pos)
            pygame.draw.rect(self.screen, (255, 205, 55) if hover else (245, 179, 1),
                             self.shop_button, border_radius=29)
            pygame.draw.rect(self.screen, (120, 74, 0), self.shop_button, 4,
                             border_radius=29)
            self.text(self.t("shop_button"), self.font_mid, (58, 28, 0), W // 2,
                      self.shop_button.centery, shadow=False)
            pygame.draw.ellipse(self.screen, (245, 190, 40), (34, 132, 24, 32))
            pygame.draw.ellipse(self.screen, (255, 220, 90), (34, 132, 24, 32), 3)
            self.text_left(self.t("wallet", coins=self.wallet), self.font_hud,
                           (255, 225, 120), 68, 148, shadow=False)
            hover = self.patch_button.collidepoint(self.mouse_pos)
            pygame.draw.rect(self.screen, (74, 62, 128) if hover else (52, 42, 96),
                             self.patch_button, border_radius=29)
            pygame.draw.rect(self.screen, (245, 195, 70), self.patch_button, 3, border_radius=29)
            self.text(self.t("patch_button"), self.font_mid, (255, 235, 170),
                      W // 2, self.patch_button.centery, shadow=False)
            hover = self.settings_button.collidepoint(self.mouse_pos)
            pygame.draw.rect(self.screen, (74, 62, 128) if hover else (52, 42, 96),
                             self.settings_button, border_radius=27)
            pygame.draw.rect(self.screen, (245, 195, 70), self.settings_button, 3,
                             border_radius=27)
            self.text(self.t("settings_button"), self.font_mid, (255, 235, 170),
                      W // 2, self.settings_button.centery, shadow=False)
            self.text(self.t("menu_keys"), self.font_small,
                      (255, 255, 255), W // 2, 556)
            self.text(self.t("controls_move"),
                      self.font_small, (220, 230, 245), W // 2, 588)
            self.text(self.t("controls_other"),
                      self.font_small, (220, 230, 245), W // 2, 618)
            self.text(self.t("controls_screen"),
                      self.font_small, (220, 230, 245), W // 2, 646)
            if self.update_state == "available":
                pygame.draw.rect(self.screen, (24, 90, 50),
                                 (W // 2 - 330, 668, 660, 42), border_radius=21)
                self.text(self.t("update_available", version=self.update_version),
                          self.font_small, (190, 255, 205), W // 2, 690, shadow=False)
            elif self.update_state == "downloading":
                pygame.draw.rect(self.screen, (40, 40, 70),
                                 (W // 2 - 330, 668, 660, 42), border_radius=21)
                pygame.draw.rect(self.screen, (70, 200, 120),
                                 (W // 2 - 330, 668, int(660 * self.download_progress), 42),
                                 border_radius=21)
                self.text(self.t("update_downloading",
                                 percent=int(self.download_progress * 100)),
                          self.font_small, (255, 255, 255), W // 2, 690, shadow=False)
            elif self.update_state == "error":
                self.text(self.t("update_error"),
                          self.font_small, (255, 150, 150), W // 2, 690)
        elif self.state == "shop":
            self.draw_shop()
        elif self.state == "patch":
            self.draw_patch_notes()
        elif self.state == "settings":
            self.draw_settings()
        elif self.state == "pause":
            self.draw_pause_menu()
        elif self.state == "clear":
            nxt = self.t("clear_next") if self.level_idx < 2 else self.t("clear_result")
            self.overlay(self.t("clear_title"),
                         [self.level_name(), self.t("coins", coins=self.coins_total), nxt],
                         color=(140, 245, 160))
        elif self.state == "over":
            self.overlay(self.t("over_title"),
                         [self.t("over_coins", coins=self.coins_total),
                          self.t("play_again")],
                         color=(255, 120, 120))
        elif self.state == "win":
            mm, ss = divmod(int(self.time), 60)
            self.overlay(self.t("win_title"),
                         [self.t("coins", coins=self.coins_total),
                          self.t("time", time=f"{mm:02d}:{ss:02d}"),
                          self.t("play_again")], color=(140, 245, 160))


def main():
    pygame.init()
    initial = load_settings()
    windowed_size = tuple(initial["window_size"])
    fullscreen = initial["fullscreen"]
    if fullscreen:
        window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        window = pygame.display.set_mode(windowed_size, pygame.RESIZABLE)
    pygame.display.set_caption("مغامرة الشامي")
    canvas = pygame.Surface((W, H))          # سطح اللعبة الداخلي 1280×720 دائمًا
    clock = pygame.time.Clock()
    game = Game(canvas)
    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.VIDEORESIZE and not fullscreen:
                windowed_size = (max(ev.w, 320), max(ev.h, 180))
                window = pygame.display.set_mode(windowed_size, pygame.RESIZABLE)
            elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_F11:
                fullscreen = not fullscreen
                game.settings["fullscreen"] = fullscreen
                game.save_all_settings()
                if fullscreen:
                    windowed_size = window.get_size()
                    window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                else:
                    window = pygame.display.set_mode(windowed_size, pygame.RESIZABLE)
            else:
                if ev.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION):
                    win_w, win_h = window.get_size()
                    scale = min(win_w / W, win_h / H)
                    ox, oy = (win_w - W * scale) / 2, (win_h - H * scale) / 2
                    ev.pos = (int((ev.pos[0] - ox) / scale),
                              int((ev.pos[1] - oy) / scale))
                if not game.handle_event(ev):
                    running = False
        pressed = pygame.key.get_pressed()
        keys = {k for k in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_d,
                            pygame.K_SPACE, pygame.K_w, pygame.K_UP,
                            pygame.K_LSHIFT, pygame.K_RSHIFT) if pressed[k]}
        if game.display_request:
            kind, value = game.display_request
            game.display_request = None
            if kind == "fullscreen":
                fullscreen = bool(value)
                if fullscreen:
                    windowed_size = window.get_size()
                    window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                else:
                    windowed_size = tuple(game.settings["window_size"])
                    window = pygame.display.set_mode(windowed_size, pygame.RESIZABLE)
            elif kind == "window" and not fullscreen:
                windowed_size = tuple(value)
                window = pygame.display.set_mode(windowed_size, pygame.RESIZABLE)
        game.update(dt, keys)
        if game.quit_requested:
            running = False
        game.draw()
        # تكبير/تصغير السطح الداخلي ليناسب النافذة مع الحفاظ على 16:9 وأشرطة سوداء
        win_w, win_h = window.get_size()
        scale = min(win_w / W, win_h / H)
        size = (max(1, int(W * scale)), max(1, int(H * scale)))
        window.fill((0, 0, 0))
        scaler = (pygame.transform.smoothscale
                  if game.settings["quality"] == "high" else pygame.transform.scale)
        window.blit(scaler(canvas, size),
                    ((win_w - size[0]) // 2, (win_h - size[1]) // 2))
        pygame.display.flip()
    pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
