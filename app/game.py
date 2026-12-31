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
VERSION = "1.6"
UPDATE_INFO_URL = ("https://raw.githubusercontent.com/OmarDevelper062/"
                   "mughamara-alshami/main/version.json")


# ملاحظات التحديث: أضف إصدارًا جديدًا في أول القائمة عند كل تحديث.
PATCH_NOTES = [
    {
        "version": "1.6",
        "title": "إصلاح اهتزاز الشخصية",
        "title_en": "Character shaking fix",
        "items": [
            "إصلاح اهتزاز البطل وهو واقف أو راكض: صارت وقفته ثابتة تمامًا وحركته ناعمة بدون رجفة",
            "تثبيت قدمي البطل على الأرض أثناء الركض، وحركة الجسم صارت أخف وأنعم",
            "تنعيم توقيت الإطارات والكاميرا حتى ما تتذبذب الحركة مع تذبذب مؤقّت الجهاز",
        ],
        "items_en": [
            "Fixed the hero shaking while standing or running: he now stands perfectly still and moves smoothly with no vibration",
            "The hero's feet stay planted on the ground while running, with gentler body motion",
            "Smoothed frame timing and camera so movement no longer judders with timer jitter",
        ],
    },
    {
        "version": "1.5",
        "title": "15 مرحلة عبر كل سوريا",
        "title_en": "15 levels across all of Syria",
        "items": [
            "صارت اللعبة 15 مرحلة تغطي محافظات سوريا الـ14 كلها، وتدمر هي الختام الكبير",
            "المراحل 1-8: أزقة الشام (دمشق)، معلولا (ريف دمشق)، قلعة حلب (حلب)، نواعير حماة (حماة)، قلعة الحصن (حمص)، المدن الميتة (إدلب)، كورنيش اللاذقية (اللاذقية)، جزيرة أرواد (طرطوس)",
            "المراحل 9-15: المدرج الروماني ببصرى (درعا)، قنوات الرومانية (السويداء)، قلعة جعبر (الرقة)، الجسر المعلق بدير الزور (دير الزور)، نهر الخابور (الحسكة)، تلال القنيطرة (القنيطرة)، وتدمر (حمص)",
            "خلفيات جديدة مرسومة بطبقات لكل معلم: نواعير تدور، بحر ومنارة، جسر معلق، أعمدة تدمر، وتلال خضرا وجبل ثلجي",
            "شكل جديد للبطل أجمل وأوضح: وجه وشارب وطربوش وصديرية مطرزة، وحركته صارت أنعم مع قفز وهبوط حيوي",
            "الأعداء والليرات والمنصات صار شكلها أنظف ومظلل، وكل مرحلة أطول وأصعب شوي من اللي قبلها",
            "تقدمك بينحفظ تلقائيًا، ومحفظتك وسكناتك وثيماتك بيضلوا مثل ما هم، وأول 3 مراحل مفتوحة",
        ],
        "items_en": [
            "The game now has 15 levels covering all 14 Syrian governorates, with Palmyra as the grand finale",
            "Levels 1-8: Damascus Alleys (Damascus), Maaloula (Rif Dimashq), Aleppo Citadel (Aleppo), Hama Norias (Hama), Krak des Chevaliers (Homs), Dead Cities (Idlib), Latakia Corniche (Latakia), Arwad Island (Tartus)",
            "Levels 9-15: Bosra Roman Theatre (Daraa), Roman Qanawat (As-Suwayda), Qal'at Ja'bar (Raqqa), Deir ez-Zor Suspension Bridge (Deir ez-Zor), Khabur River (Hasakah), Quneitra Hills (Quneitra), and Palmyra (Homs)",
            "New layered illustrated backgrounds for every landmark: turning norias, sea and lighthouse, a suspension bridge, Palmyra's columns, green hills and a snowy mountain",
            "A nicer, clearer new hero: face, mustache, tarboush and embroidered vest, with livelier run, jump and landing motion",
            "Enemies, liras and platforms look cleaner and shaded, and each level is a bit longer and harder than the one before",
            "Your progress is saved automatically, your wallet, skins and themes stay as they are, and the first 3 levels are open",
        ],
    },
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
        "tagline": "15 مرحلة عبر محافظات سوريا الـ14: من أزقة الشام حتى تدمر",
        "start": "ابدأ اللعب",
        "levels_button": "المراحل",
        "levels_title": "اختيار المرحلة",
        "levels_hint": "الأسهم للاختيار  •  Enter للعب  •  Esc رجوع",
        "level_locked": "مقفلة",
        "level_done": "خلصتها ✓",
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
        "menu_keys": "Enter للبدء   •   V للمراحل   •   S للمتجر   •   N لملاحظات التحديث   •   Esc للإعدادات",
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
        "tagline": "15 levels across all 14 Syrian governorates: Damascus to Palmyra",
        "start": "Start Game",
        "levels_button": "Levels",
        "levels_title": "Level Select",
        "levels_hint": "Arrows select  •  Enter play  •  Esc back",
        "level_locked": "Locked",
        "level_done": "Done ✓",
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
        "menu_keys": "Enter start   •   V levels   •   S shop   •   N patch notes   •   Esc settings",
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
                "hat": (205, 32, 42), "hat2": (225, 52, 60), "pants": (240, 236, 225),
                "cape": None, "trim": (245, 195, 70), "shoe": (128, 78, 42),
                "skin": (246, 196, 154), "hair": (52, 36, 28)},
    "hero": {"vest": (30, 80, 200), "shirt": (40, 110, 235), "belt": (245, 195, 70),
             "hat": (30, 80, 200), "hat2": (60, 130, 245), "pants": (35, 60, 160),
             "cape": (205, 32, 42), "trim": (255, 225, 120), "shoe": (176, 36, 44),
             "skin": (246, 196, 154), "hair": (44, 32, 26)},
    "ninja": {"vest": (35, 35, 45), "shirt": (45, 45, 58), "belt": (205, 32, 42),
              "hat": (25, 25, 32), "hat2": (45, 45, 58), "pants": (35, 35, 45),
              "cape": None, "trim": (205, 52, 58), "shoe": (28, 28, 36),
              "skin": (240, 188, 146), "hair": (24, 20, 20)},
    "golden": {"vest": (212, 160, 32), "shirt": (255, 225, 130), "belt": (160, 110, 10),
               "hat": (232, 184, 48), "hat2": (255, 215, 90), "pants": (240, 210, 120),
               "cape": (238, 210, 134), "trim": (255, 244, 190), "shoe": (176, 124, 22),
               "skin": (248, 202, 160), "hair": (74, 50, 28)},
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
    "unlocked_level": 2,
    "completed_levels": [],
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
    try:
        settings["unlocked_level"] = max(0, min(LEVEL_COUNT - 1,
                                                int(settings["unlocked_level"])))
    except (TypeError, ValueError):
        settings["unlocked_level"] = 2
    done = settings["completed_levels"]
    settings["completed_levels"] = sorted(
        {int(x) for x in done if isinstance(x, int)
         and 0 <= x <= LEVEL_COUNT - 1}
    ) if isinstance(done, list) else []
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
# (الاسم عربي، الاسم إنجليزي، المحافظة عربي، المحافظة إنجليزي، العرض،
#  سماء علوية، سماء سفلية، لون الطبقة البعيدة، الديكور، أنواع الأعداء)
# 15 مرحلة تغطي محافظات سوريا الـ14 كلها + تدمر ختامًا (حمص مرتين).
LEVEL_DEFS = [
    ("أزقة الشام", "Damascus Alleys", "دمشق", "Damascus", 3400,
     (66, 144, 224), (196, 230, 248), (188, 158, 118), "alleys",
     ["rat", "bee"]),
    ("معلولا", "Maaloula", "ريف دمشق", "Rif Dimashq", 3650,
     (78, 152, 218), (214, 238, 240), (196, 168, 128), "maaloula",
     ["rat", "scorpion", "bee"]),
    ("قلعة حلب", "Aleppo Citadel", "حلب", "Aleppo", 3900,
     (58, 130, 212), (202, 234, 244), (190, 160, 116), "citadel",
     ["scorpion", "bee", "rat"]),
    ("نواعير حماة", "Hama Norias", "حماة", "Hama", 4150,
     (70, 164, 216), (206, 242, 236), (168, 178, 138), "norias",
     ["rat", "bee", "scorpion"]),
    ("قلعة الحصن", "Krak des Chevaliers", "حمص", "Homs", 4400,
     (72, 148, 206), (212, 236, 224), (158, 172, 122), "krak",
     ["scorpion", "rat", "bee"]),
    ("المدن الميتة", "Dead Cities", "إدلب", "Idlib", 4650,
     (96, 146, 200), (238, 224, 188), (198, 178, 138), "deadcities",
     ["scorpion", "bee", "rat", "scorpion"]),
    ("كورنيش اللاذقية", "Latakia Corniche", "اللاذقية", "Latakia", 4900,
     (56, 166, 228), (192, 240, 250), (176, 196, 198), "coast",
     ["bee", "rat", "bee"]),
    ("جزيرة أرواد", "Arwad Island", "طرطوس", "Tartus", 5150,
     (62, 158, 222), (200, 240, 246), (182, 188, 168), "arwad",
     ["rat", "bee", "scorpion"]),
    ("المدرج الروماني ببصرى", "Bosra Roman Theatre", "درعا", "Daraa", 5400,
     (108, 150, 198), (248, 226, 182), (128, 118, 112), "bosra",
     ["rat", "scorpion", "bee", "scorpion"]),
    ("قنوات الرومانية", "Roman Qanawat", "السويداء", "As-Suwayda", 5650,
     (92, 142, 198), (236, 224, 198), (140, 128, 118), "qanawat",
     ["scorpion", "rat", "bee", "scorpion"]),
    ("قلعة جعبر", "Qal'at Ja'bar", "الرقة", "Raqqa", 5900,
     (84, 152, 210), (222, 238, 232), (188, 170, 130), "jabar",
     ["bee", "scorpion", "rat", "bee"]),
    ("الجسر المعلق بدير الزور", "Deir ez-Zor Bridge",
     "دير الزور", "Deir ez-Zor", 6150,
     (116, 154, 194), (250, 216, 172), (196, 172, 132), "bridge",
     ["scorpion", "bee", "rat", "scorpion"]),
    ("نهر الخابور", "Khabur River", "الحسكة", "Hasakah", 6400,
     (74, 168, 214), (214, 244, 230), (186, 190, 128), "khabur",
     ["rat", "bee", "scorpion", "bee"]),
    ("تلال القنيطرة", "Quneitra Hills", "القنيطرة", "Quneitra", 6600,
     (80, 156, 208), (216, 240, 228), (150, 176, 132), "quneitra",
     ["scorpion", "bee", "rat", "scorpion", "bee"]),
    ("تدمر", "Palmyra", "حمص", "Homs", 6800,
     (126, 160, 200), (255, 226, 176), (220, 198, 152), "palmyra",
     ["scorpion", "bee", "scorpion", "rat", "bee"]),
]
LEVEL_COUNT = len(LEVEL_DEFS)


def make_level(idx):
    rng = random.Random(1000 + idx * 77)
    (name, name_en, gov, gov_en, width, sky_top, sky_bot,
     far, decor, kinds) = LEVEL_DEFS[idx]
    ground_y = 620
    plats = [pygame.Rect(0, ground_y, width, H - ground_y)]
    height_sets = [
        [500, 430, 360, 470, 400],
        [470, 390, 500, 340, 430],
        [520, 440, 380, 320, 460],
        [450, 360, 490, 400, 330],
    ]
    heights = height_sets[idx % len(height_sets)]
    x = 420
    while x < width - 500:
        y = rng.choice(heights)
        w = rng.choice([180, 240, 300])
        plats.append(pygame.Rect(x, y, w, 34))
        if rng.random() < 0.6 + min(0.25, idx * 0.02):
            plats.append(pygame.Rect(x + w + 90, max(240, y - 110), 170, 30))
        x += w + rng.choice([260, 340, 420])
    coins = []
    for p in plats[1:]:
        for cx in range(p.x + 30, p.right - 20, 55):
            coins.append([cx, p.y - 42, False])
    for cx in range(600, width - 400, 700):
        coins.append([cx, ground_y - 60, False])
    enemies = []
    ex = 900
    i = 0
    gap_lo = max(320, 540 - idx * 14)
    speed_base = min(210, 68 + idx * 10)
    while ex < width - 600:
        kind = kinds[i % len(kinds)]
        y = ground_y - 46 if kind != "bee" else rng.choice([330, 400])
        speed = min(240, speed_base + (30 if kind == "bee" else 0))
        enemies.append({"kind": kind, "x": float(ex), "y": float(y),
                        "x0": ex - 130, "x1": ex + 130, "dir": 1,
                        "speed": speed,
                        "alive": True, "phase": rng.uniform(0, 6)})
        ex += rng.choice([gap_lo, gap_lo + 120, gap_lo + 240]); i += 1
    powers = [
        {"kind": "falafel", "x": width // 3, "y": 300, "taken": False},
        {"kind": "tea", "x": 2 * width // 3, "y": 300, "taken": False},
    ]
    if idx >= 6:
        powers.append({"kind": "falafel", "x": width // 2, "y": 280, "taken": False})
    return {"name": name, "name_en": name_en, "gov": gov, "gov_en": gov_en,
            "width": width, "ground_y": ground_y,
            "plats": plats, "coins": coins, "enemies": enemies,
            "powers": powers, "goal_x": width - 260,
            "sky": (sky_top, sky_bot), "far": far, "decor": decor}


# ---------------------------------------------------------------- ألوان الرسم
def _shade(color, factor):
    """لون أفتح (factor>1) أو أغمق (factor<1) مع قصّ للقيم."""
    return tuple(max(0, min(255, int(c * factor))) for c in color[:3])


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _muted(color, t=0.35):
    """اخفت اللون نحو الرمادي حتى تبقى الخلفية وراء اللعب بصريًا."""
    gray = sum(color[:3]) // 3
    return tuple(int(c + (gray - c) * t) for c in color[:3])


_VIGNETTE = None
_SURF_CACHE = {}


def _cached(key, maker):
    surf = _SURF_CACHE.get(key)
    if surf is None:
        surf = maker()
        _SURF_CACHE[key] = surf
    return surf


def _vignette_surface():
    global _VIGNETTE
    if _VIGNETTE is None:
        surf = pygame.Surface((W, H), pygame.SRCALPHA)
        steps = 26
        for i in range(steps):
            alpha = int(74 * (1 - i / steps) ** 2)
            inset = i * 4
            pygame.draw.rect(surf, (16, 10, 34, alpha),
                             (inset, inset, W - inset * 2, H - inset * 2), 4)
        _VIGNETTE = surf
    return _VIGNETTE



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
        self.state = "menu"   # menu / levels / shop / patch / settings / play / pause / clear / over / win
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
        self.unlocked_level = self.settings["unlocked_level"]
        self.completed_levels = list(self.settings["completed_levels"])
        self.levels_index = min(self.unlocked_level, LEVEL_COUNT - 1)
        self.start_button = pygame.Rect(W // 2 - 170, 288, 340, 58)
        self.levels_button = pygame.Rect(W // 2 - 170, 356, 164, 50)
        self.shop_button = pygame.Rect(W // 2 + 6, 356, 164, 50)
        self.patch_button = pygame.Rect(W // 2 - 170, 416, 164, 50)
        self.settings_button = pygame.Rect(W // 2 + 6, 416, 164, 50)
        self.levels_back_button = pygame.Rect(W // 2 - 130, 626, 260, 50)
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
        self.squash_t = 0.0      # انضغاط الهبوط (squash and stretch)

    def continue_level(self):
        for i in range(LEVEL_COUNT):
            if i <= self.unlocked_level and i not in self.completed_levels:
                return i
        return 0

    def start_game(self, idx=None):
        if idx is None:
            idx = self.continue_level()
        idx = max(0, min(LEVEL_COUNT - 1, idx))
        if idx > self.unlocked_level:
            idx = self.unlocked_level
        self.hearts = 3
        self.coins_total = 0
        self.shield_on = False
        self.freeze_t = 0.0
        self.double_on = False
        self.magnet_t = 0.0
        self.time = 0.0
        self.load_level(idx)
        self.state = "play"

    def level_card_rect(self, i):
        cols, cw, ch, gap = 5, 224, 118, 16
        x0 = (W - (cols * cw + (cols - 1) * gap)) // 2
        return pygame.Rect(x0 + (i % cols) * (cw + gap),
                           148 + (i // cols) * (ch + gap), cw, ch)

    def open_levels(self):
        self.state = "levels"
        self.levels_index = self.continue_level()
        self.play("coin")

    def mark_level_cleared(self):
        if self.level_idx not in self.completed_levels:
            self.completed_levels.append(self.level_idx)
            self.completed_levels.sort()
        self.unlocked_level = max(
            self.unlocked_level, min(LEVEL_COUNT - 1, self.level_idx + 1))
        self.save_all_settings()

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
        self.settings["unlocked_level"] = self.unlocked_level
        self.settings["completed_levels"] = list(self.completed_levels)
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

    def level_governorate(self):
        return self.lv["gov"] if self.lang == "ar" else self.lv["gov_en"]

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
            elif self.state == "menu" and self.levels_button.collidepoint(ev.pos):
                self.open_levels()
            elif self.state == "levels":
                if self.levels_back_button.collidepoint(ev.pos):
                    self.state = "menu"
                    self.play("coin")
                else:
                    for i in range(LEVEL_COUNT):
                        if self.level_card_rect(i).collidepoint(ev.pos):
                            self.levels_index = i
                            if i <= self.unlocked_level:
                                self.start_game(i)
                            else:
                                self.play("hurt")
                            break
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
        if self.state == "levels":
            if ev.key == pygame.K_ESCAPE:
                self.state = "menu"
            elif ev.key in (pygame.K_LEFT, pygame.K_RIGHT):
                step = -1 if ev.key == pygame.K_LEFT else 1
                if self.lang == "ar":
                    step = -step
                self.levels_index = max(0, min(LEVEL_COUNT - 1,
                                               self.levels_index + step))
            elif ev.key == pygame.K_DOWN:
                self.levels_index = min(LEVEL_COUNT - 1, self.levels_index + 5)
            elif ev.key == pygame.K_UP:
                self.levels_index = max(0, self.levels_index - 5)
            elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                if self.levels_index <= self.unlocked_level:
                    self.start_game(self.levels_index)
                else:
                    self.play("hurt")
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
        elif self.state == "menu" and ev.key == pygame.K_v:
            self.open_levels()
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
            if self.level_idx >= LEVEL_COUNT - 1:
                self.state = "win"; self.play("win")
            else:
                self.load_level(self.level_idx + 1); self.state = "play"
        elif self.state in ("over", "win") and ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.start_game(0)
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
        self.squash_t = max(0.0, self.squash_t - dt)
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
        was_grounded = self.on_ground
        fall_speed = self.vy
        steps = max(1, int(dt / (1 / 120)) + 1)   # خطوات فرعية ضد الاختراق
        h = dt / steps
        for _ in range(steps):
            self._physics_step(h, move, run)
        if self.on_ground and not was_grounded and fall_speed > 320:
            self.squash_t = 0.18   # انضغاط عند الهبوط من قفزة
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
            self.mark_level_cleared()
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

    def draw_levels(self):
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((14, 12, 34, 246))
        self.screen.blit(veil, (0, 0))
        self.text(self.t("levels_title"), self.font_big, (255, 215, 80), W // 2, 66)
        self.text(self.t("levels_hint"), self.font_small, (200, 212, 232), W // 2, 118)
        for i, (name, name_en, gov, gov_en, *_rest) in enumerate(LEVEL_DEFS):
            rect = self.level_card_rect(i)
            locked = i > self.unlocked_level
            done = i in self.completed_levels
            selected = i == self.levels_index
            hover = rect.collidepoint(self.mouse_pos)
            bg = (52, 48, 66) if locked else (58, 48, 102) if hover else (40, 34, 74)
            pygame.draw.rect(self.screen, bg, rect, border_radius=18)
            pygame.draw.rect(self.screen, _shade(bg, 1.18),
                             (rect.x, rect.y, rect.w, 34),
                             border_top_left_radius=18, border_top_right_radius=18)
            border = (245, 195, 70) if selected else (110, 100, 130) if locked else (150, 130, 190)
            pygame.draw.rect(self.screen, border, rect, 4 if selected else 2,
                             border_radius=18)
            num_col = (150, 145, 165) if locked else (255, 215, 80)
            self.text(str(i + 1), self.font_hud, num_col,
                      rect.centerx, rect.y + 19, shadow=False, arabic=False)
            label = name if self.lang == "ar" else name_en
            lab_col = (165, 160, 180) if locked else (255, 244, 214)
            if self._text_w(label, self.font_desc) <= rect.w - 18:
                lab_font = self._fit_font(label, [self.font_name, self.font_desc],
                                          rect.w - 18)
                self.text(label, lab_font, lab_col,
                          rect.centerx, rect.y + 46, shadow=False)
                gov_y = rect.y + 72
            else:
                lines = self._wrap_text(label, self.font_hint, rect.w - 18)[:2]
                for li, line in enumerate(lines):
                    self.text(line, self.font_hint, lab_col,
                              rect.centerx, rect.y + 38 + li * 22, shadow=False)
                gov_y = rect.y + 80
            gov_label = gov if self.lang == "ar" else gov_en
            gov_font = self._fit_font(gov_label, [self.font_hint, self.font_key],
                                      rect.w - 18)
            self.text(gov_label, gov_font,
                      (140, 136, 156) if locked else (178, 216, 240),
                      rect.centerx, gov_y, shadow=False)
            if locked:
                lx, ly = rect.centerx, rect.y + 100
                pygame.draw.arc(self.screen, (190, 185, 205),
                                (lx - 11, ly - 14, 22, 22), 0, math.pi, 4)
                pygame.draw.rect(self.screen, (190, 185, 205),
                                 (lx - 14, ly - 4, 28, 18), border_radius=4)
                pygame.draw.circle(self.screen, (52, 48, 66), (lx, ly + 4), 4)
            elif done:
                self.text(self.t("level_done"), self.font_hint, (150, 240, 160),
                          rect.centerx, rect.y + 100, shadow=False)
        hover = self.levels_back_button.collidepoint(self.mouse_pos)
        pygame.draw.rect(self.screen, (255, 205, 55) if hover else (245, 179, 1),
                         self.levels_back_button, border_radius=25)
        pygame.draw.rect(self.screen, (120, 74, 0), self.levels_back_button, 4,
                         border_radius=25)
        self.text(self.t("back"), self.font_mid, (58, 28, 0),
                  self.levels_back_button.centerx,
                  self.levels_back_button.centery, shadow=False)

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

    # ---------- رسم الخلفيات التراثية
    def _rep_x(self, spacing, factor, offset=0):
        """مواضع x لعنصر يتكرر مع بارالاكس بعامل factor."""
        cam = round(self.cam)
        start = -int((cam * factor + offset) % spacing) - spacing
        x = start
        while x < W + spacing:
            yield x
            x += spacing

    def _landmark_x(self, base, factor, span, margin):
        return int(base - round(self.cam) * factor) % span - margin

    def _arch_win(self, x, y, w, h, color, frame=None):
        if frame:
            pygame.draw.rect(self.screen, frame, (x - 3, y - 3, w + 6, h + 6),
                             border_top_left_radius=w // 2 + 3,
                             border_top_right_radius=w // 2 + 3)
        pygame.draw.rect(self.screen, color, (x, y, w, h),
                         border_top_left_radius=w // 2,
                         border_top_right_radius=w // 2)
        pygame.draw.line(self.screen, _shade(color, 1.7),
                         (x + w // 2, y + 4), (x + w // 2, y + h - 3), 2)

    def _house(self, x, base, w, h, wall, roof=(150, 104, 72), windows=2,
               balcony=False):
        """بيت حجري بوجه مضاء ووجه مظلل وسقف ونوافذ مقوسة."""
        s = self.screen
        pygame.draw.rect(s, _shade(wall, 0.78), (x + w - 14, base - h + 10, 14, h - 10))
        pygame.draw.rect(s, wall, (x, base - h, w, h))
        pygame.draw.rect(s, _shade(wall, 1.12), (x, base - h, 10, h))
        pygame.draw.polygon(s, roof, [(x - 8, base - h), (x + w // 2, base - h - 30),
                                      (x + w + 8, base - h)])
        pygame.draw.polygon(s, _shade(roof, 0.72),
                             [(x + w // 2, base - h - 30), (x + w + 8, base - h),
                              (x + w // 2, base - h)])
        for row in range(1, 4):
            yy = base - h + row * h // 4
            pygame.draw.line(s, _shade(wall, 0.86), (x + 4, yy), (x + w - 18, yy), 2)
        for i in range(windows):
            wx = x + 16 + i * max(34, (w - 52) // max(1, windows))
            self._arch_win(wx, base - h + 26, 24, 40, (86, 64, 48),
                           _shade(wall, 1.18))
            if h > 150:
                self._arch_win(wx, base - 74, 24, 40, (86, 64, 48),
                               _shade(wall, 1.18))
        if balcony:
            by = base - h + 78
            pygame.draw.rect(s, (122, 84, 52), (x + 10, by, w - 34, 12))
            for bx in range(x + 14, x + w - 28, 12):
                pygame.draw.line(s, (96, 64, 38), (bx, by - 22), (bx, by), 3)
            pygame.draw.rect(s, (96, 64, 38), (x + 10, by - 26, w - 34, 5))
        pygame.draw.rect(s, (96, 64, 38), (x + w // 2 - 15, base - 52, 30, 52),
                         border_top_left_radius=15, border_top_right_radius=15)

    def _tree(self, x, base, scale=1.0, leaf=(74, 148, 78), trunk=(104, 74, 46)):
        s = self.screen
        th = int(74 * scale)
        pygame.draw.polygon(s, trunk, [(x - 6 * scale, base), (x - 3 * scale, base - th),
                                       (x + 4 * scale, base - th), (x + 8 * scale, base)])
        pygame.draw.line(s, trunk, (x, base - th + 14), (x - 26 * scale, base - th - 16),
                         max(3, int(6 * scale)))
        pygame.draw.line(s, trunk, (x, base - th + 10), (x + 28 * scale, base - th - 20),
                         max(3, int(6 * scale)))
        for dx, dy, r, f in ((-30, -8, 34, 0.82), (30, -12, 36, 0.9),
                             (0, -38, 44, 1.0), (-14, -24, 34, 1.12),
                             (16, -30, 30, 1.18)):
            pygame.draw.circle(s, _shade(leaf, f),
                               (int(x + dx * scale), int(base - th + dy * scale)),
                               int(r * scale))
        for dx, dy in ((-18, -52), (10, -64), (26, -36)):
            pygame.draw.circle(s, _shade(leaf, 1.32),
                               (int(x + dx * scale), int(base - th + dy * scale)),
                               max(3, int(7 * scale)))

    def _palm(self, x, base, scale=1.0):
        s = self.screen
        top = (x + 22 * scale, base - 150 * scale)
        pts = [(x + 22 * scale * (t / 8) ** 2, base - 150 * scale * t / 8)
               for t in range(9)]
        pygame.draw.lines(s, (128, 94, 58), False, pts, max(4, int(9 * scale)))
        for a in (-2.7, -2.1, -1.5, -0.9, -0.3, 0.25):
            pts = []
            for t in range(9):
                tt = t / 8
                pts.append((top[0] + math.cos(a) * 86 * scale * tt,
                            top[1] + math.sin(a) * 46 * scale * tt
                            + 52 * scale * tt * tt))
            pygame.draw.lines(s, (62, 146, 76), False, pts, max(3, int(6 * scale)))
        for dx in (-8, 4, 14):
            pygame.draw.circle(s, (150, 104, 52),
                               (int(top[0] + dx * scale), int(top[1] + 10 * scale)),
                               max(3, int(7 * scale)))

    def _cypress(self, x, base, scale=1.0):
        s = self.screen
        pygame.draw.rect(s, (104, 74, 46), (x - 4, base - 26 * scale, 8, 26 * scale))
        for i, f in enumerate((0.8, 0.95, 1.1)):
            wdt = (30 - i * 7) * scale
            y0 = base - (26 + i * 52) * scale
            pygame.draw.polygon(s, _shade((52, 116, 66), f),
                                 [(x - wdt / 2, y0), (x, y0 - 78 * scale),
                                  (x + wdt / 2, y0)])

    def _column(self, x, base, h, color, broken=False):
        s = self.screen
        w = 30
        pygame.draw.rect(s, _shade(color, 0.8), (x - 7, base - 14, w + 14, 14))
        pygame.draw.rect(s, color, (x, base - h, w, h - 12))
        pygame.draw.rect(s, _shade(color, 1.14), (x, base - h, 8, h - 12))
        pygame.draw.rect(s, _shade(color, 0.72), (x + w - 8, base - h, 8, h - 12))
        for fx in range(7, w, 7):
            pygame.draw.line(s, _shade(color, 0.84), (x + fx, base - h + 8),
                             (x + fx, base - 16), 2)
        if broken:
            pygame.draw.polygon(s, _shade(color, 1.05),
                                [(x - 3, base - h), (x + 10, base - h - 16),
                                 (x + 22, base - h - 6), (x + w + 3, base - h - 20),
                                 (x + w + 3, base - h)])
        else:
            pygame.draw.rect(s, _shade(color, 1.06), (x - 8, base - h - 20, w + 16, 20))
            pygame.draw.rect(s, _shade(color, 0.82), (x - 8, base - h - 6, w + 16, 6))

    def _lantern(self, x, y, scale=1.0, glow=True):
        s = self.screen
        if glow:
            def _make_halo():
                halo = pygame.Surface((90, 90), pygame.SRCALPHA)
                pygame.draw.circle(halo, (255, 196, 84, 46), (45, 45), 44)
                pygame.draw.circle(halo, (255, 214, 120, 60), (45, 45), 27)
                return halo
            s.blit(_cached("lantern_halo", _make_halo), (x - 45, y - 45))
        pygame.draw.polygon(s, (92, 62, 34),
                            [(x - 17 * scale, y - 20 * scale),
                             (x + 17 * scale, y - 20 * scale),
                             (x + 11 * scale, y + 22 * scale),
                             (x - 11 * scale, y + 22 * scale)])
        pygame.draw.polygon(s, (255, 198, 84),
                            [(x - 12 * scale, y - 14 * scale),
                             (x + 12 * scale, y - 14 * scale),
                             (x + 8 * scale, y + 17 * scale),
                             (x - 8 * scale, y + 17 * scale)])
        pygame.draw.circle(s, (255, 240, 186), (int(x), int(y + 2)), int(7 * scale))
        pygame.draw.line(s, (92, 62, 34), (x, y - 20 * scale), (x, y - 30 * scale), 3)
        pygame.draw.circle(s, (92, 62, 34), (int(x), int(y - 33 * scale)), 4)

    def _castle(self, x, base, w, h, wall, flag=True, round_towers=False):
        """قلعة حجرية: سور بشرفات وبرجان وبوابة وعلم."""
        s = self.screen
        pygame.draw.rect(s, _shade(wall, 0.76), (x + w - 26, base - h + 16, 26, h - 16))
        pygame.draw.rect(s, wall, (x, base - h, w, h))
        pygame.draw.rect(s, _shade(wall, 1.12), (x, base - h, 16, h))
        for row in range(1, 5):
            yy = base - h + row * h // 5
            pygame.draw.line(s, _shade(wall, 0.87), (x + 6, yy), (x + w - 30, yy), 3)
            for bx in range(x + 30 + (row % 2) * 26, x + w - 40, 58):
                pygame.draw.line(s, _shade(wall, 0.87), (bx, yy - h // 5 + 4),
                                 (bx, yy - 3), 2)
        for bx in range(x + 4, x + w - 20, 36):
            pygame.draw.rect(s, _shade(wall, 1.05), (bx, base - h - 24, 20, 26))
        for tx, tw, th in ((x - 44, 72, h + 64), (x + w - 28, 72, h + 48)):
            if round_towers:
                pygame.draw.ellipse(s, _shade(wall, 0.9),
                                    (tx, base - th, tw, 34))
                pygame.draw.rect(s, _shade(wall, 0.96), (tx, base - th + 16, tw, th - 16))
                pygame.draw.rect(s, _shade(wall, 1.14), (tx + 6, base - th + 20, 14, th - 24))
                pygame.draw.rect(s, _shade(wall, 0.72), (tx + tw - 16, base - th + 20, 16, th - 24))
                pygame.draw.ellipse(s, _shade(wall, 1.08), (tx - 5, base - th - 12, tw + 10, 30))
            else:
                pygame.draw.rect(s, _shade(wall, 0.94), (tx, base - th, tw, th))
                pygame.draw.rect(s, _shade(wall, 1.14), (tx, base - th, 14, th))
                pygame.draw.rect(s, _shade(wall, 0.72), (tx + tw - 14, base - th, 14, th))
                for bx in range(tx + 2, tx + tw - 12, 20):
                    pygame.draw.rect(s, _shade(wall, 1.05), (bx, base - th - 20, 13, 22))
            self._arch_win(tx + tw // 2 - 9, base - th + 44, 18, 34, (70, 54, 40),
                           _shade(wall, 1.16))
            self._arch_win(tx + tw // 2 - 9, base - th + 118, 18, 34, (70, 54, 40),
                           _shade(wall, 1.16))
        gx = x + w // 2
        pygame.draw.rect(s, (82, 60, 40), (gx - 34, base - 104, 68, 104),
                         border_top_left_radius=34, border_top_right_radius=34)
        pygame.draw.rect(s, (58, 42, 28), (gx - 24, base - 92, 48, 92),
                         border_top_left_radius=24, border_top_right_radius=24)
        for wx in (x + 52, x + w - 78):
            self._arch_win(wx, base - h + 40, 22, 38, (70, 54, 40),
                           _shade(wall, 1.16))
        if flag:
            fx = x + w // 2
            fy = base - h - 24
            pygame.draw.line(s, (74, 54, 34), (fx, fy), (fx, fy - 74), 5)
            wave = math.sin(pygame.time.get_ticks() / 260) * 6
            pygame.draw.polygon(s, (206, 48, 44),
                                [(fx, fy - 74), (fx + 58, fy - 60 + wave),
                                 (fx, fy - 44)])
            pygame.draw.polygon(s, (245, 240, 228),
                                [(fx, fy - 64), (fx + 40, fy - 56 + wave * 0.7),
                                 (fx, fy - 50)])

    def _boat(self, x, y, scale=1.0, hull=(128, 84, 50), sail=True):
        s = self.screen
        pygame.draw.polygon(s, _shade(hull, 0.78),
                            [(x, y), (x + 118 * scale, y),
                             (x + 94 * scale, y + 30 * scale),
                             (x + 22 * scale, y + 30 * scale)])
        pygame.draw.polygon(s, hull, [(x, y), (x + 118 * scale, y),
                                       (x + 104 * scale, y + 16 * scale),
                                       (x + 12 * scale, y + 16 * scale)])
        pygame.draw.rect(s, _shade(hull, 1.25), (x - 4, y - 7 * scale, 126 * scale, 8 * scale))
        if sail:
            mx = x + 58 * scale
            pygame.draw.line(s, (92, 64, 38), (mx, y - 6), (mx, y - 104 * scale), 5)
            pygame.draw.polygon(s, (250, 246, 234),
                                [(mx + 5, y - 100 * scale), (mx + 5, y - 14 * scale),
                                 (mx + 52 * scale, y - 14 * scale)])
            pygame.draw.polygon(s, (238, 228, 208),
                                [(mx - 5, y - 92 * scale), (mx - 5, y - 14 * scale),
                                 (mx - 40 * scale, y - 14 * scale)])
            pygame.draw.polygon(s, (206, 48, 44),
                                [(mx, y - 104 * scale), (mx + 30 * scale, y - 96 * scale),
                                 (mx, y - 88 * scale)])

    def _water(self, y, h, color=(52, 152, 198), factor=0.55):
        s = self.screen
        pygame.draw.rect(s, color, (0, y, W, h))
        pygame.draw.rect(s, _shade(color, 1.16), (0, y, W, 10))
        pygame.draw.rect(s, _shade(color, 0.82), (0, y + h - 16, W, 16))
        for i, wx in enumerate(self._rep_x(118, factor)):
            for row in range(3):
                wy = y + 22 + row * max(18, (h - 36) // 3) + (i % 2) * 6
                if wy < y + h - 8:
                    pygame.draw.arc(s, (196, 238, 252), (wx, wy, 64, 17),
                                    0.15, math.pi - 0.15, 3)
        # لمعة الشمس على الماء
        for i in range(7):
            sx = 1040 + (i * 37) % 170
            sy = y + 16 + i * max(12, h // 8)
            if sy < y + h - 6:
                pygame.draw.line(s, (255, 244, 190), (sx, sy), (sx + 34 - i * 3, sy), 3)

    def _hill_band(self, base, peak, color, factor, offset=0, bumps=5):
        cam = round(self.cam)
        pts = [(-60, base)]
        for x in range(-60, W + 80, 40):
            t = (x + cam * factor + offset) / 310.0
            hgt = (base - peak) * (0.60 + 0.34 * math.sin(t)
                                   + 0.13 * math.sin(t * 2.7 + 1.3))
            pts.append((x, base - max(16.0, hgt)))
        pts.append((W + 60, base))
        pygame.draw.polygon(self.screen, color, pts)

    def _far_skyline(self, color, factor=0.22, base=620, min_h=150, seed=3):
        """صف مبانٍ بعيدة باهتة مع قباب ومآذن خفيفة."""
        rng = random.Random(seed)
        heights = [min_h + rng.randrange(0, 150) for _ in range(9)]
        for i, bx in enumerate(self._rep_x(238, factor)):
            bh = heights[i % len(heights)]
            c = _muted(color, 0.42)
            pygame.draw.rect(self.screen, c, (bx, base - bh, 218, bh))
            pygame.draw.rect(self.screen, _shade(c, 1.1), (bx, base - bh, 12, bh))
            if i % 3 == 1:
                pygame.draw.arc(self.screen, _shade(c, 0.92),
                                (bx + 52, base - bh - 74, 116, 110), 0, math.pi, 30)
                pygame.draw.line(self.screen, _shade(c, 0.85),
                                 (bx + 110, base - bh - 72), (bx + 110, base - bh - 98), 4)
            if i % 4 == 3:
                tx = bx + 178
                pygame.draw.rect(self.screen, c, (tx, base - bh - 118, 22, bh + 118))
                pygame.draw.polygon(self.screen, _shade(c, 0.88),
                                     [(tx - 5, base - bh - 118), (tx + 11, base - bh - 168),
                                      (tx + 27, base - bh - 118)])
            for wy in range(base - bh + 34, base - 44, 56):
                for wx in (bx + 34, bx + 96, bx + 154):
                    pygame.draw.rect(self.screen, _shade(c, 0.72), (wx, wy, 24, 36),
                                     border_top_left_radius=12,
                                     border_top_right_radius=12)

    def draw_background(self):
        s = self.screen
        decor = self.lv["decor"]
        far = self.lv["far"]
        top, bot = THEME_SKIES.get(self.theme, self.lv["sky"])
        for i in range(28):
            c = _mix(top, bot, i / 27)
            pygame.draw.rect(s, c, (0, i * H // 28, W, H // 28 + 1))
        high = self.settings.get("quality") == "high"
        # شمس بهالة / قمر ونجوم
        if self.theme == "night":
            for i in range(90):
                sx = (i * 173 + 41) % W
                sy = (i * 97 + 23) % 320
                r = 2 if i % 5 else 3
                pygame.draw.circle(s, (255, 250, 222), (sx, sy), r)
            def _make_moon_halo():
                halo = pygame.Surface((240, 240), pygame.SRCALPHA)
                pygame.draw.circle(halo, (220, 230, 255, 42), (120, 120), 118)
                pygame.draw.circle(halo, (235, 240, 255, 54), (120, 120), 76)
                return halo
            s.blit(_cached("moon_halo", _make_moon_halo), (1000, -14))
            pygame.draw.circle(s, (246, 243, 228), (1120, 106), 42)
            pygame.draw.circle(s, (228, 224, 206), (1106, 94), 9)
            pygame.draw.circle(s, (228, 224, 206), (1134, 120), 7)
            pygame.draw.circle(s, top, (1146, 92), 36)
        else:
            def _make_sun_halo():
                halo = pygame.Surface((360, 360), pygame.SRCALPHA)
                pygame.draw.circle(halo, (255, 226, 140, 40), (180, 180), 178)
                pygame.draw.circle(halo, (255, 236, 160, 58), (180, 180), 118)
                pygame.draw.circle(halo, (255, 244, 190, 76), (180, 180), 76)
                return halo
            s.blit(_cached("sun_halo", _make_sun_halo), (940, -74))
            pygame.draw.circle(s, (255, 238, 158), (1120, 106), 54)
            pygame.draw.circle(s, (255, 250, 206), (1120, 106), 43)
            pygame.draw.circle(s, (255, 255, 238), (1106, 92), 16)
        # غيوم بارالاكس بطيئة + طيور
        cloud_col = (240, 244, 252) if self.theme != "night" else (70, 80, 120)
        for i, cx in enumerate(self._rep_x(430, 0.08, 60)):
            cy = 74 + (i * 53) % 130
            sc = 0.8 + (i % 3) * 0.22
            for dx, dy, r in ((-52, 10, 30), (0, -8, 42), (54, 8, 32), (8, 14, 36)):
                pygame.draw.circle(s, cloud_col,
                                   (int(cx + dx * sc), int(cy + dy * sc)), int(r * sc))
            pygame.draw.ellipse(s, _shade(cloud_col, 0.96),
                                (cx - 78 * sc, cy + 8 * sc, 156 * sc, 30 * sc))
        if high and self.theme != "night":
            tick = pygame.time.get_ticks() / 900
            for i in range(5):
                bx = int((i * 290 + tick * 26) % (W + 160)) - 80
                by = 120 + (i * 47) % 120 + math.sin(tick * 2 + i) * 6
                flap = math.sin(tick * 7 + i * 1.7) * 6
                pygame.draw.lines(s, (70, 84, 104), False,
                                  [(bx - 15, by - flap), (bx - 4, by + 2),
                                   (bx + 3, by - 2), (bx + 15, by - flap)], 3)

        GY = 620
        # ---------------- طبقة المَعلم البعيد + الطبقة الوسطى لكل ديكور
        if decor == "alleys":
            self._far_skyline(far, 0.2, GY, 170, seed=11)
            for i, hx in enumerate(self._rep_x(360, 0.48)):
                wall = (206, 178, 136) if i % 2 == 0 else (196, 164, 122)
                self._house(hx, GY, 250, 300 + (i % 3) * 36, _muted(wall, 0.18),
                            windows=3, balcony=(i % 2 == 0))
            for ax in self._rep_x(560, 0.62, 120):
                stone = _muted((178, 146, 104), 0.14)
                pygame.draw.rect(s, stone, (ax, 300, 52, GY - 300))
                pygame.draw.rect(s, _shade(stone, 0.78), (ax + 38, 300, 14, GY - 300))
                pygame.draw.rect(s, stone, (ax + 330, 300, 52, GY - 300))
                pygame.draw.rect(s, _shade(stone, 0.78), (ax + 368, 300, 14, GY - 300))
                pygame.draw.arc(s, stone, (ax, 150, 382, 310), 0, math.pi, 52)
                pygame.draw.arc(s, _shade(stone, 1.14), (ax + 18, 168, 346, 276),
                                0, math.pi, 8)
                for lx, ly in ((ax + 96, 252), (ax + 191, 226), (ax + 286, 252)):
                    pygame.draw.line(s, (66, 46, 28), (lx, ly - 46), (lx, ly - 30), 3)
                    self._lantern(lx, ly, 0.95)
                # ياسمين متسلق
                for j in range(9):
                    vx = ax + 12 + (j * 29) % 44
                    vy = 470 - j * 22
                    pygame.draw.circle(s, (84, 154, 84), (vx, vy), 11)
                    pygame.draw.circle(s, (252, 250, 240), (vx + 7, vy - 6), 4)
        elif decor == "maaloula":
            self._hill_band(GY, 300, _muted((188, 164, 128), 0.4), 0.16, 40)
            cx = self._landmark_x(1120, 0.3, 1750, 560)
            # جرف صخري بطبقات
            cliff = [(cx - 430, GY), (cx - 300, 300), (cx - 90, 190),
                     (cx + 330, 210), (cx + 520, 380), (cx + 560, GY)]
            pygame.draw.polygon(s, _muted((196, 164, 124), 0.22), cliff)
            pygame.draw.polygon(s, _muted((214, 184, 142), 0.22),
                                [(cx - 300, 300), (cx - 90, 190), (cx + 60, 200),
                                 (cx - 60, GY), (cx - 330, GY)])
            for i in range(7):
                yy = 268 + i * 52
                pygame.draw.line(s, _muted((164, 132, 96), 0.2),
                                 (cx - 340 + i * 16, yy), (cx + 500 - i * 10, yy - 26), 5)
            rng = random.Random(5)
            for _ in range(26):
                rx = cx + rng.randrange(-360, 500)
                ry = rng.randrange(300, 600)
                pygame.draw.polygon(s, _muted((172, 140, 104), 0.25),
                                    [(rx, ry), (rx + 34, ry - 10), (rx + 52, ry + 14),
                                     (rx + 12, ry + 20)])
            # بيوت مكدسة على مصاطب الجرف
            terraces = [(-300, 560, 150, 120), (-150, 500, 140, 118),
                        (6, 448, 148, 122), (166, 402, 138, 116),
                        (-218, 420, 126, 104), (-70, 368, 132, 108),
                        (76, 326, 126, 102), (226, 330, 120, 98),
                        (-128, 292, 118, 96), (8, 262, 122, 96)]
            for i, (dx, base, w, h) in enumerate(terraces):
                wall = (232, 214, 182) if i % 2 == 0 else (222, 196, 160)
                self._house(cx + dx, base, w, h, _muted(wall, 0.16),
                            roof=(164, 110, 76), windows=2)
            # برج كنيسة بقبة على القمة
            tx = cx + 300
            pygame.draw.rect(s, _muted((236, 220, 190), 0.14), (tx, 196, 74, 150))
            pygame.draw.rect(s, _muted((214, 194, 162), 0.14), (tx + 56, 196, 18, 150))
            self._arch_win(tx + 24, 222, 26, 52, (96, 72, 50), (250, 240, 214))
            pygame.draw.arc(s, _muted((112, 158, 148), 0.18), (tx - 8, 128, 90, 96),
                            0, math.pi, 34)
            pygame.draw.line(s, (96, 72, 50), (tx + 37, 130), (tx + 37, 102), 5)
            pygame.draw.circle(s, (245, 195, 70), (tx + 37, 96), 7)
            for tx2 in self._rep_x(330, 0.6, 80):
                self._tree(tx2, GY, 0.92, leaf=(86, 150, 84))
        elif decor == "citadel":
            self._far_skyline(far, 0.18, GY, 140, seed=23)
            hx = self._landmark_x(1120, 0.28, 1750, 560)
            pygame.draw.polygon(s, _muted((172, 150, 104), 0.24),
                                 [(hx - 480, GY), (hx - 190, 392), (hx + 430, 392),
                                  (hx + 660, GY)])
            pygame.draw.polygon(s, _muted((190, 168, 120), 0.24),
                                 [(hx - 480, GY), (hx - 190, 392), (hx + 40, 392),
                                  (hx - 120, GY)])
            for i in range(8):
                yy = 440 + i * 24
                pygame.draw.line(s, _muted((146, 124, 86), 0.22),
                                 (hx - 420 + i * 34, yy), (hx + 600 - i * 30, yy), 4)
            # جسر منحدر للبوابة
            pygame.draw.polygon(s, _muted((198, 172, 128), 0.18),
                                 [(hx + 60, 500), (hx + 210, 404), (hx + 262, 404),
                                  (hx + 150, 530)])
            for i in range(5):
                pygame.draw.rect(s, _muted((178, 152, 112), 0.18),
                                 (hx + 96 + i * 30, 492 - i * 20, 16, 52 + i * 4))
            self._castle(hx - 170, 404, 560, 168, _muted((196, 166, 120), 0.16))
            for i, bx in enumerate(self._rep_x(320, 0.55, 40)):
                self._house(bx, GY, 210, 190 + (i % 2) * 34,
                            _muted((204, 176, 134), 0.2), windows=2)
            for tx in self._rep_x(420, 0.68, 200):
                self._cypress(tx, GY, 0.95)
        elif decor == "norias":
            self._hill_band(GY, 360, _muted((150, 176, 120), 0.34), 0.16, 10)
            self._far_skyline((196, 182, 146), 0.2, 520, 120, seed=31)
            self._water(512, 108, (56, 158, 196), 0.5)
            # قناة مائية بأقواس
            for ax in self._rep_x(190, 0.42):
                pygame.draw.rect(s, _muted((202, 182, 146), 0.18), (ax, 438, 34, 86))
                pygame.draw.arc(s, _muted((202, 182, 146), 0.18),
                                (ax + 24, 402, 150, 96), math.pi, 2 * math.pi, 18)
            pygame.draw.rect(s, _muted((212, 192, 154), 0.16), (0, 392, W, 20))
            # نواعير خشبية ضخمة تدور ببطء
            tick = pygame.time.get_ticks() / 1000
            for i, nx in enumerate(self._rep_x(640, 0.46, 160)):
                cy, r = 452, 128 - (i % 2) * 18
                wood = _muted((146, 102, 62), 0.12)
                dark = _muted((112, 76, 44), 0.12)
                pygame.draw.polygon(s, dark, [(nx - 12, cy), (nx - 44, 560),
                                              (nx - 16, 560)])
                pygame.draw.polygon(s, dark, [(nx + 12, cy), (nx + 44, 560),
                                              (nx + 16, 560)])
                ang = tick * 0.24 + i * 1.3
                for k in range(12):
                    a = ang + k * math.pi / 6
                    x2, y2 = nx + math.cos(a) * r, cy + math.sin(a) * r
                    pygame.draw.line(s, wood, (nx, cy), (x2, y2), 8)
                    px, py = nx + math.cos(a) * (r + 8), cy + math.sin(a) * (r + 8)
                    pygame.draw.rect(s, dark, (px - 15, py - 10, 30, 20),
                                     border_radius=5)
                pygame.draw.circle(s, wood, (nx, cy), r, 13)
                pygame.draw.circle(s, _shade(wood, 1.22), (nx, cy), r - 26, 7)
                pygame.draw.circle(s, dark, (nx, cy), 24)
                pygame.draw.circle(s, _shade(wood, 1.3), (nx, cy), 11)
                for k in range(4):
                    a = ang * 1.0 + k * 1.7
                    dx = nx + math.cos(a) * (r + 22)
                    pygame.draw.line(s, (190, 232, 250), (dx, cy + r * 0.55),
                                     (dx, 540), 3)
            for tx in self._rep_x(300, 0.66, 90):
                self._tree(tx, 560, 0.9, leaf=(76, 152, 82))
        elif decor == "krak":
            self._hill_band(GY, 330, _muted((138, 172, 112), 0.3), 0.15, 70)
            self._hill_band(GY, 430, _muted((112, 158, 96), 0.24), 0.26, 190)
            hx = self._landmark_x(1120, 0.3, 1750, 560)
            pygame.draw.polygon(s, _muted((126, 168, 100), 0.18),
                                 [(hx - 520, GY), (hx - 240, 420), (hx + 420, 420),
                                  (hx + 700, GY)])
            pygame.draw.polygon(s, _muted((146, 186, 114), 0.18),
                                 [(hx - 520, GY), (hx - 240, 420), (hx + 30, 420),
                                  (hx - 160, GY)])
            # سور خارجي منحدر + قلعة داخلية بأبراج دائرية
            pygame.draw.polygon(s, _muted((206, 192, 158), 0.16),
                                 [(hx - 300, 470), (hx + 360, 470), (hx + 430, 540),
                                  (hx - 380, 540)])
            for bx in range(hx - 280, hx + 350, 44):
                pygame.draw.rect(s, _muted((216, 202, 168), 0.16), (bx, 446, 24, 26))
            self._castle(hx - 180, 472, 520, 176, _muted((214, 198, 162), 0.14),
                         round_towers=True)
            for i, bx in enumerate(self._rep_x(340, 0.56, 30)):
                self._house(bx, GY, 200, 168 + (i % 2) * 30,
                            _muted((226, 208, 176), 0.2), roof=(172, 106, 72),
                            windows=2)
            for tx in self._rep_x(270, 0.7, 130):
                self._cypress(tx, GY, 1.0)
        elif decor == "deadcities":
            self._hill_band(GY, 380, _muted((206, 184, 140), 0.34), 0.16, 30)
            self._hill_band(GY, 470, _muted((196, 172, 126), 0.26), 0.28, 150)
            for i, hx in enumerate(self._rep_x(430, 0.44, 60)):
                stone = _muted((212, 190, 150), 0.18)
                hh = 210 + (i % 3) * 44
                # جدار منزل مهدم بنوافذ فارغة
                pygame.draw.polygon(s, stone,
                                    [(hx, GY), (hx, GY - hh), (hx + 70, GY - hh - 26),
                                     (hx + 150, GY - hh + 18), (hx + 226, GY - hh - 8),
                                     (hx + 226, GY)])
                pygame.draw.polygon(s, _shade(stone, 0.8),
                                    [(hx + 226, GY - hh - 8), (hx + 262, GY - hh + 30),
                                     (hx + 262, GY), (hx + 226, GY)])
                for row in range(1, 5):
                    yy = GY - hh + row * hh // 5
                    pygame.draw.line(s, _shade(stone, 0.86), (hx + 6, yy),
                                     (hx + 220, yy), 3)
                self._arch_win(hx + 34, GY - hh + 44, 38, 66, (74, 62, 50),
                               _shade(stone, 1.14))
                self._arch_win(hx + 132, GY - hh + 44, 38, 66, (74, 62, 50),
                               _shade(stone, 1.14))
                pygame.draw.rect(s, (74, 62, 50), (hx + 86, GY - 96, 52, 96),
                                 border_top_left_radius=26, border_top_right_radius=26)
                if i % 2 == 0:
                    self._column(hx + 300, GY, 250, stone, broken=True)
                    self._column(hx + 356, GY, 150, stone, broken=True)
                    pygame.draw.rect(s, stone, (hx + 292, GY - 292, 96, 22))
            for tx in self._rep_x(360, 0.66, 180):
                self._tree(tx, GY, 0.86, leaf=(116, 152, 92))
            for i, rx in enumerate(self._rep_x(230, 0.78, 40)):
                pygame.draw.polygon(s, _muted((198, 176, 136), 0.16),
                                    [(rx, GY), (rx + 26, GY - 30 - (i % 3) * 10),
                                     (rx + 66, GY - 18), (rx + 84, GY)])
        elif decor == "coast":
            self._far_skyline((196, 200, 196), 0.16, 452, 130, seed=41)
            self._water(448, 172, (44, 148, 202), 0.5)
            # كورنيش: رصيف ودرابزين وفوانيس ونخيل
            pygame.draw.rect(s, _muted((214, 202, 180), 0.16), (0, 540, W, 80))
            pygame.draw.rect(s, _muted((232, 222, 200), 0.14), (0, 540, W, 14))
            for bx in range(0, W, 86):
                pygame.draw.line(s, _muted((188, 174, 150), 0.16),
                                 (bx, 556), (bx - 18, GY), 3)
            for rx in range(0, W + 40, 44):
                pygame.draw.line(s, (84, 96, 110), (rx, 500), (rx, 542), 4)
            pygame.draw.line(s, (84, 96, 110), (0, 502), (W, 502), 5)
            pygame.draw.line(s, (104, 116, 130), (0, 524), (W, 524), 4)
            for lx in self._rep_x(340, 0.62, 80):
                pygame.draw.line(s, (70, 80, 94), (lx, 548), (lx, 428), 7)
                pygame.draw.arc(s, (70, 80, 94), (lx, 408, 54, 44), 0, math.pi / 2, 6)
                self._lantern(lx + 52, 442, 0.85)
            for tx in self._rep_x(430, 0.58, 260):
                self._palm(tx, 566, 0.94)
            lx = self._landmark_x(980, 0.24, 1900, 260)
            for band in range(6):
                col = (244, 242, 236) if band % 2 == 0 else (206, 62, 56)
                y0 = 540 - band * 52
                pygame.draw.polygon(s, _muted(col, 0.1),
                                    [(lx + band * 3, y0), (lx + 78 - band * 3, y0),
                                     (lx + 74 - band * 3, y0 - 52),
                                     (lx + 4 + band * 3, y0 - 52)])
            pygame.draw.rect(s, (58, 54, 62), (lx + 16, 196, 46, 40))
            pygame.draw.circle(s, (255, 242, 170), (lx + 39, 216), 15)
            pygame.draw.polygon(s, (58, 54, 62),
                                [(lx + 8, 196), (lx + 39, 158), (lx + 70, 196)])
            for i, bx in enumerate(self._rep_x(520, 0.4, 120)):
                self._boat(bx, 492 + (i % 2) * 26, 0.78)
        elif decor == "arwad":
            self._hill_band(470, 330, _muted((168, 188, 178), 0.42), 0.14, 60)
            self._water(452, 168, (48, 152, 204), 0.5)
            ix = self._landmark_x(1120, 0.3, 1750, 560)
            # جزيرة صخرية عليها سور وبيوت وبرج
            pygame.draw.polygon(s, _muted((176, 158, 126), 0.2),
                                 [(ix - 470, 560), (ix - 330, 452), (ix + 380, 452),
                                  (ix + 520, 560)])
            pygame.draw.polygon(s, _muted((196, 178, 144), 0.2),
                                 [(ix - 470, 560), (ix - 330, 452), (ix - 40, 452),
                                  (ix - 160, 560)])
            pygame.draw.rect(s, _muted((206, 186, 148), 0.16), (ix - 350, 396, 740, 64))
            for bx in range(ix - 340, ix + 380, 46):
                pygame.draw.rect(s, _muted((216, 196, 158), 0.16), (bx, 372, 26, 26))
            for tx in (ix - 392, ix + 352):
                pygame.draw.rect(s, _muted((200, 180, 142), 0.16), (tx, 322, 76, 138))
                pygame.draw.rect(s, _muted((222, 204, 168), 0.16), (tx, 322, 16, 138))
                for bx in range(tx + 4, tx + 64, 22):
                    pygame.draw.rect(s, _muted((210, 190, 152), 0.16), (bx, 300, 14, 24))
                self._arch_win(tx + 28, 352, 20, 38, (76, 60, 44), (236, 222, 192))
            for i, (dx, w, h) in enumerate(((-300, 150, 128), (-140, 160, 150),
                                            (30, 150, 132), (190, 146, 118))):
                self._house(ix + dx, 404, w, h,
                            _muted((234, 218, 188) if i % 2 == 0 else (224, 200, 166), 0.16),
                            roof=(170, 108, 72), windows=2)
            # مئذنة/برج صغير وسط الجزيرة
            pygame.draw.rect(s, _muted((238, 224, 196), 0.14), (ix + 96, 176, 34, 150))
            pygame.draw.rect(s, _muted((214, 196, 166), 0.14), (ix + 88, 238, 50, 14))
            pygame.draw.polygon(s, _muted((104, 154, 146), 0.16),
                                [(ix + 90, 176), (ix + 113, 116), (ix + 136, 176)])
            for i, bx in enumerate(self._rep_x(470, 0.58, 60)):
                self._boat(bx, 548 + (i % 2) * 22, 0.92,
                           hull=(150, 92, 54) if i % 2 else (64, 110, 150))
            for tx in self._rep_x(560, 0.66, 330):
                self._palm(tx, 600, 0.8)
        elif decor == "bosra":
            self._hill_band(GY, 420, _muted((198, 178, 144), 0.36), 0.15, 20)
            mx = self._landmark_x(1120, 0.3, 1750, 560)
            basalt = _muted((104, 98, 96), 0.12)
            # مدرج روماني: جدار خارجي بأقواس ودرجات داخلية
            pygame.draw.polygon(s, _shade(basalt, 0.92),
                                [(mx - 520, GY), (mx - 470, 330), (mx + 470, 330),
                                 (mx + 520, GY)])
            pygame.draw.polygon(s, _shade(basalt, 1.08),
                                [(mx - 520, GY), (mx - 470, 330), (mx - 180, 330),
                                 (mx - 260, GY)])
            for r in range(5):
                pygame.draw.arc(s, _shade(basalt, 1.16 - r * 0.07),
                                (mx - 430 + r * 44, 300 - r * 30,
                                 860 - r * 88, 430 - r * 26), 0, math.pi, 15)
            pygame.draw.rect(s, _shade(basalt, 1.18), (mx - 478, 322, 956, 16))
            pygame.draw.ellipse(s, _muted((216, 196, 158), 0.2),
                                (mx - 210, 516, 420, 76))
            pygame.draw.ellipse(s, _muted((198, 176, 136), 0.2),
                                (mx - 210, 516, 420, 76), 5)
            for i in range(11):
                ax = mx - 462 + i * 88
                self._arch_win(ax, 470, 46, 118, (52, 48, 48),
                               _shade(basalt, 1.2))
                self._arch_win(ax + 6, 366, 34, 72, (58, 54, 54),
                               _shade(basalt, 1.2))
            for cx in (mx - 600, mx + 560):
                self._column(cx, GY, 300, basalt)
                self._column(cx + 64, GY, 210, basalt, broken=True)
            for i, bx in enumerate(self._rep_x(380, 0.6, 90)):
                self._house(bx, GY, 210, 160 + (i % 2) * 28,
                            _muted((128, 120, 116), 0.14), roof=(92, 86, 84),
                            windows=2)
        elif decor == "qanawat":
            self._hill_band(GY, 350, _muted((172, 168, 138), 0.34), 0.15, 90)
            self._hill_band(GY, 460, _muted((150, 156, 118), 0.26), 0.27, 210)
            bx = self._landmark_x(1120, 0.3, 1750, 560)
            basalt = _muted((118, 110, 104), 0.12)
            stone = _muted((222, 200, 160), 0.1)
            # بازيليكا: واجهة مثلثة وأعمدة
            pygame.draw.rect(s, stone, (bx - 330, 380, 660, 240))
            pygame.draw.rect(s, _shade(stone, 0.8), (bx + 286, 380, 44, 240))
            pygame.draw.polygon(s, _shade(stone, 1.08),
                                [(bx - 366, 386), (bx, 252), (bx + 366, 386)])
            pygame.draw.polygon(s, _shade(stone, 0.9),
                                [(bx, 252), (bx + 366, 386), (bx + 120, 386)])
            pygame.draw.lines(s, _shade(stone, 0.72), False,
                              [(bx - 366, 386), (bx, 252), (bx + 366, 386)], 6)
            pygame.draw.circle(s, _shade(stone, 0.78), (bx, 342), 34)
            pygame.draw.circle(s, _shade(stone, 1.14), (bx, 342), 34, 6)
            for i in range(7):
                self._column(bx - 300 + i * 100, GY, 226, basalt,
                             broken=(i in (1, 5)))
            pygame.draw.rect(s, _shade(stone, 1.04), (bx - 356, 366, 712, 24))
            self._arch_win(bx - 34, 470, 68, 150, (62, 54, 48),
                           _shade(stone, 1.16))
            for cx in self._rep_x(520, 0.52, 140):
                self._column(cx, GY, 260, basalt, broken=True)
                self._column(cx + 76, GY, 330, basalt)
            for i, rx in enumerate(self._rep_x(210, 0.76, 30)):
                pygame.draw.polygon(s, _muted((104, 100, 96), 0.14),
                                    [(rx, GY), (rx + 30, GY - 36 - (i % 3) * 12),
                                     (rx + 78, GY - 22), (rx + 96, GY)])
            for tx in self._rep_x(430, 0.64, 260):
                self._tree(tx, GY, 0.84, leaf=(104, 150, 88))
        elif decor == "jabar":
            self._hill_band(500, 340, _muted((190, 176, 138), 0.38), 0.15, 50)
            self._water(492, 128, (58, 156, 196), 0.5)
            hx = self._landmark_x(1120, 0.3, 1750, 560)
            pygame.draw.polygon(s, _muted((186, 162, 120), 0.2),
                                 [(hx - 500, 580), (hx - 260, 430), (hx + 400, 430),
                                  (hx + 620, 580)])
            pygame.draw.polygon(s, _muted((204, 182, 138), 0.2),
                                 [(hx - 500, 580), (hx - 260, 430), (hx + 20, 430),
                                  (hx - 180, 580)])
            self._castle(hx - 220, 448, 540, 190, _muted((202, 172, 126), 0.15),
                         round_towers=True)
            for i, bx in enumerate(self._rep_x(560, 0.56, 100)):
                self._boat(bx, 556 + (i % 2) * 20, 0.8, sail=False)
            for rx in self._rep_x(150, 0.74, 20):
                for k in range(4):
                    pygame.draw.line(s, (92, 154, 92), (rx + k * 12, GY),
                                     (rx + k * 12 - 8, GY - 58 - (k % 2) * 18), 4)
                    pygame.draw.circle(s, (150, 116, 72),
                                       (rx + k * 12 - 8, GY - 62 - (k % 2) * 18), 5)
        elif decor == "bridge":
            self._hill_band(520, 360, _muted((196, 176, 136), 0.36), 0.15, 30)
            self._far_skyline((204, 186, 150), 0.18, 500, 110, seed=53)
            self._water(516, 104, (62, 158, 192), 0.52)
            # جسر معلق: برجان وكابلات منحنية وعلّاقات وسطح
            towers = []
            for tx in (250, 950):
                bx = int(tx - round(self.cam) * 0.3) % 1700 - 210
                towers.append(bx + 52)
                steel = _muted((148, 96, 74), 0.14)
                pygame.draw.rect(s, steel, (bx, 196, 30, 330))
                pygame.draw.rect(s, _shade(steel, 0.78), (bx + 74, 196, 30, 330))
                pygame.draw.rect(s, _shade(steel, 1.1), (bx, 196, 104, 22))
                pygame.draw.rect(s, steel, (bx, 316, 104, 20))
                pygame.draw.rect(s, steel, (bx, 436, 104, 20))
                pygame.draw.line(s, _shade(steel, 0.8), (bx + 30, 218), (bx + 74, 316), 7)
                pygame.draw.line(s, _shade(steel, 0.8), (bx + 74, 218), (bx + 30, 316), 7)
                pygame.draw.line(s, _shade(steel, 0.8), (bx + 30, 336), (bx + 74, 436), 7)
                pygame.draw.line(s, _shade(steel, 0.8), (bx + 74, 336), (bx + 30, 436), 7)
            pts = [(x, 226 + 252 * ((x - 640) / 700) ** 2) for x in range(-40, W + 60, 36)]
            pygame.draw.lines(s, (96, 70, 54), False, pts, 7)
            pygame.draw.lines(s, (140, 108, 80), False,
                              [(x, y - 7) for x, y in pts], 3)
            for x, y in pts:
                if y < 486:
                    pygame.draw.line(s, (110, 84, 62), (x, y), (x, 492), 3)
            pygame.draw.rect(s, _muted((166, 138, 104), 0.14), (0, 488, W, 18))
            pygame.draw.rect(s, _muted((190, 162, 126), 0.14), (0, 488, W, 6))
            for tx in self._rep_x(310, 0.66, 120):
                self._tree(tx, 556, 0.88, leaf=(82, 150, 86))
        elif decor == "khabur":
            self._hill_band(500, 370, _muted((188, 190, 132), 0.34), 0.15, 80)
            # حقول قمح ذهبية بخطوط
            pygame.draw.rect(s, _muted((226, 192, 104), 0.2), (0, 452, W, 96))
            for i in range(9):
                yy = 462 + i * 11
                pygame.draw.line(s, _muted((204, 166, 78), 0.2), (0, yy), (W, yy + 6), 3)
            for wx in self._rep_x(120, 0.6):
                for k in range(5):
                    pygame.draw.line(s, _muted((238, 206, 116), 0.14),
                                     (wx + k * 16, 548), (wx + k * 16 - 7, 502), 3)
                    pygame.draw.ellipse(s, _muted((246, 218, 132), 0.12),
                                        (wx + k * 16 - 12, 486, 11, 22))
            # نهر متعرج أمام الحقول
            river_pts = []
            for x in range(-40, W + 60, 60):
                river_pts.append((x, 556 + math.sin((x + round(self.cam) * 0.5) / 190) * 18))
            pygame.draw.lines(s, (66, 164, 202), False, river_pts, 54)
            pygame.draw.lines(s, (128, 204, 232), False,
                              [(x, y - 16) for x, y in river_pts], 7)
            for i, bx in enumerate(self._rep_x(420, 0.34, 60)):
                self._house(bx, 478, 180, 138 + (i % 2) * 26,
                            _muted((230, 212, 178), 0.2), roof=(172, 110, 74),
                            windows=2)
            for tx in self._rep_x(240, 0.58, 130):
                # حور طويل رفيع على ضفة النهر
                pygame.draw.rect(s, (104, 78, 50), (tx - 4, 470, 9, 84))
                pygame.draw.ellipse(s, _muted((84, 156, 88), 0.14),
                                    (tx - 30, 300, 62, 190))
                pygame.draw.ellipse(s, _muted((108, 178, 104), 0.14),
                                    (tx - 18, 316, 30, 150))
        elif decor == "quneitra":
            # جبل ثلجي بعيد
            mx = self._landmark_x(880, 0.12, 1900, 420)
            pygame.draw.polygon(s, _muted((150, 168, 190), 0.3),
                                [(mx - 430, 470), (mx, 120), (mx + 450, 470)])
            pygame.draw.polygon(s, _muted((172, 190, 208), 0.3),
                                [(mx - 430, 470), (mx, 120), (mx + 60, 470)])
            pygame.draw.polygon(s, (248, 250, 252),
                                [(mx - 118, 218), (mx, 120), (mx + 126, 222),
                                 (mx + 62, 196), (mx + 18, 238), (mx - 38, 200),
                                 (mx - 76, 240)])
            self._hill_band(GY, 400, _muted((128, 176, 108), 0.28), 0.2, 40)
            self._hill_band(GY, 486, _muted((104, 162, 92), 0.2), 0.36, 170)
            for i, bx in enumerate(self._rep_x(470, 0.48, 80)):
                self._house(bx, 560, 190, 140 + (i % 2) * 24,
                            _muted((128, 120, 114), 0.16), roof=(96, 90, 88),
                            windows=2)
            for tx in self._rep_x(290, 0.62, 160):
                self._tree(tx, GY, 0.96, leaf=(74, 150, 82))
            # جدران وحجارة بازلتية
            for wx in self._rep_x(360, 0.74, 30):
                for row in range(3):
                    for k in range(5):
                        pygame.draw.ellipse(s, _muted((96, 94, 94), 0.12),
                                            (wx + k * 34 + row * 12, GY - 20 - row * 18,
                                             36, 22))
                        pygame.draw.ellipse(s, _muted((128, 126, 124), 0.12),
                                            (wx + k * 34 + row * 12 + 5,
                                             GY - 24 - row * 18, 20, 10))
        elif decor == "palmyra":
            # كثبان رملية متدرجة
            for base, peak, col, fac, off in (
                    (560, 430, (240, 214, 164), 0.14, 20),
                    (600, 486, (236, 202, 146), 0.26, 150),
                    (GY, 548, (230, 190, 130), 0.42, 280)):
                self._hill_band(base, peak, _muted(col, 0.16), fac, off)
            tx = self._landmark_x(1120, 0.3, 1750, 560)
            stone = _muted((234, 212, 168), 0.12)
            # معبد بل: منصة وأعمدة وواجهة
            pygame.draw.rect(s, _shade(stone, 0.86), (tx - 340, 566, 680, 54))
            for st in range(3):
                pygame.draw.rect(s, _shade(stone, 0.94 - st * 0.04),
                                 (tx - 300 + st * 26, 548 - st * 18,
                                  600 - st * 52, 20))
            pygame.draw.rect(s, _shade(stone, 0.96), (tx - 210, 330, 420, 190))
            pygame.draw.rect(s, _shade(stone, 0.8), (tx + 160, 330, 50, 190))
            pygame.draw.polygon(s, _shade(stone, 1.08),
                                [(tx - 250, 338), (tx, 238), (tx + 250, 338)])
            pygame.draw.polygon(s, _shade(stone, 0.92),
                                [(tx, 238), (tx + 250, 338), (tx + 80, 338)])
            pygame.draw.circle(s, _shade(stone, 0.8), (tx, 308), 26)
            for i in range(8):
                self._column(tx - 300 + i * 82, 566, 238, stone)
            pygame.draw.rect(s, _shade(stone, 1.05), (tx - 340, 314, 680, 26))
            self._arch_win(tx - 36, 420, 72, 140, (96, 76, 54),
                           _shade(stone, 1.14))
            # صف أعمدة الشارع الرئيسي + تيترابيلون
            for cx in self._rep_x(300, 0.5, 120):
                if abs(cx - tx) > 430:
                    self._column(cx, GY, 250, stone, broken=(cx % 600 < 300))
            qx = self._landmark_x(1500, 0.42, 1750, 320)
            for dx in (-86, 58):
                for dy in (0, 26):
                    self._column(qx + dx, GY - dy, 190 - dy, stone)
            pygame.draw.rect(s, _shade(stone, 1.05), (qx - 116, GY - 238, 240, 24))
            for px in self._rep_x(480, 0.66, 300):
                self._palm(px, GY, 0.9)
        else:  # احتياطي: قلعة على تل
            self._far_skyline(far, 0.2, GY, 150, seed=7)
            hx = self._landmark_x(620, 0.28, 2000, 560)
            pygame.draw.polygon(s, _muted((172, 150, 104), 0.24),
                                 [(hx - 480, GY), (hx - 190, 392), (hx + 430, 392),
                                  (hx + 660, GY)])
            self._castle(hx - 170, 404, 560, 168, _muted((196, 166, 120), 0.16))

        # تفاصيل قريبة على الحافة السفلية (بارالاكس أسرع، لا تحجب اللعب)
        if decor in ("alleys", "maaloula", "citadel", "deadcities", "bosra",
                     "qanawat", "quneitra"):
            for i, bx in enumerate(self._rep_x(260, 0.82, 60)):
                pygame.draw.ellipse(s, _muted((92, 146, 84), 0.18),
                                    (bx, GY - 26, 92, 34))
                pygame.draw.ellipse(s, _muted((116, 170, 98), 0.16),
                                    (bx + 16, GY - 38, 58, 30))
                for fx in range(4):
                    pygame.draw.circle(s, (246, 190, 96) if fx % 2 else (240, 130, 140),
                                       (bx + 18 + fx * 20, GY - 30 - (fx % 2) * 8), 5)
        elif decor in ("norias", "jabar", "bridge", "khabur", "coast", "arwad"):
            for rx in self._rep_x(170, 0.84, 30):
                for k in range(3):
                    pygame.draw.line(s, (86, 148, 88), (rx + k * 13, GY),
                                     (rx + k * 13 - 7, GY - 46 - (k % 2) * 14), 4)
        elif decor in ("krak",):
            for tx in self._rep_x(300, 0.84, 90):
                self._cypress(tx, GY + 6, 0.72)
        elif decor == "palmyra":
            for i, rx in enumerate(self._rep_x(280, 0.84, 70)):
                pygame.draw.ellipse(s, _muted((222, 188, 134), 0.14),
                                    (rx, GY - 20, 130, 30))
                pygame.draw.polygon(s, _muted((206, 176, 130), 0.14),
                                    [(rx + 30, GY - 8), (rx + 52, GY - 34),
                                     (rx + 82, GY - 12), (rx + 92, GY - 4)])

        # تدرّج الثيم فوق المشهد + ضباب جوي + فينييت
        theme_veils = {"night": (18, 24, 72, 74), "sunset": (255, 128, 52, 34),
                       "spring": (92, 220, 150, 24)}
        if self.theme in theme_veils:
            rgba = theme_veils[self.theme]
            def _make_veil(rgba=rgba):
                veil = pygame.Surface((W, H), pygame.SRCALPHA)
                veil.fill(rgba)
                return veil
            s.blit(_cached(("veil", self.theme), _make_veil), (0, 0))
        if high:
            def _make_haze():
                haze = pygame.Surface((W, 190), pygame.SRCALPHA)
                for i in range(19):
                    alpha = int(52 * (i / 18) ** 2)
                    pygame.draw.rect(haze, (238, 246, 252, alpha),
                                     (0, i * 10, W, 11))
                return haze
            s.blit(_cached("haze", _make_haze), (0, GY - 190))
            s.blit(_vignette_surface(), (0, 0))


    def draw_platforms(self):
        s = self.screen
        cam = round(self.cam)
        for p in self.lv["plats"]:
            r = p.move(-cam, 0)
            if r.right < 0 or r.left > W:
                continue
            ground = p.y >= self.lv["ground_y"]
            # ظل ساقط
            def _make_shadow(w=r.w, h=r.h):
                shadow = pygame.Surface((w + 18, h + 18), pygame.SRCALPHA)
                pygame.draw.rect(shadow, (30, 20, 40, 74),
                                 (9, 9, w, h), border_radius=10)
                return shadow
            s.blit(_cached(("plat_shadow", r.w, r.h), _make_shadow),
                   (r.x - 3, r.y + 7))
            if ground:
                pygame.draw.rect(s, (168, 140, 104), r)
                for band in range(3):
                    yy = r.y + 30 + band * 26
                    if yy < r.bottom:
                        pygame.draw.rect(s, _shade((168, 140, 104), 0.92 - band * 0.09),
                                         (r.x, yy, r.w, 26))
                pygame.draw.rect(s, (214, 188, 144), (r.x, r.y, r.w, 16))
                pygame.draw.rect(s, (238, 216, 172), (r.x, r.y, r.w, 6))
                pygame.draw.line(s, (122, 96, 66), (r.x, r.y + 16), (r.right, r.y + 16), 3)
                for bx in range(r.x + 30, r.right - 8, 72):
                    pygame.draw.line(s, (146, 120, 88), (bx, r.y + 20), (bx, r.bottom - 4), 3)
                    pygame.draw.circle(s, (188, 160, 120), (bx + 30, r.y + 44), 5)
                for gx in range(r.x + 18, r.right - 8, 96):
                    for k in range(3):
                        pygame.draw.line(s, (104, 164, 92), (gx + k * 7, r.y + 2),
                                         (gx + k * 7 - 4, r.y - 9 - (k % 2) * 4), 3)
            else:
                # منصة عائمة: وجه علوي مشطوف وجوانب مظللة وقاعدة مدببة
                pygame.draw.polygon(s, (140, 114, 80),
                                    [(r.x + 6, r.bottom - 2), (r.right - 6, r.bottom - 2),
                                     (r.right - 34, r.bottom + 18), (r.x + 34, r.bottom + 18)])
                pygame.draw.rect(s, (178, 150, 110), r, border_radius=7)
                pygame.draw.rect(s, (150, 124, 90), (r.x, r.bottom - 12, r.w, 12),
                                 border_bottom_left_radius=7, border_bottom_right_radius=7)
                pygame.draw.rect(s, (220, 194, 148), (r.x, r.y, r.w, 13),
                                 border_top_left_radius=7, border_top_right_radius=7)
                pygame.draw.rect(s, (244, 224, 180), (r.x + 3, r.y + 2, r.w - 6, 5),
                                 border_radius=3)
                pygame.draw.rect(s, (116, 92, 62), r, 3, border_radius=7)
                for bx in range(r.x + 34, r.right - 12, 58):
                    pygame.draw.line(s, (152, 126, 92), (bx, r.y + 16), (bx, r.bottom - 4), 3)
                pygame.draw.line(s, (196, 168, 126), (r.x + 8, r.y + 22),
                                 (r.right - 8, r.y + 22), 2)
                for gx in (r.x + 16, r.right - 24):
                    for k in range(3):
                        pygame.draw.line(s, (104, 164, 92), (gx + k * 6, r.y + 2),
                                         (gx + k * 6 - 3, r.y - 8 - (k % 2) * 3), 3)

    def draw_goal(self):
        gx = self.lv["goal_x"] - round(self.cam)
        gy = self.lv["ground_y"]
        if -200 < gx < W + 200:
            s = self.screen
            pygame.draw.ellipse(s, (30, 20, 40), (gx - 66, gy - 12, 224, 30))
            pygame.draw.line(s, (90, 66, 42), (gx + 60, gy), (gx + 60, gy - 214), 8)
            pygame.draw.line(s, (128, 98, 64), (gx + 57, gy), (gx + 57, gy - 214), 3)
            pygame.draw.circle(s, (245, 195, 70), (gx + 60, gy - 220), 9)
            wave = math.sin(pygame.time.get_ticks() / 220) * 8
            pygame.draw.polygon(s, (34, 150, 84),
                                [(gx + 60, gy - 214), (gx + 152, gy - 192 + wave),
                                 (gx + 60, gy - 166)])
            pygame.draw.polygon(s, (52, 182, 106),
                                [(gx + 60, gy - 214), (gx + 118, gy - 200 + wave * 0.7),
                                 (gx + 60, gy - 190)])
            pygame.draw.ellipse(s, (148, 148, 158), (gx - 72, gy - 36, 224, 46))
            pygame.draw.ellipse(s, (176, 176, 188), (gx - 72, gy - 36, 224, 20))
            pygame.draw.ellipse(s, (76, 188, 234), (gx - 58, gy - 31, 196, 34))
            pygame.draw.ellipse(s, (150, 222, 250), (gx - 40, gy - 28, 120, 14))
            pygame.draw.rect(s, (128, 128, 140), (gx + 27, gy - 94, 28, 68))
            pygame.draw.rect(s, (162, 162, 176), (gx + 27, gy - 94, 10, 68))
            pygame.draw.ellipse(s, (168, 168, 182), (gx + 12, gy - 108, 58, 20))
            for a in (-0.9, -0.45, 0, 0.45, 0.9):
                pts = []
                for t in range(13):
                    tt = t / 12
                    pts.append((gx + 41 + math.sin(a) * 96 * tt,
                                gy - 104 - 80 * tt + 108 * tt * tt))
                pygame.draw.lines(s, (122, 212, 246), False, pts, 4)
                pygame.draw.circle(s, (210, 242, 255),
                                   (int(pts[-1][0]), int(pts[-1][1])), 4)

    def draw_items(self):
        s = self.screen
        cam = round(self.cam)
        tick = pygame.time.get_ticks() / 300
        for c in self.lv["coins"]:
            if c[2]:
                continue
            x, y = c[0] - cam, c[1] + math.sin(tick + c[0]) * 4
            if -40 < x < W + 40:
                spin = abs(math.cos(tick + c[0] / 90))
                wdt = max(4, int(16 * spin))
                def _make_glow():
                    glow = pygame.Surface((56, 56), pygame.SRCALPHA)
                    pygame.draw.circle(glow, (255, 214, 96, 52), (28, 28), 27)
                    return glow
                s.blit(_cached("coin_glow", _make_glow), (x - 28, y - 28))
                pygame.draw.ellipse(s, (30, 20, 40), (x - wdt, y + 13, wdt * 2, 8))
                pygame.draw.ellipse(s, (184, 124, 18), (x - wdt - 2, y - 18, wdt * 2 + 4, 36))
                pygame.draw.ellipse(s, (248, 196, 44), (x - wdt, y - 16, wdt * 2, 32))
                if wdt > 7:
                    pygame.draw.ellipse(s, (255, 226, 110),
                                         (x - wdt + 4, y - 12, wdt * 2 - 8, 24), 3)
                    pygame.draw.circle(s, (214, 152, 26), (int(x), int(y)), 6)
                    pygame.draw.circle(s, (255, 238, 160), (int(x), int(y)), 3)
                    pygame.draw.line(s, (255, 252, 224),
                                     (x - wdt + 6, y + 6), (x - 4, y - 11), 3)
                else:
                    pygame.draw.line(s, (255, 238, 160), (x, y - 13), (x, y + 13), 3)
        for pw in self.lv["powers"]:
            if pw["taken"]:
                continue
            x, y = pw["x"] - cam, pw["y"] + math.sin(tick * 1.4) * 7
            if not (-80 < x < W + 80):
                continue
            def _make_power_halo():
                halo = pygame.Surface((104, 104), pygame.SRCALPHA)
                pygame.draw.circle(halo, (255, 240, 170, 58), (52, 52), 50)
                pygame.draw.circle(halo, (255, 240, 170, 120), (52, 52), 38, 3)
                return halo
            s.blit(_cached("power_halo", _make_power_halo), (x - 52, y - 52))
            if pw["kind"] == "falafel":
                pygame.draw.ellipse(s, (120, 84, 48), (x - 36, y - 14, 72, 36))
                pygame.draw.ellipse(s, (242, 210, 156), (x - 34, y - 18, 68, 34))
                pygame.draw.ellipse(s, (250, 228, 184), (x - 28, y - 20, 52, 18))
                for dx in (-19, 0, 19):
                    pygame.draw.circle(s, (106, 128, 52), (int(x + dx), int(y - 8)), 12)
                    pygame.draw.circle(s, (142, 166, 78), (int(x + dx - 3), int(y - 12)), 6)
                pygame.draw.ellipse(s, (84, 166, 76), (x - 30, y - 24, 60, 15))
                pygame.draw.ellipse(s, (116, 196, 102), (x - 24, y - 25, 42, 9))
                for dx in (-14, 2, 16):
                    pygame.draw.circle(s, (216, 64, 56), (int(x + dx), int(y - 16)), 5)
            else:
                pygame.draw.polygon(s, (226, 230, 236),
                                    [(x - 21, y - 24), (x + 21, y - 24),
                                     (x + 14, y + 26), (x - 14, y + 26)])
                pygame.draw.polygon(s, (252, 252, 252),
                                    [(x - 21, y - 24), (x + 2, y - 24),
                                     (x - 2, y + 26), (x - 14, y + 26)])
                pygame.draw.polygon(s, (198, 118, 38),
                                    [(x - 18, y - 11), (x + 18, y - 11),
                                     (x + 13, y + 23), (x - 13, y + 23)])
                pygame.draw.polygon(s, (226, 152, 64),
                                    [(x - 18, y - 11), (x - 2, y - 11),
                                     (x - 5, y + 23), (x - 13, y + 23)])
                pygame.draw.ellipse(s, (246, 196, 120), (x - 18, y - 16, 36, 11))
                pygame.draw.arc(s, (252, 252, 252), (x + 11, y - 15, 28, 32),
                                -1.2, 1.2, 6)
                pygame.draw.line(s, (255, 255, 255), (x - 12, y - 18), (x - 8, y + 16), 4)
                for dx, dy in ((-8, -34), (4, -42), (14, -32)):
                    pygame.draw.arc(s, (240, 248, 255), (x + dx, y + dy, 16, 20),
                                    3.6, 5.8, 3)

    def draw_enemy(self, e):
        s = self.screen
        x = e["x"] - round(self.cam)
        y = e["y"] + (math.sin(e["phase"]) * 26 if e["kind"] == "bee" else 0)
        if not (-100 < x < W + 100):
            return
        d = e["dir"]
        cx = x + 29
        outline = (44, 34, 30)
        # ظل أرضي/هوائي
        sh_y = y + 48 if e["kind"] != "bee" else e["y"] + 86
        pygame.draw.ellipse(s, (30, 20, 40), (x + 2, sh_y, 56, 10))
        if e["kind"] == "rat":
            run = math.sin(e["phase"] * 2.4) * 7
            # ذيل منحني
            tail_x = cx - d * 26
            pts = [(tail_x, y + 32), (tail_x - d * 20, y + 38),
                   (tail_x - d * 38, y + 26), (tail_x - d * 48, y + 8)]
            pygame.draw.lines(s, outline, False, pts, 7)
            pygame.draw.lines(s, (222, 164, 176), False, pts, 4)
            # أرجل راكضة
            for lx, ph in ((14, run), (26, -run), (40, -run), (50, run)):
                pygame.draw.line(s, outline, (x + lx, y + 38),
                                 (x + lx + ph, y + 50), 8)
                pygame.draw.line(s, (104, 100, 110), (x + lx, y + 38),
                                 (x + lx + ph, y + 50), 5)
                pygame.draw.ellipse(s, (222, 164, 176),
                                    (x + lx + ph - 6, y + 47, 14, 7))
            # جسم مظلل
            pygame.draw.ellipse(s, outline, (x - 2, y + 9, 62, 36))
            pygame.draw.ellipse(s, (128, 124, 134), (x, y + 11, 58, 32))
            pygame.draw.ellipse(s, (158, 154, 164), (x + 6, y + 13, 42, 18))
            pygame.draw.ellipse(s, (226, 222, 228), (x + 12, y + 30, 34, 11))
            for fx in range(10, 48, 9):
                pygame.draw.arc(s, (108, 104, 116), (x + fx, y + 14, 16, 22),
                                3.6, 5.6, 2)
            # رأس وخطم وأذن
            hx = cx + d * 24
            pygame.draw.circle(s, outline, (int(hx - d * 8), int(y + 9)), 11)
            pygame.draw.circle(s, (140, 136, 146), (int(hx - d * 8), int(y + 9)), 9)
            pygame.draw.circle(s, (238, 182, 194), (int(hx - d * 8), int(y + 9)), 5)
            pygame.draw.circle(s, outline, (int(hx), int(y + 22)), 17)
            pygame.draw.circle(s, (146, 142, 152), (int(hx), int(y + 22)), 15)
            pygame.draw.polygon(s, (146, 142, 152),
                                [(hx + d * 8, y + 14), (hx + d * 30, y + 24),
                                 (hx + d * 8, y + 32)])
            pygame.draw.circle(s, (240, 150, 168), (int(hx + d * 29), int(y + 24)), 5)
            pygame.draw.circle(s, (255, 255, 255), (int(hx + d * 6), int(y + 18)), 6)
            pygame.draw.circle(s, (24, 20, 22), (int(hx + d * 8), int(y + 18)), 3)
            pygame.draw.circle(s, (255, 255, 255), (int(hx + d * 9), int(y + 16)), 1)
            pygame.draw.line(s, outline, (hx - d * 2, y + 10), (hx + d * 10, y + 13), 4)
            for wy in (-5, 0, 5):
                pygame.draw.line(s, (246, 244, 240), (hx + d * 24, y + 25 + wy // 2),
                                 (hx + d * 46, y + 22 + wy * 2), 2)
            pygame.draw.rect(s, (255, 255, 255), (hx + d * 18 - 3, y + 30, 7, 8))
        elif e["kind"] == "scorpion":
            scut = math.sin(e["phase"] * 2.2) * 5
            # أرجل مفصلية
            for i, lx in enumerate((12, 24, 36, 46)):
                ph = scut if i % 2 == 0 else -scut
                knee = (x + lx + (ph * 0.4), y + 34)
                foot = (x + lx - 8 + ph, y + 51)
                pygame.draw.lines(s, outline, False,
                                  [(x + lx, y + 38), knee, foot], 7)
                pygame.draw.lines(s, (126, 78, 36), False,
                                  [(x + lx, y + 38), knee, foot], 4)
            # ذيل مقسم فوق الظهر
            tail = [(cx - d * 20, y + 28), (cx - d * 42, y + 14),
                    (cx - d * 48, y - 8), (cx - d * 34, y - 24),
                    (cx - d * 16, y - 27)]
            pygame.draw.lines(s, outline, False, tail, 15)
            pygame.draw.lines(s, (164, 104, 48), False, tail, 11)
            for px, py in tail[1:]:
                pygame.draw.circle(s, (188, 126, 60), (int(px), int(py)), 8)
                pygame.draw.circle(s, (214, 156, 84), (int(px - 2), int(py - 3)), 3)
            pygame.draw.polygon(s, outline,
                                [(cx - d * 16, y - 36), (cx - d * 2, y - 20),
                                 (cx - d * 24, y - 14)])
            pygame.draw.polygon(s, (96, 54, 24),
                                [(cx - d * 16, y - 33), (cx - d * 6, y - 21),
                                 (cx - d * 22, y - 17)])
            # جسم مقسم مظلل
            pygame.draw.ellipse(s, outline, (x + 3, y + 17, 54, 28))
            pygame.draw.ellipse(s, (158, 102, 46), (x + 6, y + 19, 48, 24))
            pygame.draw.ellipse(s, (196, 138, 70), (x + 12, y + 21, 34, 13))
            for i in range(4):
                ax = x + 16 + i * 10
                pygame.draw.arc(s, (118, 72, 32), (ax, y + 20, 14, 22),
                                3.8, 5.8, 3)
            # رأس وملاقط
            hx = cx + d * 26
            pygame.draw.circle(s, outline, (int(hx), int(y + 30)), 14)
            pygame.draw.circle(s, (176, 116, 56), (int(hx), int(y + 30)), 12)
            pygame.draw.circle(s, (214, 156, 84), (int(hx - 3), int(y + 24)), 5)
            for sgn in (-1, 1):
                px = hx + d * 18
                py = y + 30 + sgn * 15
                pygame.draw.line(s, outline, (hx + d * 6, y + 30 + sgn * 6),
                                 (px, py), 10)
                pygame.draw.line(s, (164, 104, 48), (hx + d * 6, y + 30 + sgn * 6),
                                 (px, py), 6)
                pygame.draw.circle(s, outline, (int(px), int(py)), 12)
                pygame.draw.circle(s, (184, 122, 58), (int(px), int(py)), 10)
                pygame.draw.polygon(s, (222, 238, 246) if False else (120, 72, 32),
                                    [(px, py), (px + d * 20, py + sgn * 9),
                                     (px + d * 18, py - sgn * 2)])
                pygame.draw.polygon(s, (196, 138, 70),
                                    [(px, py), (px + d * 17, py - sgn * 11),
                                     (px + d * 20, py + sgn * 1)])
            for ex in (-5, 5):
                pygame.draw.circle(s, (255, 255, 255), (int(hx + d * 6), int(y + 25 + ex)), 4)
                pygame.draw.circle(s, (24, 18, 14), (int(hx + d * 8), int(y + 25 + ex)), 2)
        else:  # bee
            flap = math.sin(e["phase"] * 5) * 12
            # أجنحة شفافة مزدوجة
            for dx, dy, wdt in ((2, -22 - flap, 40), (22, -16 - flap * 0.7, 34)):
                def _make_wing(wdt=wdt):
                    wing = pygame.Surface((56, 40), pygame.SRCALPHA)
                    pygame.draw.ellipse(wing, (226, 246, 255, 168), (2, 4, wdt, 26))
                    pygame.draw.ellipse(wing, (255, 255, 255, 210), (2, 4, wdt, 26), 2)
                    pygame.draw.line(wing, (190, 226, 244, 190), (6, 22), (wdt - 4, 10), 2)
                    return wing
                s.blit(_cached(("wing", wdt), _make_wing), (x + dx, y + dy))
            # أرجل صغيرة
            for lx in (18, 30, 42):
                pygame.draw.line(s, outline, (x + lx, y + 34), (x + lx - 4, y + 46), 5)
            # جسم مخطط مظلل
            pygame.draw.ellipse(s, outline, (x + 1, y - 3, 58, 42))
            pygame.draw.ellipse(s, (252, 208, 46), (x + 4, y, 52, 36))
            pygame.draw.ellipse(s, (255, 228, 110), (x + 10, y + 3, 36, 17))
            for sx, sw in ((17, 10), (31, 10), (44, 7)):
                # شريط منحني داخل حدود الجسم تقريبًا
                pygame.draw.ellipse(s, (52, 42, 32), (x + sx, y + 2, sw, 32))
                pygame.draw.ellipse(s, (252, 208, 46), (x + sx + sw - 3, y + 1, 7, 34))
            pygame.draw.ellipse(s, outline, (x + 4, y, 52, 36), 3)
            pygame.draw.ellipse(s, (255, 244, 176), (x + 12, y + 5, 20, 10))
            # إبرة
            pygame.draw.polygon(s, outline,
                                [(cx - d * 27, y + 12), (cx - d * 46, y + 19),
                                 (cx - d * 27, y + 27)])
            pygame.draw.polygon(s, (84, 70, 58),
                                [(cx - d * 27, y + 15), (cx - d * 42, y + 19),
                                 (cx - d * 27, y + 24)])
            # وجه غاضب لطيف + قرنا استشعار
            hx = cx + d * 17
            for sgn in (-1, 1):
                ax = hx + sgn * 7
                pygame.draw.arc(s, outline, (ax - 8, y - 18, 18, 22),
                                3.4 if sgn < 0 else 5.8, 5.9 if sgn < 0 else 8.2, 3)
                pygame.draw.circle(s, (252, 208, 46), (int(ax + sgn * 8), int(y - 15)), 4)
            pygame.draw.circle(s, (255, 255, 255), (int(hx), int(y + 13)), 8)
            pygame.draw.circle(s, (26, 22, 20), (int(hx + d * 3), int(y + 13)), 4)
            pygame.draw.circle(s, (255, 255, 255), (int(hx + d * 4), int(y + 11)), 2)
            pygame.draw.line(s, outline, (hx - 8, y + 2), (hx + d * 7, y + 6), 4)
            pygame.draw.arc(s, outline, (hx - 6, y + 17, 15, 11), 3.5, 5.9, 3)
            pygame.draw.circle(s, (248, 164, 140), (int(hx - d * 10), int(y + 21)), 5)
        if self.freeze_t > 0:
            def _make_ice():
                ice = pygame.Surface((82, 82), pygame.SRCALPHA)
                ice.fill((150, 220, 255, 104))
                pygame.draw.polygon(ice, (220, 246, 255, 150),
                                    [(8, 70), (34, 12), (52, 12), (26, 70)])
                return ice
            s.blit(_cached("ice", _make_ice), (x - 12, y - 26))
            pygame.draw.rect(s, (196, 238, 255), (x - 12, y - 26, 82, 82), 3,
                             border_radius=14)
            for dx, dy in ((8, 10), (64, 18), (20, 64)):
                pygame.draw.line(s, (240, 252, 255), (x - 12 + dx, y - 26 + dy - 7),
                                 (x - 12 + dx, y - 26 + dy + 7), 3)
                pygame.draw.line(s, (240, 252, 255), (x - 12 + dx - 7, y - 26 + dy),
                                 (x - 12 + dx + 7, y - 26 + dy), 3)

    # ---------- البطل 2.5D
    def _draw_hero_shape(self, surf, cx, feet, s=1.0, facing=1, walk_phase=0.0,
                         moving=False, airborne=False, vy=0.0, skin=None,
                         shield=False, squash=0.0, stretch=0.0):
        """يرسم الشامي بحجم s حول (cx, feet). squash/stretch بمعامل -..+."""
        skin = skin or self.skin
        col = SKIN_COLORS.get(skin, SKIN_COLORS["classic"])
        f = 1 if facing >= 0 else -1
        sx = s * (1.0 + squash * 0.55 - stretch * 0.28)
        sy = s * (1.0 - squash * 0.5 + stretch * 0.42)
        bob = abs(math.sin(walk_phase)) * 2.0 if moving and not airborne else 0.0
        swing = math.sin(walk_phase) if moving and not airborne else 0.0
        outline = (52, 34, 28)
        skin_c = col.get("skin", (246, 196, 154))
        skin_dark = _shade(skin_c, 0.82)
        skin_light = _shade(skin_c, 1.1)

        def X(dx):
            return cx + dx * sx

        def Y(dy):
            # الاهتزاز العمودي للجسم العلوي فقط: القدمان ثابتتان على الأرض
            bob_f = max(0.0, min(1.0, -dy / 70.0))
            return feet + (dy - bob * bob_f) * sy

        def P(dx, dy):
            return (X(dx), Y(dy))

        def R(dx, dy, w, h):
            return (X(dx), Y(dy), w * sx, h * sy)

        def poly(color, pts, width=0):
            pygame.draw.polygon(surf, color, [P(a, b) for a, b in pts], width)

        def line(color, a, b, w=4):
            pygame.draw.line(surf, color, P(*a), P(*b), max(1, int(w * s)))

        def circ(color, dx, dy, r, width=0):
            pygame.draw.circle(surf, color, (int(X(dx)), int(Y(dy))),
                               max(1, int(r * s)), width)

        def ell(color, dx, dy, w, h, width=0):
            pygame.draw.ellipse(surf, color, R(dx, dy, w, h), width)

        def limb(a, b, c, color, w):
            # طرف بمفصل: خط عريض بحدود داكنة ثم لون ثم إضاءة
            pygame.draw.lines(surf, outline, False, [P(*a), P(*b), P(*c)],
                              max(2, int((w + 5) * s)))
            pygame.draw.lines(surf, color, False, [P(*a), P(*b), P(*c)],
                              max(1, int(w * s)))
            pygame.draw.lines(surf, _shade(color, 1.16), False,
                              [P(a[0] - 2, a[1]), P(b[0] - 2, b[1])],
                              max(1, int(w * 0.36 * s)))

        # ظل تحت القدمين (يخف في الهواء)
        sh_w = 64 * s * (0.72 if airborne else 1.0)
        sh_alpha = 96 if airborne else 132
        def _make_hero_shadow(w=int(sh_w) + 8, h=int(18 * s) + 6, a=sh_alpha):
            sh = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.ellipse(sh, (30, 20, 40, a), sh.get_rect())
            return sh
        surf.blit(_cached(("hero_shadow", int(sh_w), int(18 * s), sh_alpha),
                          _make_hero_shadow),
                  (cx - sh_w / 2 - 4, feet - 7 * s))

        # عباية خلفية متموجة
        if col.get("cape"):
            wave = math.sin(walk_phase * 0.9) * 5 if (moving or airborne) else 0.0
            cape = col["cape"]
            poly(outline, [(-f * 12, -78), (-f * (47 + wave), -34),
                           (-f * (46 + wave), -12), (-f * 8, -30)])
            poly(cape, [(-f * 12, -78), (-f * (43 + wave), -36),
                        (-f * (42 + wave), -16), (-f * 8, -30)])
            poly(_shade(cape, 0.76), [(-f * 12, -78), (-f * (34 + wave), -40),
                                      (-f * (28 + wave), -18), (-f * 8, -30)])
            poly(_shade(cape, 1.16), [(-f * 12, -78), (-f * (43 + wave), -36),
                                      (-f * 30, -52)])

        # ذراع خلفية (وراء الجسم)
        arm_swing = swing * 15
        if airborne:
            back_hand = (-f * 34, -88)
            back_elbow = (-f * 30, -66)
        else:
            back_hand = (-20 - arm_swing * 0.8, -42)
            back_elbow = (-27 - arm_swing * 0.4, -60)
        limb((-16, -70), back_elbow, back_hand, _shade(col["shirt"], 0.86), 9)
        circ(outline, back_hand[0], back_hand[1], 8)
        circ(skin_dark, back_hand[0], back_hand[1], 6.5)

        # أرجل سروال واسع + حذاء
        leg_pose = []
        for side, ph in ((-1, swing), (1, -swing)):
            if airborne:
                knee = (side * 15 + f * (6 if side > 0 else -4), -22)
                foot = (side * 13 + f * (14 if side > 0 else -12),
                        -6 if side > 0 else -14)
            elif moving:
                knee = (side * 11 + ph * 13, -21 - max(0.0, ph) * 5)
                foot = (side * 11 + ph * 21, -3 - max(0.0, -ph) * 7)
            else:
                knee = (side * 12, -21)
                foot = (side * 13, -3)
            leg_pose.append((side, knee, foot))
        for side, knee, foot in leg_pose:
            pants = col["pants"] if side > 0 else _shade(col["pants"], 0.86)
            # سروال منتفخ: مضلع واسع عند الفخذ يضيق عند الكاحل
            poly(outline, [(side * 4, -40), (side * 19, -38),
                           (knee[0] + side * 11, knee[1]),
                           (foot[0] + side * 8, foot[1] - 8),
                           (foot[0] - side * 7, foot[1] - 8),
                           (knee[0] - side * 9, knee[1]), (side * 2, -30)])
            poly(pants, [(side * 4, -39), (side * 17, -37),
                         (knee[0] + side * 9, knee[1]),
                         (foot[0] + side * 6, foot[1] - 9),
                         (foot[0] - side * 5, foot[1] - 9),
                         (knee[0] - side * 7, knee[1]), (side * 3, -31)])
            poly(_shade(pants, 0.82), [(side * 12, -38),
                                        (knee[0] + side * 9, knee[1]),
                                        (foot[0] + side * 6, foot[1] - 9),
                                        (foot[0] + side * 1, foot[1] - 9),
                                        (knee[0] + side * 3, knee[1])])
            # كفة السروال
            line(col.get("trim", (245, 195, 70)),
                 (foot[0] - 7, foot[1] - 10), (foot[0] + 7, foot[1] - 10), 4)
            # حذاء بجلد ونعل وإضاءة
            shoe = col.get("shoe", (128, 78, 42))
            ell(outline, foot[0] - 11 + f * 3, foot[1] - 9, 27, 11)
            ell(shoe, foot[0] - 10 + f * 3, foot[1] - 10, 25, 10)
            ell(_shade(shoe, 1.3), foot[0] - 7 + f * 5, foot[1] - 11, 15, 5)
            line((66, 42, 26), (foot[0] - 12 + f * 3, foot[1] - 1),
                 (foot[0] + 14 + f * 3, foot[1] - 1), 3.4)

        # جذع: قميص + صديرية مطرزة مفتوحة
        torso = [(-21, -78), (21, -78), (18, -34), (-18, -34)]
        poly(outline, [(-23, -80), (23, -80), (20, -32), (-20, -32)])
        poly(col["shirt"], torso)
        poly(_shade(col["shirt"], 0.88), [(8, -78), (21, -78), (18, -34), (6, -34)])
        poly(_shade(col["shirt"], 1.04), [(-21, -78), (-8, -78), (-9, -34), (-18, -34)])
        vest = col["vest"]
        trim = col.get("trim", (245, 195, 70))
        for side in (-1, 1):
            panel = [(side * 21, -79), (side * 5, -79), (side * 8, -36),
                     (side * 18, -36)]
            poly(vest if side > 0 else _shade(vest, 0.9), panel)
            poly(_shade(vest, 1.18) if side > 0 else _shade(vest, 1.05),
                 [(side * 21, -79), (side * 15, -79), (side * 14, -36),
                  (side * 18, -36)])
            # تطريز: خط ذهبي ونقاط وأزرار
            line(trim, (side * 6.5, -77), (side * 9.5, -38), 3)
            line(_shade(trim, 0.8), (side * 19, -77), (side * 16.5, -38), 2.4)
            for gy in (-70, -59, -48):
                circ(trim, side * 13.5, gy, 2.8)
                circ(_shade(trim, 1.35), side * 12.8, gy - 0.8, 1.1)
        for side in (-1, 1):
            circ(outline, side * 19, -74, 8.6)
            circ(vest if side > 0 else _shade(vest, 0.9), side * 19, -74, 7.2)
            circ(_shade(vest, 1.22), side * 17.5, -76.5, 2.8)
        # ياقة وأزرار قميص
        poly(_shade(col["shirt"], 0.92), [(-8, -80), (8, -80), (0, -68)])
        for gy in (-64, -55, -46):
            circ((120, 96, 70), 0, gy, 2.2)
        # حزام بإبزيم
        pygame.draw.rect(surf, outline, R(-21, -40, 42, 12),
                         border_radius=max(2, int(5 * s)))
        pygame.draw.rect(surf, col["belt"], R(-20, -39, 40, 10),
                         border_radius=max(2, int(4 * s)))
        pygame.draw.rect(surf, _shade(col["belt"], 1.22), R(-20, -39, 40, 4),
                         border_radius=max(2, int(3 * s)))
        pygame.draw.rect(surf, trim, R(-7, -40, 14, 12),
                         border_radius=max(2, int(3 * s)))
        pygame.draw.rect(surf, _shade(col["belt"], 0.8), R(-4, -37, 8, 6),
                         border_radius=max(1, int(2 * s)))
        circ(_shade(trim, 1.4), -4, -38, 1.6)

        # ذراع أمامية
        if airborne:
            front_hand = (f * 36, -94)
            front_elbow = (f * 31, -70)
        else:
            front_hand = (21 + arm_swing * 0.8, -42)
            front_elbow = (28 + arm_swing * 0.4, -60)
        limb((16, -70), front_elbow, front_hand, col["shirt"], 9.5)
        # كفة كم مطرزة + يد بأصابع
        circ(outline, front_hand[0], front_hand[1], 8.4)
        circ(skin_c, front_hand[0], front_hand[1], 7)
        circ(skin_light, front_hand[0] - 2, front_hand[1] - 2.5, 3)
        for fing in (-4, 0, 4):
            line(skin_dark, (front_hand[0] + fing * 0.7, front_hand[1] + 4),
                 (front_hand[0] + fing, front_hand[1] + 7.5), 1.8)

        # رقبة ورأس كبير
        pygame.draw.rect(surf, skin_dark, R(-7, -86, 14, 12),
                         border_radius=max(2, int(4 * s)))
        hy = -102
        # أذنان
        for side in (-1, 1):
            circ(outline, side * 22, hy + 3, 8)
            circ(skin_c, side * 22, hy + 3, 6.4)
            circ(skin_dark, side * 22.5, hy + 3, 3)
        # وجه مظلل: أساس + ظل جانب + إضاءة جبين/خد
        circ(outline, 0, hy, 25.5)
        circ(skin_c, 0, hy, 24)
        ell(skin_dark, 7, hy - 21, 17, 42)
        ell(skin_c, -6, hy - 22, 25, 44)
        ell(skin_light, -15, hy - 19, 19, 24)
        ell((250, 176, 152), -16, hy + 7, 13, 9)
        ell((250, 176, 152), 9, hy + 8, 11, 8)
        # شعر جانبي وسوالف
        hair = col.get("hair", (52, 36, 28))
        for side in (-1, 1):
            ell(hair, side * 21 - 4.5, hy - 14, 9, 21)
            ell(_shade(hair, 1.35), side * 21 - 4, hy - 13, 4.5, 13)
        # حاجبان
        for side in (-1, 1):
            ex = f * 3 + side * 10
            line(hair, (ex - 7, hy - 10), (ex + 7, hy - 11.5), 4.6)
        # عينان ببياض وبؤبؤ ولمعة ورموش
        for side in (-1, 1):
            ex = f * 3 + side * 10
            ell((255, 255, 255), ex - 6.5, hy - 7, 13, 14)
            ell(outline, ex - 6.5, hy - 7, 13, 14, width=max(1, int(1.8 * s)))
            circ((74, 48, 30), ex + f * 1.8, hy, 4.2)
            circ((24, 18, 16), ex + f * 2, hy, 2.6)
            circ((255, 255, 255), ex + f * 3, hy - 1.8, 1.3)
            line(outline, (ex - 6, hy - 6), (ex + 6, hy - 7), 2.4)
        # أنف
        line(skin_dark, (f * 4, hy + 1), (f * 8, hy + 8), 3.4)
        line(skin_light, (f * 2.5, hy), (f * 6, hy + 7), 2.2)
        circ(skin_dark, f * 5, hy + 9.5, 2)
        # شارب وابتسامة
        mustache = col.get("mustache", hair)
        for side in (-1, 1):
            ell(mustache, f * 3 + side * 8 - 8, hy + 10.5, 17, 7)
            ell(_shade(mustache, 1.3), f * 3 + side * 7 - 6, hy + 11, 11, 3.4)
        pygame.draw.arc(surf, (150, 78, 58),
                        R(f * 3 - 9, hy + 12, 18, 13), 3.55, 5.9,
                        max(2, int(3 * s)))
        if skin == "ninja":
            # قناع: شريط عينين وغطاء فم
            pygame.draw.rect(surf, (24, 24, 32), R(-24, hy - 13, 48, 17),
                             border_radius=max(3, int(7 * s)))
            pygame.draw.rect(surf, (52, 52, 68), R(-24, hy - 13, 48, 5),
                             border_radius=max(3, int(4 * s)))
            for side in (-1, 1):
                ex = f * 3 + side * 10
                ell((255, 255, 255), ex - 6, hy - 7, 12, 12)
                circ((24, 18, 16), ex + f * 2, hy - 1, 3)
                circ((255, 255, 255), ex + f * 3, hy - 2.6, 1.2)
            poly((30, 30, 40), [(-21, hy + 7), (21, hy + 7), (15, hy + 24),
                                (-15, hy + 24)])
            poly((48, 48, 62), [(-21, hy + 7), (0, hy + 7), (-4, hy + 24),
                                (-15, hy + 24)])
            line(col["belt"], (-20, hy + 8), (20, hy + 8), 3)
            # أطراف ربطة القناع تتطاير
            wave = math.sin(walk_phase) * 4 if (moving or airborne) else 0.0
            poly((24, 24, 32), [(-f * 20, hy - 8), (-f * (42 + wave), hy - 2),
                                (-f * 20, hy + 3)])
        # طربوش مظلل بشريط وشرّابة جانبية
        hat, hat2 = col["hat"], col["hat2"]
        poly(outline, [(-22, hy - 15), (-16, hy - 41), (16, hy - 41), (22, hy - 15)])
        poly(_shade(hat, 0.78), [(2, hy - 40), (16, hy - 41), (22, hy - 15), (4, hy - 15)])
        poly(hat, [(-20, hy - 16), (-15, hy - 40), (4, hy - 40), (5, hy - 16)])
        poly(_shade(hat, 1.2), [(-20, hy - 16), (-15, hy - 40), (-7, hy - 40),
                                (-9, hy - 16)])
        ell(outline, -17, hy - 48, 34, 15)
        ell(hat2, -16, hy - 47, 32, 13)
        ell(_shade(hat2, 1.22), -12, hy - 47, 18, 7)
        pygame.draw.rect(surf, _shade(hat, 0.62), R(-21, hy - 21, 42, 7),
                         border_radius=max(2, int(3 * s)))
        pygame.draw.rect(surf, trim, R(-21, hy - 16.5, 42, 2.6))
        tassel_swing = math.sin(walk_phase * 0.9) * 4 - max(-6, min(6, vy / 120))
        tx = -f * 25 + tassel_swing
        cord = []
        for t_i in range(9):
            tt = t_i / 8
            cord.append((tx * tt * tt, hy - 46 + 18 * tt))
        pygame.draw.lines(surf, (42, 36, 64), False,
                          [P(aa, bb) for aa, bb in cord], max(2, int(3 * s)))
        poly(outline, [(tx - 5.5, hy - 28), (tx + 5.5, hy - 28),
                       (tx + 3, hy - 14), (tx - 3, hy - 14)])
        poly((52, 44, 84), [(tx - 4.5, hy - 27), (tx + 4.5, hy - 27),
                            (tx + 2.5, hy - 15), (tx - 2.5, hy - 15)])
        line((110, 100, 156), (tx - 1.5, hy - 26), (tx - 1, hy - 16), 2)
        if skin == "golden":
            tick = pygame.time.get_ticks() / 280
            for i in range(7):
                gx = math.sin(tick + i * 2.1) * 34
                gy = -118 + (i * 17) % 92
                r = 3 + (i % 3)
                line((255, 240, 170), (gx - r, gy), (gx + r, gy), 2.4)
                line((255, 240, 170), (gx, gy - r), (gx, gy + r), 2.4)
                circ((255, 252, 220), gx, gy, 1.8)
        if shield:
            pygame.draw.circle(surf, (120, 220, 255),
                               (int(cx), int(Y(-58))), int(66 * s), max(2, int(4 * s)))
            pygame.draw.arc(surf, (220, 248, 255),
                            (cx - 66 * s, Y(-58) - 66 * s, 132 * s, 132 * s),
                            2.2, 4.1, max(2, int(5 * s)))

    def draw_hero(self):
        if self.invuln > 0 and int(pygame.time.get_ticks() / 110) % 2 == 0:
            return  # وميض الحماية
        s = 1.18 if self.big > 0 else 0.92
        cx = round(self.px - round(self.cam) + self.pw / 2)
        feet = round(self.py + self.ph)
        moving = abs(self.anim_speed) > 25 and self.on_ground
        airborne = not self.on_ground
        stretch = 0.0
        if airborne:
            stretch = max(-0.1, min(0.3, -self.vy / 2600))
        squash = 0.34 * (self.squash_t / 0.18) if getattr(self, "squash_t", 0) > 0 else 0.0
        self._draw_hero_shape(self.screen, cx, feet, s=s, facing=self.facing,
                              walk_phase=self.walk_phase, moving=moving,
                              airborne=airborne, vy=self.vy,
                              shield=self.shield_on, squash=squash,
                              stretch=stretch)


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
        if self.state not in ("menu", "levels", "shop", "patch", "settings"):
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
            self.text(self.t("tagline"), self.font_small, (230, 240, 255), W // 2, 262)
            hover = self.start_button.collidepoint(self.mouse_pos)
            pygame.draw.rect(self.screen, (255, 205, 55) if hover else (245, 179, 1),
                             self.start_button, border_radius=36)
            pygame.draw.rect(self.screen, (120, 74, 0), self.start_button, 4, border_radius=36)
            self.text(self.t("start"), self.font_mid, (58, 28, 0), W // 2,
                      self.start_button.centery, shadow=False)
            for rect, key in ((self.levels_button, "levels_button"),
                              (self.shop_button, "shop_button")):
                hover = rect.collidepoint(self.mouse_pos)
                pygame.draw.rect(self.screen, (255, 205, 55) if hover else (245, 179, 1),
                                 rect, border_radius=25)
                pygame.draw.rect(self.screen, (120, 74, 0), rect, 4, border_radius=25)
                lab = self.t(key)
                lab_font = self._fit_font(lab, [self.font_mid, self.font_hud], rect.w - 16)
                self.text(lab, lab_font, (58, 28, 0), rect.centerx, rect.centery,
                          shadow=False)
            pygame.draw.ellipse(self.screen, (245, 190, 40), (34, 132, 24, 32))
            pygame.draw.ellipse(self.screen, (255, 220, 90), (34, 132, 24, 32), 3)
            self.text_left(self.t("wallet", coins=self.wallet), self.font_hud,
                           (255, 225, 120), 68, 148, shadow=False)
            for rect, key in ((self.patch_button, "patch_button"),
                              (self.settings_button, "settings_button")):
                hover = rect.collidepoint(self.mouse_pos)
                pygame.draw.rect(self.screen, (74, 62, 128) if hover else (52, 42, 96),
                                 rect, border_radius=25)
                pygame.draw.rect(self.screen, (245, 195, 70), rect, 3, border_radius=25)
                lab = self.t(key)
                lab_font = self._fit_font(lab, [self.font_hud, self.font_name], rect.w - 14)
                self.text(lab, lab_font, (255, 235, 170), rect.centerx, rect.centery,
                          shadow=False)
            self.text(self.t("menu_keys"), self.font_small,
                      (255, 255, 255), W // 2, 500)
            self.text(self.t("controls_move"),
                      self.font_small, (220, 230, 245), W // 2, 532)
            self.text(self.t("controls_other"),
                      self.font_small, (220, 230, 245), W // 2, 562)
            self.text(self.t("controls_screen"),
                      self.font_small, (220, 230, 245), W // 2, 592)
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
        elif self.state == "levels":
            self.draw_levels()
        elif self.state == "shop":
            self.draw_shop()
        elif self.state == "patch":
            self.draw_patch_notes()
        elif self.state == "settings":
            self.draw_settings()
        elif self.state == "pause":
            self.draw_pause_menu()
        elif self.state == "clear":
            nxt = self.t("clear_next") if self.level_idx < LEVEL_COUNT - 1 else self.t("clear_result")
            self.overlay(self.t("clear_title"),
                         [self.level_name(), self.level_governorate(),
                          self.t("coins", coins=self.coins_total), nxt],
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
    dt_smooth = 1.0 / FPS
    while running:
        raw_dt = min(clock.tick(FPS) / 1000.0, 0.05)
        # تنعيم زمن الإطار: إطارات قريبة من 60Hz تُثبّت على 1/60 حتى لا
        # تتذبذب خطوات الحركة والكاميرا (اهتزاز الشخصية) مع مؤقّت ويندوز
        if 0.012 < raw_dt < 0.021:
            dt_smooth = 1.0 / FPS
        else:
            dt_smooth += (raw_dt - dt_smooth) * 0.25
        dt = min(dt_smooth, 0.05)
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
