import os
from dotenv import load_dotenv
from telethon import TelegramClient, events
from telethon.tl.types import InputBotInlineResult, UpdateBotInlineSend
from telethon.tl.custom import Button
import asyncio

load_dotenv()

api_id = int(os.environ.get("APP_ID"))
api_hash = os.environ.get("API_HASH")
bot_token = os.environ.get("TOKEN")

client = TelegramClient('bot', api_id, api_hash).start(bot_token=bot_token)


@client.on(events.NewMessage(pattern="^/start$"))
async def start(event):
    keyboard = [
        [Button.text("че го", resize=True, single_use=False)]
    ]
    await event.reply(
        "Бот запущен! Нажмите кнопку 'че го' ниже или введите @ИмяБота в поле ввода.",
        buttons=keyboard
    )


async def mention_all(chat_id):
    try:
        usrnum = 0
        usrtxt = ""
        async for usr in client.iter_participants(chat_id):
            if not usr.bot:
                usrnum += 1
                mention = f"[{usr.first_name}](tg://user?id={usr.id})"
                usrtxt += mention + " "
                if usrnum == 20:
                    await client.send_message(chat_id, f"Будем в доту играть или дрочить друг другу?\n{usrtxt}")
                    await asyncio.sleep(2)
                    usrnum = 0
                    usrtxt = ""
        if usrtxt:
            await client.send_message(chat_id, f"Будем в доту играть или дрочить друг другу?\n{usrtxt}")
    except Exception as e:

        await client.send_message(chat_id, f"Ошибка: {str(e)}")


@client.on(events.NewMessage(pattern="^/go$"))
async def go_command(event):
    if event.is_private:
        await event.respond("Эта функция работает только в группах!", buttons=Button.clear())
        return
    keyboard = [
        [Button.text("че го", resize=True, single_use=False)]
    ]
    await event.respond("Нажмите кнопку ниже для упоминания всех:", buttons=keyboard)
    await mention_all(event.chat_id)


@client.on(events.NewMessage(pattern="^че го$"))
async def handle_button(event):
    if event.is_private:
        await event.respond("Эта функция работает только в группах!", buttons=Button.clear())
        return
    await mention_all(event.chat_id)


@client.on(events.InlineQuery)
async def inline_query(event):
    if event.text.lower() not in ["", "go"]:
        await event.answer([])
        return
    results = [
        InputBotInlineResult(
            id="go",
            type="article",
            title="Упомянуть всех участников",
            description="Нажмите, чтобы упомянуть всех в группе с текстом 'че го'",
            send_message=event.builder.article(
                title="Упоминание всех",
                text="Начинаю упоминание..."
            )
        )
    ]
    await event.answer(results, cache_time=1)


@client.on(events.Raw)
async def chosen_inline_result(event):
    if isinstance(event, UpdateBotInlineSend) and event.id == "go":
        await mention_all(event.peer.chat_id)


client.run_until_disconnected()
