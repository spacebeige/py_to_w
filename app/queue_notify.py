import queue
import threading
import time
import requests

q = queue.Queue()
URL = "http://localhost:3000/send"

def worker():
    while True:
        phone, message = q.get()
        try:
            requests.post(URL, json={"to": phone, "message": message})
            time.sleep(1.5)   # anti-ban delay
        except:
            pass
        q.task_done()

threading.Thread(target=worker, daemon=True).start()

def notify(phone, message):
    q.put((phone, message))


# EXAMPLE
notify("+918591025231", "✅ Notification queued successfully")
