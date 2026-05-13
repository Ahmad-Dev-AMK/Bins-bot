import requests
import time

# 1. إعدادات تلغرام
TELEGRAM_TOKEN = "8780656375:AAG-EXyQ9AOjDCGJRetxuHFOGk2COdLbeqM"
TELEGRAM_CHAT_ID = "7507738793" 

# 2. قائمة العملات (أقوى المشاريع التقنية المباحة)
HALAL_COINS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "ADAUSDT", "LINKUSDT", "AVAXUSDT", "DOTUSDT", "NEARUSDT"]

# 3. إعدادات النسب (تقسيم التنبيهات)
NORMAL_THRESHOLD = 0.03  # 3% تنبيه عادي
URGENT_THRESHOLD = 0.07  # 7% تنبيه عاجل (فرصة ذهبية)

def send_telegram_msg(message):
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message}
        requests.post(url, data=payload)
    except Exception as e:
        print(f"فشل إرسال رسالة تلغرام: {e}")

def get_all_prices():
    url = "https://api.binance.com/api/v3/ticker/price"
    try:
        response = requests.get(url, timeout=10) 
        data = response.json()
        return {item['symbol']: float(item['price']) for item in data}
    except Exception as e:
        print(f"خطأ في الاتصال: {e}")
        return None

def monitor():
    print("جاري تهيئة السكريبت وسحب الأسعار الأولية...")
    all_prices = get_all_prices()
    
    if not all_prices:
        print("تأكد من اتصال الإنترنت وجرب مرة ثانية.")
        return

    last_alert_prices = {}
    for coin in HALAL_COINS:
        if coin in all_prices:
            last_alert_prices[coin] = all_prices[coin]
            print(f"تم رصد {coin} بسعر {all_prices[coin]}$")

    send_telegram_msg("✅ البوت شغال! رح أراقب السوق وأخبرك إذا صار هبوط 3% أو انهيار 7%...")

    while True:
        try:
            current_prices = get_all_prices()
            
            if current_prices:
                for coin in HALAL_COINS:
                    current_price = current_prices.get(coin)
                    ref_price = last_alert_prices.get(coin)
                    
                    if current_price and ref_price:
                        change = (current_price - ref_price) / ref_price
                        
                        # التنبيه العاجل (7% أو أكثر)
                        if change <= -URGENT_THRESHOLD:
                            msg = f"🚨🔥 تنبيه عااااجل! فرصة شراء ممتازة!\nالعملة: {coin}\nالسعر الحالي: {current_price}$\nنسبة الهبوط: {change*100:.2f}% 📉📉"
                            print(msg)
                            send_telegram_msg(msg)
                            last_alert_prices[coin] = current_price
                            
                        # التنبيه العادي (بين 3% و 6.99%)
                        elif change <= -NORMAL_THRESHOLD:
                            msg = f"⚠️ تنبيه عادي: حركة هبوط بالسوق\nالعملة: {coin}\nالسعر الحالي: {current_price}$\nنسبة الهبوط: {change*100:.2f}% 📉"
                            print(msg)
                            send_telegram_msg(msg)
                            last_alert_prices[coin] = current_price
                            
                        # تحديث السعر المرجعي في حال الارتفاع
                        elif current_price > ref_price:
                            last_alert_prices[coin] = current_price

            time.sleep(30)
            
        except Exception as e:
            print(f"حدث خطأ أثناء الـ Loop: {e}")
            time.sleep(15)

if __name__ == "__main__":
    monitor()
