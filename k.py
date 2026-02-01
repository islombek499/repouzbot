import asyncio
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from yt_dlp import YoutubeDL

# --- SOZLAMALAR ---
TOKEN = "8124172682:AAGiYj-VgCpmE5IZkV__adBcYEj3vRyetN4"
DOWNLOAD_PATH = "downloads"

if not os.path.exists(DOWNLOAD_PATH):
    os.makedirs(DOWNLOAD_PATH)

bot = Bot(token=TOKEN)
dp = Dispatcher()

# yt-dlp sozlamalari (Maksimal tezlik uchun)
def get_ydl_opts(filename):
    return {
        'format': 'best',
        'outtmpl': filename,
        'quiet': True,
        'no_warnings': True,
        'external_downloader': 'aria2c', # Agar aria2 o'rnatilgan bo'lsa
        'external_downloader_args': ['-x', '16', '-s', '16', '-k', '1M'],
    }

async def download_video(url, message: types.Message):
    file_id = str(message.message_id)
    file_path = os.path.join(DOWNLOAD_PATH, f"{file_id}.mp4")
    
    status_msg = await message.answer("⏳ Yuklanmoqda...")

    try:
        loop = asyncio.get_event_loop()
        with YoutubeDL(get_ydl_opts(file_path)) as ydl:
            # Video yuklash (bloklamasligi uchun thread'da ishlaydi)
            await loop.run_in_executor(None, lambda: ydl.download([url]))

        # Videoni yuborish
        video_file = types.FSInputFile(file_path)
        await message.answer_video(video=video_file, caption="✅ Tayyor!")
        await status_msg.delete()
        
    except Exception as e:
        await status_msg.edit_text(f"❌ Xatolik: {str(e)}")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path) # Serverda joy egallamasligi uchun o'chiramiz

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    await message.answer("Salom! Instagram, YouTube, TikTok yoki Pinterest linkini yuboring.")

@dp.message(F.text.contains("http"))
async def handle_link(message: types.Message):
    url = message.text
    await download_video(url, message)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
