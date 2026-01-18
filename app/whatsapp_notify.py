import requests
import time

BAILEYS_URL = "http://localhost:3000/send"

def send_whatsapp_notification(phone, message, retries=3):
    payload = {
        "to": phone,          # e.g. "919876543210"
        "message": message
    }

    for attempt in range(retries):
        try:
            r = requests.post(BAILEYS_URL, json=payload, timeout=5)

            if r.status_code == 200:
                print("✅ WhatsApp message sent")
                return True

            else:
                print(f"⏳ WhatsApp not ready ({r.text})")
                time.sleep(2)

        except requests.exceptions.RequestException as e:
            print("⚠️ Connection error:", e)
            time.sleep(2)

    print("❌ Failed to send WhatsApp message")
    return False


# EXAMPLE USAGE
if __name__ == "__main__":
    send_whatsapp_notification(
        "+918591025231",
        "✅ Your report is ready.\nPlease open the app to view it."
    )
