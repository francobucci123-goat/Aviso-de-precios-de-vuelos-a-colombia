import requests
from typing import Optional

class TelegramNotifier:
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id

    def send(self, text: str, disable_web_page_preview: bool = True) -> Optional[dict]:
        if not self.bot_token or not self.chat_id:
            print("Telegram credentials not configured; skipping notification.")
            return None
        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": disable_web_page_preview,
        }
        r = requests.post(url, data=payload, timeout=15)
        try:
            return r.json()
        except Exception:
            return None


import smtplib
from email.mime.text import MIMEText

class EmailNotifier:
    def __init__(self, host: str, port: int, username: str, password: str, sender: str, recipient: str):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.sender = sender
        self.recipient = recipient

    def send(self, text: str, subject: str = "Alerta de vuelos a CTG ≤ precio objetivo"):
        if not (self.host and self.port and self.sender and self.recipient):
            print("Email no configurado; omitiendo envío.")
            return None
        msg = MIMEText(text, "plain", "utf-8")
        msg["Subject"] = subject
        msg["From"] = self.sender
        msg["To"] = self.recipient
        try:
            with smtplib.SMTP(self.host, self.port, timeout=20) as s:
                s.starttls()
                if self.username and self.password:
                    s.login(self.username, self.password)
                s.sendmail(self.sender, [self.recipient], msg.as_string())
            return {"ok": True}
        except Exception as e:
            print(f"Fallo envío email: {e}")
            return None
