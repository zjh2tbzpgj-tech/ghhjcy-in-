
# Coded by CLOVR

import os
import sys
import subprocess
import re
import time
import random
import threading
import logging
import json
import base64
import hmac
import hashlib
import urllib.parse
import binascii
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlencode
from io import BytesIO
import asyncio

# ==============================================================================
# تثبيت المكتبات المطلوبة تلقائياً
# ==============================================================================
def install_required_packages():
    """Install all required packages automatically"""
    required_packages = [
        'requests',
        'user_agent',
        'python-telegram-bot',
        'pillow',
        'aiohttp',
        'asyncio',
        'MedoSigner',
'pycryptodome'
    ]
    
    print("📦 Installing required packages...")
    
    for package in required_packages:
        try:
            if package == 'pillow':
                __import__('PIL')
            elif package == 'python-telegram-bot':
                __import__('telegram')
            else:
                __import__(package.replace('-', '_'))
            print(f"✅ {package} already installed")
        except ImportError:
            print(f"📦 Installing {package}...")
            try:
                if package == 'python-telegram-bot':
                    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-telegram-bot"])
                elif package == 'pillow':
                    subprocess.check_call([sys.executable, "-m", "pip", "install", "pillow"])
                else:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                print(f"✅ Successfully installed {package}")
            except Exception as e:
                print(f"❌ Failed to install {package}: {e}")

# تنفيذ تثبيت المكتبات
install_required_packages()

# الآن يمكن استيراد المكتبات
import requests
from user_agent import generate_user_agent
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ParseMode
import aiohttp

# ==============================================================================
# محاولة تثبيت واستيراد مكتبة MedoSigner
# ==============================================================================
def install_medosigner():
    """Install MedoSigner library for signing"""
    try:
        from MedoSigner import Argus, Gorgon, Ladon, md5
        return True
    except ImportError:
        print("⚠️ Installing MedoSigner library...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip"])
            from MedoSigner import Argus, Gorgon, Ladon, md5
            print("✅ Successfully installed MedoSigner")
            return True
        except Exception as e:
            print(f"❌ Failed to install MedoSigner: {e}")
            return False

MEDOSIGNER_AVAILABLE = install_medosigner()

# ==============================================================================
# إعدادات الألوان للطباعة في الكونسول
# ==============================================================================
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'

# ==============================================================================
# قاموس اللغات
# ==============================================================================
TEXTS = {
    'ar': {
        # الأوامر
        'start': 'بدء',
        'setup': 'إعداد',
        'run': 'تشغيل',
        'stop': 'إيقاف',
        'status': 'حالة',
        'help': 'مساعدة',
        
        # واجهة المستخدم
        'welcome': "🎭 *مرحباً بك في بوت TikTok Reporter*\n\n🤖 *مميزات البوت:*\n✅ إرسال بلاغات TikTok تلقائياً\n✅ استخدام توقيع MedoSigner المتقدم\n✅ دعم البروكسيات المتعددة\n✅ واجهة سهلة الاستخدام\n✅ إحصائيات مفصلة\n\n⚙️ *لبدء الاستخدام:*\n1. اختر اللغة من الأزرار أدناه\n2. استخدم /setup لإعداد البوت\n3. أضف الجلسات والبروكسيات\n4. اختر السبب والمستخدم\n5. استخدم /run للبدء\n\n🔐 *مطور البوت:* CLOVR",
        'choose_language': "🌍 *الرجاء اختيار اللغة:*\n\nPlease choose your language:",
        'language_set': "✅ تم تعيين اللغة إلى العربية",
        
        # إعداد الجلسات
        'setup_sessions': "🔧 *الخطوة 1: إضافة جلسات TikTok*\n\nاختر طريقة إضافة الجلسات:",
        'manual_sessions_single': "📝 إدخال يدوي (رسالة واحدة)",
        'upload_sessions_file': "📤 رفع ملف الجلسات",
        'skip_sessions': "⏩ تخطي (لاحقاً)",
        'manual_sessions_desc': "📝 *إدخال الجلسات يدوياً*\n\nأرسل جميع الجلسات في رسالة واحدة\nكل جلسة في سطر منفصل\nمثال:\n\nsession1\nsession2\nsession3",
        'upload_sessions_desc': "📤 *رفع ملف الجلسات*\n\nيرجى رفع ملف نصي (.txt) يحتوي على جلسات TikTok\nكل جلسة يجب أن تكون في سطر منفصل",
        'sessions_added': "✅ تم إضافة {} جلسة بنجاح",
        'sessions_saved': "✅ تم حفظ الجلسات\n\n🌐 *الخطوة 2: إضافة البروكسيات*",
        
        # إعداد البروكسيات
        'setup_proxies': "🌐 *الخطوة 2: إضافة البروكسيات*\n\nاختر طريقة إضافة البروكسيات:",
        'manual_proxies_single': "📝 إدخال يدوي (رسالة واحدة)",
        'upload_proxies_file': "📤 رفع ملف البروكسيات",
        'skip_proxies': "⏩ تخطي (بدون بروكسيات)",
        'manual_proxies_desc': "📝 *إدخال البروكسيات يدوياً*\n\nأرسل جميع البروكسيات في رسالة واحدة\nكل بروكسي في سطر منفصل\nمثال:\n\nhttp://proxy1.com:8080\nhttp://proxy2.com:8080\nsocks5://proxy3.com:1080",
        'upload_proxies_desc': "📤 *رفع ملف البروكسيات*\n\nيرجى رفع ملف نصي (.txt) يحتوي على بروكسيات\nكل بروكسي في سطر منفصل",
        'proxies_added': "✅ تم إضافة {} بروكسي بنجاح",
        'proxies_saved': "✅ تم حفظ البروكسيات\n\n👤 *الخطوة 3: إدخال اليوزر*",
        
        # إعداد اليوزر
        'enter_username': "👤 *الخطوة 3: إدخال اليوزر*\n\nأدخل يوزر TikTok المستهدف\nمثال: username",
        'searching_user': "🔍 جاري البحث عن المستخدم @{}...",
        'user_found': "✅ تم العثور على المستخدم:\n👤 اليوزر: @{}\n🆔 المعرف: {}\n\n📝 *الخطوة 4: اختر سبب البلاغ:*",
        'user_not_found': "❌ لم يتم العثور على المستخدم\nيرجى التحقق من اليوزر والمحاولة مرة أخرى",
        
        # إعداد السبب
        'choose_reason': "✅ تم اختيار السبب: *{}*\n\n⏱️ *الخطوة الأخيرة: وقت الانتظار*\nأدخل وقت الانتظار بين كل بلاغ (بالثواني)\nمثال: 1 ، 2 ، 0.5",
        'sleep_time_set': "✅ تم تعيين وقت الانتظار إلى {} ثانية\n\n🎉 *اكتمل الإعداد!*\nاستخدم /run لبدء الإبلاغ\nاستخدم /status لعرض الإعدادات",
        
        # أخطاء
        'setup_incomplete': "❌ لم يتم إعداد البوت بعد\nاستخدم /setup للإعداد أولاً",
        'missing_data': "❌ بيانات ناقصة: {}\nاستخدم /setup لإكمال الإعداد",
        'no_sessions': "❌ لم يتم إضافة أي جلسات\nأضف الجلسات أولاً",
        
        # تشغيل
        'start_report': "🚀 *بدأت عملية الإبلاغ*\n\n🎯 *المستخدم المستهدف:*\n• اليوزر: @{}\n• المعرف: `{}`\n\n📝 *سبب البلاغ:*\n• {}\n\n📊 *الإعدادات:*\n• عدد الجلسات: {}\n• وقت الانتظار: {} ثانية\n• وضع البروكسي: {}\n\n⏳ *جاري التشغيل...*",
        'report_stopped': "🛑 *تم إيقاف عملية الإبلاغ*\n\n📊 *الإحصائيات النهائية:*\n• إجمالي المحاولات: {}\n• البلاغات الناجحة: {}\n• البلاغات الفاشلة: {}\n• نسبة النجاح: {:.1f}%\n• الوقت الإجمالي: {:.1f} ثانية",
        'report_stopped_simple': "✅ تم إيقاف العملية",
        'no_active_process': "⚠️ لا توجد عملية قيد التشغيل",
        
        # حالة
        'current_status': "📊 *حالة التشغيل الحالية*\n\n• إجمالي المحاولات: {}\n• البلاغات الناجحة: {}\n• البلاغات الفاشلة: {}\n• نسبة النجاح: {:.1f}%\n• الوقت المنقضي: {:.1f} ثانية\n\n🔄 *جاري التشغيل...*",
        'settings_status': "⚙️ *حالة الإعدادات*\n\n🎯 *المستخدم:*\n• @{}\n\n📝 *سبب البلاغ:*\n• {}\n\n📊 *التفاصيل:*\n• الجلسات: {}\n• البروكسيات: {}\n• وقت الانتظار: {}\n\n❌ *لا توجد عملية نشطة*",
        'no_settings': "⚠️ لا توجد إعدادات مخزنة\nاستخدم /setup للبدء",
        
        # مساعدة
        'help_text': "🆘 *مساعدة - TikTok Reporter Bot*\n\n📋 *الأوامر المتاحة:*\n/start - بدء استخدام البوت\n/setup - إعداد البوت\n/run - بدء إرسال البلاغات\n/stop - إيقاف عملية الإبلاغ\n/status - عرض حالة التشغيل الحالية\n/help - عرض هذه الرسالة\n\n🔧 *خطوات الاستخدام:*\n1. استخدم /setup لإعداد البوت\n2. أضف جلسات TikTok\n3. أضف البروكسيات (اختياري)\n4. أدخل يوزر الهدف\n5. اختر سبب البلاغ\n6. عيّن وقت الانتظار\n7. استخدم /run للبدء\n8. استخدم /stop للإيقاف\n9. تابع الإحصائيات عبر /status\n\n⚠️ *ملاحظات مهمة:*\n• تأكد من صحة الجلسات\n• استخدم بروكسيات سريعة وموثوقة\n• وقت الانتظار الموصى به: 1-3 ثواني\n• يمكنك إيقاف العملية في أي وقت\n\n📞 *للإبلاغ عن مشاكل:*\n@CLOVR_Dev",
        
        # أزرار
        'arabic': 'العربية 🇸🇦',
        'english': 'English 🇺🇸',
        'next': 'التالي',
        'back': 'رجوع',
        'cancel': 'إلغاء',
        'done': 'تم',
        'yes': 'نعم',
        'no': 'لا',
        
        # أسباب البلاغات
        'reasons': {
            1: "محتوى إباحي",
            2: "سلوك ضار أو عنيف",
            3: "إرهاب",
            4: "انتهاك حقوق الملكية",
            5: "خداع أو احتيال",
            6: "مضايقة أو تنمر",
            7: "معلومات خاطئة",
            8: "انتهاك خصوصية",
            9: "خطر على الأطفال",
            10: "إيذاء النفس",
            11: "انتحال",
            12: "بلاغات عشوائية",
            13: "بلاغات مع بروكسيات",
        },
        
        # حالات
        'active': 'مفعل',
        'inactive': 'غير مفعل',
        'enabled': 'مفعل',
        'disabled': 'معطل',
        'with_proxy': 'مفعل',
        'without_proxy': 'غير مفعل',
    },
    
    'en': {
        # Commands
        'start': 'Start',
        'setup': 'Setup',
        'run': 'Run',
        'stop': 'Stop',
        'status': 'Status',
        'help': 'Help',
        
        # UI
        'welcome': "🎭 *Welcome to TikTok Reporter Bot*\n\n🤖 *Bot Features:*\n✅ Automatic TikTok reports\n✅ Advanced MedoSigner signing\n✅ Multiple proxy support\n✅ Easy-to-use interface\n✅ Detailed statistics\n\n⚙️ *To get started:*\n1. Choose your language from buttons below\n2. Use /setup to configure the bot\n3. Add sessions and proxies\n4. Choose reason and target user\n5. Use /run to start\n\n🔐 *Bot Developer:* CLOVR",
        'choose_language': "🌍 *Please choose your language:*",
        'language_set': "✅ Language set to English",
        
        # Sessions setup
        'setup_sessions': "🔧 *Step 1: Add TikTok Sessions*\n\nChoose how to add sessions:",
        'manual_sessions_single': "📝 Manual Entry (Single Message)",
        'upload_sessions_file': "📤 Upload Sessions File",
        'skip_sessions': "⏩ Skip (Later)",
        'manual_sessions_desc': "📝 *Manual Sessions Entry*\n\nSend all sessions in one message\nEach session on a separate line\nExample:\n\nsession1\nsession2\nsession3",
        'upload_sessions_desc': "📤 *Upload Sessions File*\n\nPlease upload a text file (.txt) containing TikTok sessions\nEach session should be on a separate line",
        'sessions_added': "✅ Successfully added {} sessions",
        'sessions_saved': "✅ Sessions saved\n\n🌐 *Step 2: Add Proxies*",
        
        # Proxies setup
        'setup_proxies': "🌐 *Step 2: Add Proxies*\n\nChoose how to add proxies:",
        'manual_proxies_single': "📝 Manual Entry (Single Message)",
        'upload_proxies_file': "📤 Upload Proxies File",
        'skip_proxies': "⏩ Skip (Without Proxies)",
        'manual_proxies_desc': "📝 *Manual Proxies Entry*\n\nSend all proxies in one message\nEach proxy on a separate line\nExample:\n\nhttp://proxy1.com:8080\nhttp://proxy2.com:8080\nsocks5://proxy3.com:1080",
        'upload_proxies_desc': "📤 *Upload Proxies File*\n\nPlease upload a text file (.txt) containing proxies\nEach proxy on a separate line",
        'proxies_added': "✅ Successfully added {} proxies",
        'proxies_saved': "✅ Proxies saved\n\n👤 *Step 3: Enter Username*",
        
        # Username setup
        'enter_username': "👤 *Step 3: Enter Username*\n\nEnter target TikTok username\nExample: username",
        'searching_user': "🔍 Searching for user @{}...",
        'user_found': "✅ User found:\n👤 Username: @{}\n🆔 ID: {}\n\n📝 *Step 4: Choose Report Reason:*",
        'user_not_found': "❌ User not found\nPlease check the username and try again",
        
        # Reason setup
        'choose_reason': "✅ Reason selected: *{}*\n\n⏱️ *Final Step: Wait Time*\nEnter wait time between each report (in seconds)\nExample: 1, 2, 0.5",
        'sleep_time_set': "✅ Wait time set to {} seconds\n\n🎉 *Setup Complete!*\nUse /run to start reporting\nUse /status to view settings",
        
        # Errors
        'setup_incomplete': "❌ Bot not configured yet\nUse /setup to configure first",
        'missing_data': "❌ Missing data: {}\nUse /setup to complete configuration",
        'no_sessions': "❌ No sessions added\nAdd sessions first",
        
        # Running
        'start_report': "🚀 *Started Reporting Process*\n\n🎯 *Target User:*\n• Username: @{}\n• ID: `{}`\n\n📝 *Report Reason:*\n• {}\n\n📊 *Settings:*\n• Sessions: {}\n• Wait time: {} seconds\n• Proxy mode: {}\n\n⏳ *Running...*",
        'report_stopped': "🛑 *Reporting Process Stopped*\n\n📊 *Final Statistics:*\n• Total attempts: {}\n• Successful reports: {}\n• Failed reports: {}\n• Success rate: {:.1f}%\n• Total time: {:.1f} seconds",
        'report_stopped_simple': "✅ Process stopped",
        'no_active_process': "⚠️ No active process running",
        
        # Status
        'current_status': "📊 *Current Running Status*\n\n• Total attempts: {}\n• Successful reports: {}\n• Failed reports: {}\n• Success rate: {:.1f}%\n• Elapsed time: {:.1f} seconds\n\n🔄 *Running...*",
        'settings_status': "⚙️ *Settings Status*\n\n🎯 *User:*\n• @{}\n\n📝 *Report Reason:*\n• {}\n\n📊 *Details:*\n• Sessions: {}\n• Proxies: {}\n• Wait time: {}\n\n❌ *No active process*",
        'no_settings': "⚠️ No settings stored\nUse /setup to start",
        
        # Help
        'help_text': "🆘 *Help - TikTok Reporter Bot*\n\n📋 *Available Commands:*\n/start - Start using the bot\n/setup - Configure the bot\n/run - Start sending reports\n/stop - Stop reporting process\n/status - View current status\n/help - Show this message\n\n🔧 *Usage Steps:*\n1. Use /setup to configure bot\n2. Add TikTok sessions\n3. Add proxies (optional)\n4. Enter target username\n5. Choose report reason\n6. Set wait time\n7. Use /run to start\n8. Use /stop to stop\n9. Monitor statistics via /status\n\n⚠️ *Important Notes:*\n• Ensure valid sessions\n• Use fast and reliable proxies\n• Recommended wait time: 1-3 seconds\n• You can stop anytime\n\n📞 *For issues:*\n@CLOVR_Dev",
        
        # Buttons
        'arabic': 'Arabic 🇸🇦',
        'english': 'English 🇺🇸',
        'next': 'Next',
        'back': 'Back',
        'cancel': 'Cancel',
        'done': 'Done',
        'yes': 'Yes',
        'no': 'No',
        
        # Report reasons
        'reasons': {
            1: "Pornographic Content",
            2: "Harmful or Violent Behavior",
            3: "Terrorism",
            4: "Copyright Infringement",
            5: "Deception or Fraud",
            6: "Harassment or Bullying",
            7: "Misinformation",
            8: "Privacy Violation",
            9: "Danger to Children",
            10: "Self-harm",
            11: "Impersonation",
            12: "Random Reports",
            13: "Reports with Proxies",
        },
        
        # Statuses
        'active': 'Active',
        'inactive': 'Inactive',
        'enabled': 'Enabled',
        'disabled': 'Disabled',
        'with_proxy': 'With Proxy',
        'without_proxy': 'Without Proxy',
    }
}

# ==============================================================================
# قوائم الأسباب (للإرسال)
# ==============================================================================
REASONS = [
    ("محتوى إباحي", "90114"),
    ("سلوك ضار أو عنيف", "90113"),
    ("إرهاب", "90115"),
    ("انتهاك حقوق الملكية", "90118"),
    ("خداع أو احتيال", "90119"),
    ("مضايقة أو تنمر", "90120"),
    ("معلومات خاطئة", "90121"),
    ("انتهاك خصوصية", "90122"),
    ("خطر على الأطفال", "90123"),
    ("إيذاء النفس", "90124"),
    ("انتحال", "90125"),
    ("بلاغات عشوائية", "RANDOM"),
    ("بلاغات مع بروكسيات", "PROXY_MODE"),
]

NEW_REPORT_REASONS = {}
NEW_REPORT_PARAMS = {}
for index, (title, code) in enumerate(REASONS, 1):
    NEW_REPORT_REASONS[index] = title
    NEW_REPORT_PARAMS[index] = {'reason': code}

MAX_THREADS = 200
TEST_URL = 'https://httpbin.org/ip'
PROXY_TIMEOUT = 10

# ==============================================================================
# إعدادات البوت
# ==============================================================================
BOT_TOKEN = "8380328575:AAEmSafRACjGJe6ZCcMcgzsIFirmrSvAcMQ"  # Put your token here
ADMIN_IDS = []  # Put admin IDs here

# ==============================================================================
# حالة البوت والمستخدمين
# ==============================================================================
user_sessions = {}
user_configs = {}
active_reports = {}

# ==============================================================================
# دوال مساعدة
# ==============================================================================
def print_success(text): print(f"{Colors.GREEN}✅ {text}{Colors.END}")
def print_error(text): print(f"{Colors.RED}❌ {text}{Colors.END}")
def print_warning(text): print(f"{Colors.YELLOW}⚠️  {text}{Colors.END}")
def print_info(text): print(f"{Colors.BLUE}ℹ️  {text}{Colors.END}")

def get_user_language(user_id):
    """Get user's selected language"""
    if user_id in user_sessions:
        return user_sessions[user_id].get('language', 'ar')
    return 'ar'

def t(user_id, key, **kwargs):
    """Get translated text for user"""
    lang = get_user_language(user_id)
    text = TEXTS[lang].get(key, key)
    
    # Handle nested keys
    if isinstance(text, dict) and 'reasons' in key:
        # Extract reason number from key if needed
        pass
    
    # Format with kwargs
    if kwargs:
        try:
            return text.format(**kwargs)
        except:
            return text
    
    return text

def format_proxy(proxy):
    """Format proxy URL"""
    p = proxy.strip()
    if not any(p.startswith(proto) for proto in ('http://', 'https://', 'socks5://', 'socks4://')):
        return 'http://' + p
    return p

async def check_proxy_async(proxy_url):
    """Check proxy asynchronously"""
    try:
        formatted_proxy = format_proxy(proxy_url)
        async with aiohttp.ClientSession() as session:
            async with session.get(TEST_URL, proxy=formatted_proxy, timeout=aiohttp.ClientTimeout(total=PROXY_TIMEOUT)) as resp:
                return proxy_url, resp.status == 200
    except:
        return proxy_url, False

async def check_proxies_concurrently_async(proxy_list):
    """Check multiple proxies concurrently"""
    working = []
    total = len(proxy_list)
    
    tasks = []
    for proxy in proxy_list:
        task = asyncio.create_task(check_proxy_async(proxy))
        tasks.append(task)
    
    for i, task in enumerate(asyncio.as_completed(tasks), 1):
        proxy, ok = await task
        if ok:
            working.append(format_proxy(proxy))
        progress = (i / total) * 100
        print(f"\r📊 Progress: {i}/{total} ({progress:.1f}%) - Working proxies: {len(working)}", end="")
    
    print()
    return working

def get_tiktok_user_id(username):
    """Get TikTok user ID"""
    try:
        headers = {
            'User-Agent': generate_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }
        resp = requests.get(f'https://www.tiktok.com/@{username}', headers=headers, timeout=10)
        
        patterns = [
            r'"user":\{"id":"(\d+)"',
            r'"userInfo":\{"user":\{"id":"(\d+)"',
            r'"targetUserId":"(\d+)"'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, resp.text)
            if match:
                return match.group(1)
        
        return None
    except Exception as e:
        print_error(f"Error getting user ID: {e}")
        return None

# ==============================================================================
# دالة التوقيع مع MedoSigner
# ==============================================================================
def sign(params, payload: str = None, sec_device_id: str = "", cookie: str or None = None,
         aid: int = 1233, license_id: int = 1611921764, sdk_version_str: str = "2.3.1.i18n",
         sdk_version: int = 2, platform: int = 19, unix: int = None):
    """Signing function using MedoSigner"""
    if not MEDOSIGNER_AVAILABLE:
        raise ImportError("MedoSigner library not available")
    
    from MedoSigner import Argus, Gorgon, Ladon, md5
    
    x_ss_stub = md5(payload.encode('utf-8')).hexdigest() if payload is not None else None
    if not unix:
        unix = int(time.time())
    
    # Get Gorgon signature
    gorgon_data = Gorgon(params, unix, payload, cookie).get_value()
    
    # Combine with Ladon and Argus signatures
    signed_data = gorgon_data | {
        "x-ladon": Ladon.encrypt(unix, license_id, aid),
        "x-argus": Argus.get_sign(params, x_ss_stub, unix, platform=platform, aid=aid,
                                  license_id=license_id, sec_device_id=sec_device_id,
                                  sdk_version=sdk_version_str, sdk_version_int=sdk_version)
    }
    
    return signed_data

# ==============================================================================
# دالة إعداد البلاغ
# ==============================================================================
def prepare_report(r_type, target_ID, session):
    """Prepare report request with signing"""
    if NEW_REPORT_REASONS.get(r_type) == 'بلاغات عشوائية':
        available_reasons_keys = [k for k, v in NEW_REPORT_REASONS.items() if v not in ['بلاغات عشوائية', 'بلاغات مع بروكسيات']]
        r_type = random.choice(available_reasons_keys)
    
    p = NEW_REPORT_PARAMS.get(r_type, {'reason': '90113'})
    reason_code = p.get('reason', '90113')

    url = 'https://api16-normal-c-alisg.tiktokv.com/aweme/v2/aweme/feedback/'
    iid = str(random.randint(1000000000000000000, 9999999999999999999))
    device_id = str(random.randint(1000000000000000000, 9999999999999999999))
    openudid = binascii.hexlify(os.urandom(8)).decode()
    uuid_val = str(uuid.uuid4())

    # Build parameters
    params = {
        "request_tag_from": "h5",
        "reason": reason_code,
        "logout_reporter_email": "",
        "enter_from": "others_homepage",
        "owner_id": target_ID,
        "is_osa_report": "false",
        "report_type": "user",
        "object_id": target_ID,
        "uri": "",
        "no_hw": "1",
        "is_osa_report_cg": "false",
        "isFirst": "1",
        "report_desc": "",
        "category": "",
        "device_platform": "android",
        "os": "android",
        "ssmix": "a",
        "channel": "googleplay",
        "aid": "1233",
        "app_name": "musical_ly",
        "version_code": "370805",
        "version_name": "37.8.5",
        "manifest_version_code": "2023708050",
        "update_version_code": "2023708050",
        "ab_version": "37.8.5",
        "resolution": "1600*900",
        "dpi": "240",
        "language": "en",
        "os_api": "28",
        "os_version": "9",
        "ac": "wifi",
        "is_pad": "0",
        "current_region": "US",
        "app_type": "normal",
        "sys_region": "US",
        "mcc_mnc": "310410",
        "timezone_name": "Asia/Riyadh",
        "carrier_region_v2": "310",
        "residence": "US",
        "app_language": "en",
        "carrier_region": "US",
        "timezone_offset": "10800",
        "host_abi": "arm64-v8a",
        "locale": "en-GB",
        "ac2": "wifi",
        "uoo": "0",
        "op_region": "US",
        "build_number": "37.8.5",
        "region": "GB",
        "ts": int(time.time()),
        "cdid": uuid_val,
        "iid": iid,
        "device_id": device_id,
        "openudid": openudid,
        "device_type": "SM-G973F",
        "device_brand": "samsung"
    }

    params['ts'] = int(time.time())
    params_str = urllib.parse.urlencode(params)
    
    # Build cookies
    cookie_str = (
        "passport_csrf_token=cd36f172117a17c0f5608c447faa74a5; "
        "passport_csrf_token_default=cd36f172117a17c0f5608c447faa74a5; "
        "store-idc=alisg; store-country-code=sa; store-country-code-src=uid; "
        "tt-target-idc=alisg; install_id=7574430313909978897; "
        "ttreq=1$aecf8336d4309de4d4dc9cd8255dec65fcadbdf3; "
        "tt_ticket_guard_has_set_public_key=1; "
        "d_ticket=b5730e75ca963567990a4aa22547b79fdf886; "
        "multi_sids=7452860048898540561%3Afa34e192a5db62faffdda0b89f9fc351%7C7530844147705775122%3A8eac33660e87f4620dc3e03166ae5ad4; "
        "cmpl_token=AgQQAPO_F-RPsLi8AH2i590r83wBDBfSf4_ZYKMbKw; "
        "sid_guard=8eac33660e87f4620dc3e03166ae5ad4%7C1763633245%7C15552000%7CTue%2C+19-May-2026+10%3A07%3A25+GMT; "
        "uid_tt=1c78b4ecadd4f7d5829a6ada5cec223ba9337668f4a57a8ddc95f4541272eecb; "
        "uid_tt_ss=1c78b4ecadd4f7d5829a6ada5cec223ba9337668f4a57a8ddc95f4541272eecb; "
        "sid_tt={session}; sessionid={session}; sessionid_ss={session}; "
        "tt_session_tlb_tag=sttt%7C3%7CjqwzZg6H9GINw-AxZq5a1P________-d0BKKgPBJF9SepNknban7VLvOqksBqnLD6IcfhajpY5M%3D; "
        "store-country-sign=MEIEDEL1eOhDLT1Xoe08EwQgu3zm-YkUFTUzMcuy90C4jO4GCw6t8MXuRH0MkiXTsF8EEPgo5cHmYcgZK5cket2-BKo; "
        "odin_tt=206cb86a04f56d8217ef7168b004ca03bf03f42b9eeed6692d5bc8bcedb277927fe795add07d95696dedcf3dc861346769b7001ea9dba57fc831a2b5c95687c9abee5f4694bea0757da56b17a305b99c; "
        "msToken=TB3L7Xml-grYNGpFUQVuUGiaMKmZATgiYwzBQJ35FiekhYkKnXA7U2-p-ec4jr7mY2e1dPrsH7DdLmZMjPLVDWDQZRL_4Xi3XChvksjpkK6HlLFmvMrLWmcrkg=="
    ).format(session=session)

    # Generate signature
    try:
        if not MEDOSIGNER_AVAILABLE:
            return None, None, None
        
        signature_data = sign(
            params=params_str,
            payload="",
            sec_device_id=device_id,
            cookie=cookie_str,
            aid=1233,
            license_id=1611921764,
            sdk_version_str="2.3.1.i18n",
            sdk_version=2,
            platform=19,
            unix=params['ts']
        )
        
        # Additional encryption
        key_b64 = "BAdHRolSnc/fSiVf30YaHrqinxqLKEJw4/0LsC5wXwFv3SJhS7TdoO04IQT2jtRKOwWaG4x2/MBzttoTNmuoj20="
        key = base64.b64decode(key_b64)
        timestamp = str(round(random.uniform(1.2, 1.6) * 100000000) * -1).encode()
        signature = hmac.new(key, timestamp, hashlib.sha512).hexdigest()
        ts_sign = f"ts.1.{signature}"
        
        payload = {
            "req_content": "ticket,path,timestamp",
            "timestamp": str(round(random.uniform(1.2, 1.6) * 100000000) * -1),
            "ts_sign": ts_sign
        }
        
        token = base64.b64encode(json.dumps(payload, separators=(',', ':')).encode()).decode()
        
        # Build headers
        headers = {
            'User-Agent': 'com.zhiliaoapp.musically/2024006030 (Linux; U; Android 9; en; SM-G973F; Build/PI;tt-ok/3.12.13.20)',
            'rpc-persist-pyxis-policy-v-tnc': '1',
            'x-bd-kmsv': '0',
            'x-tt-dm-status': 'login=1;ct=1;rt=1',
            'x-ss-req-ticket': str(round(random.uniform(1.2, 1.6) * 100000000) * -1) + '4632',
            'sdk-version': '2',
            'tt-ticket-guard-iteration-version': '0',
            'tt-ticket-guard-version': '3',
            'passport-sdk-version': '-1',
            'x-vc-bdturing-sdk-version': '2.3.13.i18n',
            'x-tt-store-region': 'ca',
            'x-tt-store-region-src': 'uid',
            'tt-ticket-guard-public-key': key_b64,
            'tt-ticket-guard-client-data': token,
            'Cookie': cookie_str,
            'x-argus': signature_data['x-argus'],
            'x-gorgon': signature_data['x-gorgon'],
            'x-khronos': signature_data['x-khronos'],
            'x-ladon': signature_data['x-ladon']
        }
        
        return url, headers, params
        
    except Exception as e:
        print_error(f"Error generating signature: {e}")
        return None, None, None

# ==============================================================================
# دالة التشغيل الرئيسية
# ==============================================================================
async def run_reports_for_user(user_id, config, stop_event):
    """Run reports for specific user"""
    sessions = config['sessions']
    proxies = config.get('proxies', [])
    sleep_time = config.get('sleep_time', 1)
    report_type = config['report_type']
    target_id = config['target_id']
    target_username = config['target_username']
    
    success = 0
    failed = 0
    total_attempts = 0
    
    proxy_mode = (NEW_REPORT_REASONS.get(report_type) == 'بلاغات مع بروكسيات') or bool(proxies)
    
    start_time = time.time()
    
    while not stop_event.is_set():
        for session in sessions:
            if stop_event.is_set():
                break
                
            total_attempts += 1
            try:
                # Prepare request
                url, headers, params = prepare_report(report_type, target_id, session)
                
                if url is None or headers is None or params is None:
                    failed += 1
                    continue
                
                proxy_config = None
                if proxy_mode and proxies:
                    proxy_url = random.choice(proxies)
                    formatted_proxy = format_proxy(proxy_url)
                    proxy_config = {'http': formatted_proxy, 'https': formatted_proxy}
                
                # Send request
                response = requests.get(
                    url, 
                    headers=headers, 
                    params=params, 
                    proxies=proxy_config, 
                    timeout=20
                )
                
                # Check result
                is_success = False
                try:
                    resp_json = response.json()
                    if resp_json.get('status_code') == 0:
                        is_success = True
                    else:
                        error_msg = resp_json.get('status_msg', 'Unknown Error')
                except:
                    error_msg = "Non-JSON Response"

                if is_success:
                    success += 1
                else:
                    failed += 1
                
                # Update statistics
                elapsed_time = time.time() - start_time
                success_rate = (success / total_attempts) * 100 if total_attempts > 0 else 0
                
                # Update user status
                active_reports[user_id] = {
                    'total': total_attempts,
                    'success': success,
                    'failed': failed,
                    'rate': success_rate,
                    'time': elapsed_time,
                    'running': True
                }
                
            except Exception as e:
                failed += 1
                print_error(f"Send error: {e}")
            
            await asyncio.sleep(sleep_time)
            
            if not config['continuous'] and total_attempts >= len(sessions):
                stop_event.set()
                break
    
    # Finish process
    active_reports[user_id] = {
        'total': total_attempts,
        'success': success,
        'failed': failed,
        'rate': (success / total_attempts * 100) if total_attempts > 0 else 0,
        'time': time.time() - start_time,
        'running': False
    }

# ==============================================================================
# دوال البوت
# ==============================================================================
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command handler"""
    user_id = update.effective_user.id
    
    # إنشاء زر لاختيار اللغة
    keyboard = [
        [InlineKeyboardButton("العربية 🇸🇦", callback_data='lang_ar'),
         InlineKeyboardButton("English 🇺🇸", callback_data='lang_en')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        TEXTS['ar']['choose_language'],
        reply_markup=reply_markup,
        parse_mode=ParseMode.MARKDOWN
    )

async def setup_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Setup command handler"""
    user_id = update.effective_user.id
    
    # التحقق من اللغة
    if user_id not in user_sessions or 'language' not in user_sessions[user_id]:
        await update.message.reply_text(
            "⚠️ Please choose language first using /start",
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    lang = user_sessions[user_id]['language']
    
    if user_id not in user_sessions:
        user_sessions[user_id] = {
            'step': 'setup_sessions',
            'language': lang,
            'config': {}
        }
    else:
        user_sessions[user_id]['step'] = 'setup_sessions'
    
    # إنشاء أزرار إضافة الجلسات
    keyboard = [
        [InlineKeyboardButton(TEXTS[lang]['manual_sessions_single'], callback_data='sessions_manual')],
        [InlineKeyboardButton(TEXTS[lang]['upload_sessions_file'], callback_data='sessions_file')],
        [InlineKeyboardButton(TEXTS[lang]['skip_sessions'], callback_data='sessions_skip')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        TEXTS[lang]['setup_sessions'],
        reply_markup=reply_markup,
        parse_mode=ParseMode.MARKDOWN
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages"""
    user_id = update.effective_user.id
    text = update.message.text
    
    if user_id not in user_sessions:
        return
    
    step = user_sessions[user_id]['step']
    lang = user_sessions[user_id].get('language', 'ar')
    
    # معالجة إدخال الجلسات يدوياً
    if step == 'sessions_manual_input':
        # تقسيم النص إلى سطور وإزالة الأسطر الفارغة
        sessions = [line.strip() for line in text.strip().split('\n') if line.strip()]
        
        if not sessions:
            await update.message.reply_text(
                "❌ لم يتم إدخال أي جلسات. يرجى المحاولة مرة أخرى."
            )
            return
        
        # حفظ الجلسات
        if 'config' not in user_sessions[user_id]:
            user_sessions[user_id]['config'] = {}
        
        user_sessions[user_id]['config']['sessions'] = sessions
        user_sessions[user_id]['step'] = 'setup_proxies'
        
        await update.message.reply_text(
            TEXTS[lang]['sessions_added'].format(len(sessions))
        )
        
        # عرض قائمة إضافة البروكسيات
        keyboard = [
            [InlineKeyboardButton(TEXTS[lang]['manual_proxies_single'], callback_data='proxies_manual')],
            [InlineKeyboardButton(TEXTS[lang]['upload_proxies_file'], callback_data='proxies_file')],
            [InlineKeyboardButton(TEXTS[lang]['skip_proxies'], callback_data='proxies_skip')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            TEXTS[lang]['setup_proxies'],
            reply_markup=reply_markup,
            parse_mode=ParseMode.MARKDOWN
        )
    
    # معالجة إدخال البروكسيات يدوياً
    elif step == 'proxies_manual_input':
        # تقسيم النص إلى سطور وإزالة الأسطر الفارغة
        proxies = [line.strip() for line in text.strip().split('\n') if line.strip()]
        
        if not proxies:
            await update.message.reply_text(
                "❌ لم يتم إدخال أي بروكسيات. يرجى المحاولة مرة أخرى."
            )
            return
        
        # حفظ البروكسيات
        if 'config' not in user_sessions[user_id]:
            user_sessions[user_id]['config'] = {}
        
        user_sessions[user_id]['config']['proxies'] = proxies
        user_sessions[user_id]['step'] = 'enter_username'
        
        await update.message.reply_text(
            TEXTS[lang]['proxies_added'].format(len(proxies))
        )
        
        # طلب إدخال اليوزر
        await update.message.reply_text(
            TEXTS[lang]['enter_username'],
            parse_mode=ParseMode.MARKDOWN
        )
    
    # معالجة إدخال اليوزر
    elif step == 'enter_username':
        username = text.strip().replace('@', '')
        
        if not username:
            await update.message.reply_text(
                "❌ يرجى إدخال يوزر صحيح."
            )
            return
        
        await update.message.reply_text(
            TEXTS[lang]['searching_user'].format(username)
        )
        
        # البحث عن معرف المستخدم
        user_id_tiktok = get_tiktok_user_id(username)
        
        if user_id_tiktok:
            if 'config' not in user_sessions[user_id]:
                user_sessions[user_id]['config'] = {}
            
            user_sessions[user_id]['config']['target_username'] = username
            user_sessions[user_id]['config']['target_id'] = user_id_tiktok
            user_sessions[user_id]['step'] = 'choose_reason'
            
            # إنشاء أزرار أسباب البلاغ
            keyboard = []
            for i in range(1, len(TEXTS[lang]['reasons']) + 1, 2):
                row = []
                if i <= len(TEXTS[lang]['reasons']):
                    row.append(InlineKeyboardButton(
                        f"{i}. {TEXTS[lang]['reasons'][i]}",
                        callback_data=f'reason_{i}'
                    ))
                if i + 1 <= len(TEXTS[lang]['reasons']):
                    row.append(InlineKeyboardButton(
                        f"{i+1}. {TEXTS[lang]['reasons'][i+1]}",
                        callback_data=f'reason_{i+1}'
                    ))
                keyboard.append(row)
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                TEXTS[lang]['user_found'].format(username, user_id_tiktok),
                reply_markup=reply_markup,
                parse_mode=ParseMode.MARKDOWN
            )
        else:
            await update.message.reply_text(TEXTS[lang]['user_not_found'])
    
    # معالجة وقت الانتظار
    elif step == 'waiting_for_sleep':
        try:
            sleep_time = float(text.strip())
            if sleep_time < 0:
                raise ValueError
            
            if 'config' not in user_sessions[user_id]:
                user_sessions[user_id]['config'] = {}
            
            user_sessions[user_id]['config']['sleep_time'] = sleep_time
            user_sessions[user_id]['config']['continuous'] = True
            user_sessions[user_id]['step'] = 'setup_complete'
            
            await update.message.reply_text(
                TEXTS[lang]['sleep_time_set'].format(sleep_time),
                parse_mode=ParseMode.MARKDOWN
            )
        except ValueError:
            await update.message.reply_text(
                "❌ إدخال غير صحيح. يرجى إدخال رقم صحيح (مثال: 1، 2، 0.5)"
            )

async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle callback queries"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    data = query.data
    
    # اختيار اللغة
    if data.startswith('lang_'):
        lang = data.split('_')[1]
        
        if user_id not in user_sessions:
            user_sessions[user_id] = {}
        
        user_sessions[user_id]['language'] = lang
        
        await query.edit_message_text(
            TEXTS[lang]['language_set'],
            parse_mode=ParseMode.MARKDOWN
        )
        
        # إرسال رسالة الترحيب بعد اختيار اللغة
        await context.bot.send_message(
            chat_id=user_id,
            text=TEXTS[lang]['welcome'],
            parse_mode=ParseMode.MARKDOWN
        )
    
    # معالجة الجلسات
    elif data == 'sessions_manual':
        lang = get_user_language(user_id)
        user_sessions[user_id]['step'] = 'sessions_manual_input'
        
        await query.edit_message_text(
            TEXTS[lang]['manual_sessions_desc'],
            parse_mode=ParseMode.MARKDOWN
        )
    
    elif data == 'sessions_file':
        lang = get_user_language(user_id)
        user_sessions[user_id]['step'] = 'sessions_file_input'
        
        await query.edit_message_text(
            TEXTS[lang]['upload_sessions_desc'],
            parse_mode=ParseMode.MARKDOWN
        )
    
    elif data == 'sessions_skip':
        lang = get_user_language(user_id)
        
        if 'config' not in user_sessions[user_id]:
            user_sessions[user_id]['config'] = {}
        
        user_sessions[user_id]['config']['sessions'] = []
        user_sessions[user_id]['step'] = 'setup_proxies'
        
        # عرض قائمة إضافة البروكسيات
        keyboard = [
            [InlineKeyboardButton(TEXTS[lang]['manual_proxies_single'], callback_data='proxies_manual')],
            [InlineKeyboardButton(TEXTS[lang]['upload_proxies_file'], callback_data='proxies_file')],
            [InlineKeyboardButton(TEXTS[lang]['skip_proxies'], callback_data='proxies_skip')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            TEXTS[lang]['setup_proxies'],
            reply_markup=reply_markup,
            parse_mode=ParseMode.MARKDOWN
        )
    
    # معالجة البروكسيات
    elif data == 'proxies_manual':
        lang = get_user_language(user_id)
        user_sessions[user_id]['step'] = 'proxies_manual_input'
        
        await query.edit_message_text(
            TEXTS[lang]['manual_proxies_desc'],
            parse_mode=ParseMode.MARKDOWN
        )
    
    elif data == 'proxies_file':
        lang = get_user_language(user_id)
        user_sessions[user_id]['step'] = 'proxies_file_input'
        
        await query.edit_message_text(
            TEXTS[lang]['upload_proxies_desc'],
            parse_mode=ParseMode.MARKDOWN
        )
    
    elif data == 'proxies_skip':
        lang = get_user_language(user_id)
        
        if 'config' not in user_sessions[user_id]:
            user_sessions[user_id]['config'] = {}
        
        user_sessions[user_id]['config']['proxies'] = []
        user_sessions[user_id]['step'] = 'enter_username'
        
        await query.edit_message_text(
            TEXTS[lang]['enter_username'],
            parse_mode=ParseMode.MARKDOWN
        )
    
    # اختيار السبب
    elif data.startswith('reason_'):
        reason_id = int(data.split('_')[1])
        lang = get_user_language(user_id)
        
        if 'config' not in user_sessions[user_id]:
            user_sessions[user_id]['config'] = {}
        
        user_sessions[user_id]['config']['report_type'] = reason_id
        user_sessions[user_id]['step'] = 'waiting_for_sleep'
        
        await query.edit_message_text(
            TEXTS[lang]['choose_reason'].format(TEXTS[lang]['reasons'][reason_id]),
            parse_mode=ParseMode.MARKDOWN
        )

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle document uploads"""
    user_id = update.effective_user.id
    
    if user_id not in user_sessions:
        return
    
    step = user_sessions[user_id]['step']
    lang = get_user_language(user_id)
    
    if step not in ['sessions_file_input', 'proxies_file_input']:
        return
    
    try:
        # تحميل الملف
        document = update.message.document
        file = await context.bot.get_file(document.file_id)
        
        # تحميل محتوى الملف
        file_content = await file.download_as_bytearray()
        content = file_content.decode('utf-8')
        
        # تقسيم المحتوى إلى سطور
        lines = [line.strip() for line in content.strip().split('\n') if line.strip()]
        
        if not lines:
            await update.message.reply_text(
                "❌ الملف فارغ أو لا يحتوي على بيانات صحيحة."
            )
            return
        
        if step == 'sessions_file_input':
            # حفظ الجلسات
            if 'config' not in user_sessions[user_id]:
                user_sessions[user_id]['config'] = {}
            
            user_sessions[user_id]['config']['sessions'] = lines
            user_sessions[user_id]['step'] = 'setup_proxies'
            
            await update.message.reply_text(
                TEXTS[lang]['sessions_added'].format(len(lines))
            )
            
            # عرض قائمة إضافة البروكسيات
            keyboard = [
                [InlineKeyboardButton(TEXTS[lang]['manual_proxies_single'], callback_data='proxies_manual')],
                [InlineKeyboardButton(TEXTS[lang]['upload_proxies_file'], callback_data='proxies_file')],
                [InlineKeyboardButton(TEXTS[lang]['skip_proxies'], callback_data='proxies_skip')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                TEXTS[lang]['setup_proxies'],
                reply_markup=reply_markup,
                parse_mode=ParseMode.MARKDOWN
            )
        
        elif step == 'proxies_file_input':
            # حفظ البروكسيات
            if 'config' not in user_sessions[user_id]:
                user_sessions[user_id]['config'] = {}
            
            user_sessions[user_id]['config']['proxies'] = lines
            user_sessions[user_id]['step'] = 'enter_username'
            
            await update.message.reply_text(
                TEXTS[lang]['proxies_added'].format(len(lines))
            )
            
            # طلب إدخال اليوزر
            await update.message.reply_text(
                TEXTS[lang]['enter_username'],
                parse_mode=ParseMode.MARKDOWN
            )
    
    except Exception as e:
        await update.message.reply_text(
            f"❌ خطأ في معالجة الملف: {str(e)}"
        )

async def run_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start reporting process"""
    user_id = update.effective_user.id
    lang = get_user_language(user_id)
    
    if user_id not in user_sessions or 'config' not in user_sessions[user_id]:
        await update.message.reply_text(
            TEXTS[lang]['setup_incomplete'],
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    config = user_sessions[user_id]['config']
    
    # التحقق من البيانات المطلوبة
    required_fields = ['sessions', 'target_id', 'target_username', 'report_type', 'sleep_time']
    missing_fields = [field for field in required_fields if field not in config]
    
    if missing_fields:
        await update.message.reply_text(
            TEXTS[lang]['missing_data'].format(', '.join(missing_fields)),
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    # التحقق من وجود جلسات
    if not config['sessions']:
        await update.message.reply_text(
            TEXTS[lang]['no_sessions'],
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    # بدء عملية الإبلاغ
    stop_event = threading.Event()
    
    # Get proxy status text
    proxy_status = TEXTS[lang]['with_proxy'] if config.get('proxies') else TEXTS[lang]['without_proxy']
    
    # Start message
    await update.message.reply_text(
        TEXTS[lang]['start_report'].format(
            config['target_username'],
            config['target_id'],
            TEXTS[lang]['reasons'][config['report_type']],
            len(config['sessions']),
            config['sleep_time'],
            proxy_status
        ),
        parse_mode=ParseMode.MARKDOWN
    )
    
    # تشغيل في خيط منفصل
    thread = threading.Thread(
        target=lambda: asyncio.run(run_reports_for_user(user_id, config, stop_event)),
        daemon=True
    )
    thread.start()
    
    # حفظ الحدث للإيقاف لاحقاً
    if 'stop_events' not in context.chat_data:
        context.chat_data['stop_events'] = {}
    context.chat_data['stop_events'][user_id] = stop_event

async def stop_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Stop reporting process"""
    user_id = update.effective_user.id
    lang = get_user_language(user_id)
    
    if 'stop_events' in context.chat_data and user_id in context.chat_data['stop_events']:
        context.chat_data['stop_events'][user_id].set()
        
        if user_id in active_reports:
            stats = active_reports[user_id]
            await update.message.reply_text(
                TEXTS[lang]['report_stopped'].format(
                    stats['total'],
                    stats['success'],
                    stats['failed'],
                    stats['rate'],
                    stats['time']
                ),
                parse_mode=ParseMode.MARKDOWN
            )
        else:
            await update.message.reply_text(TEXTS[lang]['report_stopped_simple'])
    else:
        await update.message.reply_text(TEXTS[lang]['no_active_process'])

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show bot status"""
    user_id = update.effective_user.id
    lang = get_user_language(user_id)
    
    if user_id in active_reports and active_reports[user_id]['running']:
        stats = active_reports[user_id]
        await update.message.reply_text(
            TEXTS[lang]['current_status'].format(
                stats['total'],
                stats['success'],
                stats['failed'],
                stats['rate'],
                stats['time']
            ),
            parse_mode=ParseMode.MARKDOWN
        )
    else:
        if user_id in user_sessions and 'config' in user_sessions[user_id]:
            config = user_sessions[user_id]['config']
            
            await update.message.reply_text(
                TEXTS[lang]['settings_status'].format(
                    config.get('target_username', 'N/A'),
                    TEXTS[lang]['reasons'].get(config.get('report_type', 1), 'N/A'),
                    len(config.get('sessions', [])),
                    len(config.get('proxies', [])),
                    config.get('sleep_time', 'N/A')
                ),
                parse_mode=ParseMode.MARKDOWN
            )
        else:
            await update.message.reply_text(
                TEXTS[lang]['no_settings'],
                parse_mode=ParseMode.MARKDOWN
            )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show help message"""
    user_id = update.effective_user.id
    lang = get_user_language(user_id)
    
    await update.message.reply_text(
        TEXTS[lang]['help_text'],
        parse_mode=ParseMode.MARKDOWN
    )

# ==============================================================================
# الدالة الرئيسية
# ==============================================================================
def main():
    """Main function to run the bot"""
    
    print("\n" + "="*60)
    print("🎭 TikTok Report Bot for Telegram - Enhanced Version")
    print("👨‍💻 Coded by CLOVR")
    print("="*60 + "\n")
    
    # التحقق من توكن البوت
    if not BOT_TOKEN:
        print_error("❌ Bot token not set!")
        print("Please set BOT_TOKEN in the code")
        return
    
    if not ADMIN_IDS:
        print_warning("⚠️ No admins set")
        print("Anyone will be able to use the bot")
    
    # التحقق من مكتبة MedoSigner
    if not MEDOSIGNER_AVAILABLE:
        print_error("❌ MedoSigner library not available!")
        print("Some features may not work properly")
    
    print_success("✅ All libraries installed and ready")
    print_info(f"🤖 Bot Token: {BOT_TOKEN[:10]}...")
    print_info(f"👑 Admins: {len(ADMIN_IDS)}")
    print_info(f"🌍 Supported languages: Arabic, English")
    
    # إنشاء تطبيق البوت
    application = Application.builder().token(BOT_TOKEN).build()
    
    # إضافة handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("setup", setup_command))
    application.add_handler(CommandHandler("run", run_command))
    application.add_handler(CommandHandler("stop", stop_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("help", help_command))
    
    # معالجة الرسائل النصية
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # معالجة رفع الملفات
    application.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    
    # معالجة استدعاءات الأزرار
    application.add_handler(CallbackQueryHandler(handle_callback_query))
    
    # تشغيل البوت
    print_success("🚀 Starting bot...")
    print_info("Press Ctrl+C to stop the bot\n")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 Bot stopped")
    except Exception as e:
        print_error(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()