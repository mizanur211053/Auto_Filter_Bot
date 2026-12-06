 
from datetime import timedelta, datetime
import pytz
import string
import random
from pyrogram import Client, filters
from pyrogram.types import LinkPreviewOptions, InlineKeyboardMarkup, InlineKeyboardButton
from database.users_chats_db import db
from info import ADMINS, PREMIUM_LOGS, TZ
from utils import get_seconds, temp

REDEEM_CODE = {}

def generate_code(length=10):
    letters_and_digits = string.ascii_letters + string.digits
    return ''.join(random.choice(letters_and_digits) for _ in range(length))

@Client.on_message(filters.command("add_redeem") & filters.user(ADMINS))
async def add_redeem_code(client, message):
    if len(message.command) == 3:
        try:
            time = message.command[1]
            num_codes = int(message.command[2])
        except ValueError:
            await message.reply_text("অনুগ্রহ করে তৈরি করার জন্য একটি বৈধ সংখ্যক কোড দিন।")
            return

        codes = []
        for _ in range(num_codes):
            code = generate_code()
            REDEEM_CODE[code] = time
            codes.append(code)

        codes_text = '\n'.join(f"➔ <code>/redeem {code}</code>" for code in codes)
        text = f"""
            <b>🎉 <u>গিফটকোড তৈরি হয়েছে ✅</u></b>

            <b> <u>মোট কোড:</u></b> {num_codes}

            {codes_text}

            <b>⏳ <u>সময়কাল:</u></b> {time}

            🌟<u>রিডিম কোডের নির্দেশনা</u>🌟

            <b> <u>তাৎক্ষণিক কপি করতে উপরের কোডে ক্লিক করুন</u>!</b>
            <b> <u>কপি করা কোডটি বটে পাঠান</u>\n আপনার প্রিমিয়াম ফিচার আনলক করতে!</b>

            <b>🚀 আপনার প্রিমিয়াম অ্যাক্সেস উপভোগ করুন! 🔥</b>
            """
        keyboard = InlineKeyboardMarkup([[InlineKeyboardButton("🔑 এখনই রিডিম করুন 🔥", url=f"https://t.me/{temp.U_NAME}")]])
        await message.reply_text(text, reply_markup=keyboard)
    else:
        await message.reply_text("<b>♻ ব্যবহার:\n\n➩ <code>/add_redeem 1min 1</code>,\n➩ <code>/add_redeem 1hour 10</code>,\n➩ <code>/add_redeem 1day 5</code></b>")


@Client.on_message(filters.command("redeem"))
async def redeem_code(client, message):
    user_id = message.from_user.id
    if len(message.command) == 2:
        redeem_code = message.command[1]

        if redeem_code in REDEEM_CODE:
            try:
                time = REDEEM_CODE[redeem_code]
                user = await client.get_users(user_id)
                try:
                    seconds = await get_seconds(time)
                except Exception:
                    await message.reply_text("রিডিম কোডে ভুল সময়ের ফরম্যাট আছে।")
                    return
                if seconds > 0:
                    data = await db.get_user(user_id)
                    current_expiry = data.get("expiry_time") if data else None
                    now_aware = datetime.now(pytz.utc)

                    if current_expiry:
                        current_expiry = current_expiry.replace(tzinfo=pytz.utc)
                    if current_expiry and current_expiry > now_aware:
                        expiry_str_in_ist = current_expiry.astimezone(TZ).strftime("%d-%m-%Y\n⏱️ মেয়াদ শেষের সময়: %I:%M:%S %p")
                        await message.reply_text(
                            f"🚫 <b>আপনার ইতিমধ্যে সক্রিয় প্রিমিয়াম অ্যাক্সেস আছে!</b>\n\n"
                            f"⏳ <b>বর্তমান প্রিমিয়ামের মেয়াদ শেষ:</b> {expiry_str_in_ist}\n\n"
                            f"<i>আপনার বর্তমান প্রিমিয়াম অ্যাক্সেসের মেয়াদ শেষ না হওয়া পর্যন্ত আপনি আরেকটি কোড রিডিম করতে পারবেন না।</i>\n\n"
                            f"<b>আমাদের সার্ভিস ব্যবহার করার জন্য ধন্যবাদ! 🔥</b>",
                            link_preview_options=LinkPreviewOptions(is_disabled=True)
                        )
                        return
                    REDEEM_CODE.pop(redeem_code, None)
                    expiry_time = now_aware + timedelta(seconds=seconds)
                    user_data = {"id": user_id, "expiry_time": expiry_time}
                    await db.update_user(user_data)

                    expiry_str_in_ist = expiry_time.astimezone(TZ).strftime("%d-%m-%Y\n⏱️ মেয়াদ শেষের সময়: %I:%M:%S %p")
                    await message.reply_text(
                        f"🎉 <b>প্রিমিয়াম সফলভাবে সক্রিয় হয়েছে! 🚀</b>\n\n"
                        f"👤 <b>ব্যবহারকারী:</b> {user.mention}\n"
                        f"⚡ <b>ব্যবহারকারীর আইডি:</b> <code>{user_id}</code>\n"
                        f"⏳ <b>প্রিমিয়াম অ্যাক্সেসের সময়কাল:</b> <code>{time}</code>\n"
                        f"⌛️ <b>মেয়াদ শেষের তারিখ:</b> {expiry_str_in_ist}",
                        link_preview_options=LinkPreviewOptions(is_disabled=True)
                    )
                    log_message = f"""
                        #Redeem_Premium 🔓

                        👤 <b>ব্যবহারকারী:</b> {user.mention}
                        ⚡ <b>ব্যবহারকারীর আইডি:</b> <code>{user_id}</code>
                        ⏳ <b>প্রিমিয়াম অ্যাক্সেসের সময়কাল:</b> <code>{time}</code>
                        ⌛️ <b>মেয়াদ শেষের তারিখ:</b> {expiry_str_in_ist}

                        🎉 প্রিমিয়াম সফলভাবে সক্রিয় হয়েছে! 🚀
                        """
                    await client.send_message(
                        PREMIUM_LOGS,
                        text=log_message,
                        link_preview_options=LinkPreviewOptions(is_disabled=True)
                    )
                else:
                    await message.reply_text("রিডিম কোডে ভুল সময়ের ফরম্যাট আছে।")
            except Exception as e:
                await message.reply_text(f"কোড রিডিম করার সময় একটি ত্রুটি ঘটেছে: {e}")
        else:
            await message.reply_text("ভুল রিডিম কোড অথবা মেয়াদ শেষ।")
    else:
        await message.reply_text("ব্যবহার: /redeem <code>")
