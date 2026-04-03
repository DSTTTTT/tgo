import requests
import time
import mysql.connector
import re

# =========================
# BOT CONFIG
# =========================
BOT_TOKEN = "8703771122:AAHybeov1XzI2LNzmKbyXkk9pDamcJqdYNY"
GROUP_ID = -1002751747866

# =========================
# DATABASE
# =========================
db = mysql.connector.connect(
    host="sunset.hostns.io",
    user="flashlau_nsf",
    password="5wJMShpraBNuZb@",
    database="flashlau_otp_system"
)

cursor = db.cursor()

# =========================
# LAST UPDATE ID
# =========================
last_update_id = None

# =========================
# MAIN LOOP
# =========================
while True:
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"

        if last_update_id:
            url += f"?offset={last_update_id + 1}"

        res = requests.get(url).json()

        for update in res["result"]:
            last_update_id = update["update_id"]

            if "message" not in update:
                continue

            msg = update["message"]
            chat_id = msg["chat"]["id"]
            text = msg.get("text", "")

            # ONLY GROUP
            if str(chat_id) != str(GROUP_ID):
                continue

            # =========================
            # OTP FIND
            # =========================
            codes = re.findall(r'\b\d{4,6}\b', text)

            if not codes:
                continue

            # LAST 3 DIGIT
            last3_match = re.search(r'(\d{3})\D*$', text)
            last3 = last3_match.group(1) if last3_match else None

            if not last3:
                continue

            for code in codes:

                # DUPLICATE CHECK
                cursor.execute("SELECT id FROM otp_logs WHERE code=%s LIMIT 1", (code,))
                if cursor.fetchone():
                    continue

                # INSERT
                cursor.execute(
                    "INSERT INTO otp_logs (last3, code, message) VALUES (%s,%s,%s)",
                    (last3, code, text)
                )
                db.commit()

                print("Saved:", code)

    except Exception as e:
        print("Error:", e)

    time.sleep(2)