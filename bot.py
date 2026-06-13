import os
import time
import random
import json
from instagrapi import Client

# 1. إعدادات الحساب والأدمنية
USERNAME = "royal.family.bot"
PASSWORD = "123a123"

# لستة الأدمنية المحمية (خاصة بأمر تصفير النقاط فقط)
ADMIN_USERNAMES = ["34cg_", "s0ulii1"]  

SESSION_FILE = "insta_session.json"
POINTS_FILE = "players_points.json"

bot = Client()

# دالة تنظيف النص لتسهيل قبول الإجابات بدون تعقيد الهمزات والتاء المربوطة
def clean_text(text):
    if not text:
        return ""
    text = text.strip().lower()
    # استبدال الألف بكل أشكالها إلى ألف عادية
    text = text.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    # استبدال التاء المربوطة بالهاء
    text = text.replace("ة", "ه")
    return text

# دالة تحميل وحفظ النقاط تلقائياً
def load_points():
    if os.path.exists(POINTS_FILE):
        try:
            with open(POINTS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_points(points_data):
    with open(POINTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(points_data, f, ensure_ascii=False, indent=4)

players_points = load_points()

# دالة تسجيل الدخول الذكي لحماية الحساب من الحظر
def login_bot():
    if os.path.exists(SESSION_FILE):
        print("🔄 جاري تسجيل الدخول عبر السيشن المحفوظ...")
        try:
            bot.load_settings(SESSION_FILE)
            bot.login(USERNAME, PASSWORD)
            print("✅ تم الدخول بنجاح!")
        except Exception as e:
            print(f"❌ فشل السيشن، جاري الدخول العادي: {e}")
            login_fresh()
    else:
        login_fresh()

def login_fresh():
    print("🔑 جاري تسجيل الدخول لأول مرة...")
    try:
        bot.login(USERNAME, PASSWORD)
        bot.dump_settings(SESSION_FILE)
        print("✅ تم تسجيل الدخول وحفظ السيشن بنجاح!")
    except Exception as e:
        print(f"🚨 خطأ في تسجيل الدخول: {e}")

# لستة الأسئلة
QUESTIONS = [
    {"q": "ما هو الشيء الذي يوصلك لبيتك دون أن يتحرك؟", "a": "الطريق"},
    {"q": "ما هو الشيء الذي يتحدث جميع لغات العالم؟", "a": "الصدى"},
    {"q": "شنو الشيء الي تذبحه وتبكي عليه؟", "a": "البصل"},
    {"q": "إخوة أربعة ولهم رأس واحد، فمن هم؟", "a": "أرجل الطاولة"},
    {"q": "كلما أخذت منه كبر وكلما أضفت إليه صغر.. فما هو؟", "a": "الحفرة"}
]

# لستة الإيموجيات
EMOJIS = [
    {"q": "🦁", "a": "اسد"},
    {"q": "🍎", "a": "تفاح"},
    {"q": "🚗", "a": "سيارة"},
    {"q": "🍕", "a": "بيتزا"},
    {"q": "🍌", "a": "موز"},
    {"q": "👑", "a": "تاج"}
]

# متغيرات إدارة الألعاب
game_active = False
current_game_type = ""  # "quiz" أو "emoji" لمعرفة نوع اللعبة عند التخطي
current_answer = ""
current_thread_id = ""

def check_messages():
    global game_active, current_game_type, current_answer, current_thread_id, players_points
    print("👀 البوت شغال الآن ويراقب الكروبات بحماية كاملة...")
    
    while True:
        try:
            threads = bot.direct_threads(amount=5, thread_message_limit=1)
            
            for thread in threads:
                thread_id = thread.id
                if not thread.messages:
                    continue
                
                try:
                    last_message = thread.messages[0]
                    text = last_message.text.strip() if last_message.text else ""
                    user_id = last_message.user_id
                except Exception:
                    continue
                    
                if user_id == bot.user_id:
                    continue
                
                try:
                    user_info = bot.user_info(user_id)
                    sender_username = user_info.username
                except Exception:
                    sender_username = ""
                
                # 1. قائمة الفعاليات
                if text in ["العاب", "الألعاب", "الالعاب"]:
                    menu_text = (
                        "🎮 القائمة الكاملة لفعاليات البوت 🎮\n\n"
                        "💡 اكتب الكلمة مباشرة لتشغيل اللعبة:\n\n"
                        "🧠 1. الأسئلة الماكرة ➡️ اكتب: اسئلة\n"
                        "🧩 2. تخمين الإيموجي ➡️ اكتب: ايموجي\n"
                        "⏭️ 3. لتخطي وجلب سؤال آخر ➡️ اكتب: تخطي\n"
                        "📊 4. لعرض نقاطك ➡️ اكتب: نقاطي\n"
                        "🏆 5. لعرض توب 5 بالجروب ➡️ اكتب: الترتيب\n\n"
                        "⚙️ أوامر الأدمنية المحمية:\n"
                        "🔄 تصفير النقاط ➡️ لإنهاء الجولة وتصفير الترتيب"
                    )
                    bot.direct_send(menu_text, thread_ids=[thread_id])
                    print(f"📜 أرسلت قائمة الألعاب للكروب: {thread_id}")
                
                # 2. أمر تصفير النقاط (للأدمنية فقط)
                elif text in ["تصفير النقاط", "تصفير"]:
                    if sender_username in ADMIN_USERNAMES:
                        players_points = {}
                        save_points(players_points)
                        bot.direct_send("🔄 تم إنهاء الجولة وتصفير جميع نقاط اللاعبين بنجاح بطلب من الأدمن! 🏁", thread_ids=[thread_id])
                    else:
                        bot.direct_send("❌ عذراً، هذا الأمر خاص بأدمنية البوت فقط!", thread_ids=[thread_id])
                
                # 3. أمر تخطي السؤال الحالي وجلب سؤال جديد تلقائياً (متاح للجميع)
                elif text in ["تخطي", "تخطه"] and game_active and thread_id == current_thread_id:
                    old_answer = current_answer
                    
                    # اختيار جولة جديدة تلقائياً حسب نوع اللعبة اللي جانت شغالة
                    if current_game_type == "quiz":
                        quiz = random.choice(QUESTIONS)
                        current_answer = quiz["a"]
                        msg_to_send = f"⏭️ تم تخطي السؤال السابق بطلبكم!\n💡 الجواب الصحيح كان: ({old_answer})\n\n🧠 السؤال الجديد التالي:\n{quiz['q']}"
                    else:
                        emoji_game = random.choice(EMOJIS)
                        current_answer = emoji_game["a"]
                        msg_to_send = f"⏭️ تم تخطي السؤال السابق بطلبكم!\n💡 الجواب الصحيح كان: ({old_answer})\n\n🎮 اكتب اسم الإيموجي الجديد التالي:\n{emoji_game['q']}"
                    
                    bot.direct_send(msg_to_send, thread_ids=[thread_id])
                    print(f"⏭️ تم تخطي السؤال وجلب جديد تلقائياً في الكروب: {thread_id}")
                
                # 4. عرض نقاط اللاعب
                elif text in ["نقاطي", "النقاط"]:
                    pts = players_points.get(str(user_id), {}).get("pts", 0)
                    bot.direct_send(f"👤 العضو: @{sender_username}\n📊 مجموع نقاطك الحالي هو: {pts} نقطة. 🔥", thread_ids=[thread_id])
                
                # 5. عرض توب 5 بالجروب
                elif text in ["الترتيب", "ترتيب"]:
                    if not players_points:
                        bot.direct_send("📊 قائمة لوحة الصدارة فارغة حالياً، ابدأوا باللعب لتجميع النقاط!", thread_ids=[thread_id])
                    else:
                        sorted_players = sorted(players_points.items(), key=lambda x: x[1]['pts'], reverse=True)[:5]
                        leaderboard = "🏆 لوحة صدارة كروب الملوك المؤقتة 🏆\n\n"
                        for idx, (uid, data) in enumerate(sorted_players, 1):
                            leaderboard += f"{idx}. @{data['name']} ➡️ {data['pts']} نقطة\n"
                        bot.direct_send(leaderboard, thread_ids=[thread_id])
                
                # 6. تفعيل لعبة الأسئلة أول مرة
                elif text in ["اسئلة", "الاسئلة"]:
                    if game_active:
                        bot.direct_send("⚠️ اكو لعبة شغالة هسة بالكروب! جاوبوا عليها أو اكتبوا `تخطي` لتغييرها.", thread_ids=[thread_id])
                    else:
                        quiz = random.choice(QUESTIONS)
                        current_answer = quiz["a"]
                        current_thread_id = thread_id
                        current_game_type = "quiz"
                        game_active = True
                        bot.direct_send(f"🧠 فعاليات الجدد | الأسئلة الماكرة\nالسؤال: {quiz['q']}", thread_ids=[thread_id])
                        print(f"🎲 أرسلت سؤال للكروب: {thread_id}")
                
                # 7. تفعيل لعبة الإيموجي أول مرة
                elif text in ["ايموجي", "الايموجي"]:
                    if game_active:
                        bot.direct_send("⚠️ اكو لعبة شغالة هسة بالكروب! جاوبوا عليها أو اكتبوا `تخطي` لتغييرها.", thread_ids=[thread_id])
                    else:
                        emoji_game = random.choice(EMOJIS)
                        current_answer = emoji_game["a"]
                        current_thread_id = thread_id
                        current_game_type = "emoji"
                        game_active = True
                        bot.direct_send(f"🎮 فعاليات الجدد | اكتب اسم الإيموجي التالي:\n{emoji_game['q']}", thread_ids=[thread_id])
                        print(f"🎲 أرسلت إيموجي للكروب: {thread_id}")
                
                # 8. فحص الإجابات ومنح النقاط (باستخدام الفحص المرن clean_text)
                elif game_active and thread_id == current_thread_id:
                    if clean_text(text) == clean_text(current_answer):
                        uid_str = str(user_id)
                        
                        if uid_str not in players_points:
                            players_points[uid_str] = {"name": sender_username, "pts": 0}
                        
                        players_points[uid_str]["pts"] += 1
                        players_points[uid_str]["name"] = sender_username
                        save_points(players_points)
                        
                        bot.direct_send(f"🎉 كفووو! العضو @{sender_username} جاوب صح!\nالجواب الفائز: ({current_answer})\n➕ حصلت على نقطة! مجموع نقاطك الحالي: {players_points[uid_str]['pts']} 🌟", thread_ids=[thread_id])
                        game_active = False
                        current_answer = ""
            
            time.sleep(2)
            
        except Exception as e:
            print(f"⚠️ تنبيه تم تخطيه تلقائياً: {e}")
            time.sleep(4)

# تشغيل البوت
login_bot()
check_messages()
