
import asyncio, os
from aiogram import Bot
from aiogram.types import InputMediaPhoto, InputMediaVideo
from zapostit import AsyncZapostit

TOKEN = os.getenv("BOT_TOKEN", "ВСТАВЬ_ТОКЕН_БОТА")
CHANNEL_ID = os.getenv("CHANNEL_ID", "@username_канала")
AUTHOR = "shariy"

bot = Bot(TOKEN)

async def publish(post):
    text = (post.text or "").strip()
    photos, videos = [], []
    for m in post.media:
        kind = str(m.kind).lower()
        if "photo" in kind or "image" in kind:
            photos.append(m.url)
        elif "video" in kind:
            videos.append(m.url)
    media = [InputMediaPhoto(media=u) for u in photos] + [InputMediaVideo(media=u) for u in videos]
    caption = text[:1024] if len(text) <= 1024 else None
    try:
        if len(media) == 1 and photos:
            await bot.send_photo(CHANNEL_ID, photos[0], caption=caption)
        elif len(media) == 1 and videos:
            await bot.send_video(CHANNEL_ID, videos[0], caption=caption, supports_streaming=True)
        elif len(media) > 1:
            if caption:
                media[0].caption = caption
            await bot.send_media_group(CHANNEL_ID, media[:10])
        elif text:
            await bot.send_message(CHANNEL_ID, text[:4096])
            return
        else:
            return
        if text and caption is None:
            await bot.send_message(CHANNEL_ID, text[:4096])
    except Exception as e:
        print("Ошибка публикации", post.url, e)
        # Запасной вариант: текст + ссылка на оригинал
        await bot.send_message(CHANNEL_ID, (text[:3500] + "\n\n" + post.url).strip())

async def main():
    import json
    posted = set()
    if os.path.exists("posted.json"):
        posted = set(json.load(open("posted.json")))
    first = not posted
    async with AsyncZapostit() as api:
        page = await api.get_posts_page(AUTHOR, limit=10)
        for post in reversed(page.items):
            if post.id in posted:
                continue
            posted.add(post.id)
            if not first:
                print("Новый пост:", post.url)
                await publish(post)
    json.dump(sorted(posted)[-200:], open("posted.json","w"))

if __name__ == "__main__":
    asyncio.run(main())
