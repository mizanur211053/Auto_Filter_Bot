#Join Telegram Channel - @DREAMXBOTZ

from pyrogram import Client, filters
from pyrogram.types import ChatJoinRequest
from database.users_chats_db import db
from info import ADMINS, AUTH_CHANNELS, AUTH_REQ_CHANNELS
from pyrogram import enums
from pyrogram.filters import create

def is_auth_req_channel(_, __, update):
    return update.chat.id in AUTH_REQ_CHANNELS

@Client.on_chat_join_request(create(is_auth_req_channel))
async def join_reqs(client, message: ChatJoinRequest):
    await db.add_join_req(message.from_user.id, message.chat.id)


@Client.on_message(filters.command("delreq") & filters.private & filters.user(ADMINS))
async def del_requests(client, message):
    await db.del_join_req()    
    await message.reply("<b>⚙ সফলভাবে চ্যানেল ছেড়ে যাওয়া ব্যবহারকারীদের মুছে ফেলা হয়েছে</b>")


@Client.on_chat_member_updated()
async def member_left(client, update):
    """Drop the stored join record as soon as a user leaves a force-sub
    channel, so the next file request asks them to join again."""
    try:
        if update.chat.id not in AUTH_CHANNELS + AUTH_REQ_CHANNELS:
            return
        new = update.new_chat_member
        if not new or not new.user:
            return
        joined = new.status in (enums.ChatMemberStatus.MEMBER,
                                enums.ChatMemberStatus.ADMINISTRATOR,
                                enums.ChatMemberStatus.OWNER) or (
            new.status == enums.ChatMemberStatus.RESTRICTED
            and getattr(new, "is_member", False))
        if not joined:
            await db.remove_join_req(new.user.id, update.chat.id)
            try:
                from utils import temp
                for kind in ("sub", "req"):
                    temp.FSUB_CACHE.pop((int(new.user.id), int(update.chat.id), kind), None)
            except Exception:
                pass
    except Exception:
        pass
