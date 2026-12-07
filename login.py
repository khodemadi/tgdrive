"""یک بار اجرا کن تا وارد اکانت تلگرامت بشی (شماره + کد تایید). فایل session ساخته میشه."""
import os
from dotenv import load_dotenv
from telethon.sync import TelegramClient

load_dotenv()
with TelegramClient("tgdrive", int(os.environ["API_ID"]), os.environ["API_HASH"]) as c:
    me = c.get_me()
    print("وارد شدی:", me.first_name, "- حالا میتونی app.py رو اجرا کنی")
