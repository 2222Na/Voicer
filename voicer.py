from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.enums import ContentType
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.filters.command import Command
from aiogram.types import FSInputFile
import asyncio
import os
import subprocess

bot = Bot("токен")
dp = Dispatcher()


START = '''
Просто отправь или перешли мне голосовое сообщение, и я сразу сконвертирую его в аудиофайл и пришлю обратно.
(бот сделан @UN2222NATE, по вопросам обращаться к нему)
'''

@dp.message(Command('start'))
async def start(message: Message):
    await message.reply(f"Привет, <b>{message.from_user.full_name}</b>! Я - бот, который переделывает голосовые сообщения в аудиофайлы. \n{START}", parse_mode="HTML")

@dp.message(F.content_type == ContentType.VOICE)
async def handle_voice(message: Message):
    file = await bot.get_file(message.voice.file_id)
    file_path = file.file_path
    ogg_filename = f"voice_{message.chat.id}.ogg"
    mp3_filename = f"audio_{message.chat.id}.mp3"

    await bot.download_file(file_path, destination=ogg_filename)

    subprocess.run(["ffmpeg", "-y", "-i", ogg_filename, mp3_filename], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    if os.path.exists(mp3_filename):
        audio = FSInputFile(mp3_filename)
        await message.answer_audio(audio)
        await message.answer("Вот твой аудиофайл 🎧")

    else:
        await message.answer("Что-то пошло не так. Аудиофайл не найден.")

    try:
        os.remove(ogg_filename)
        os.remove(mp3_filename)
    except Exception as e:
        print(f"Ошибка при удалении файлов: {e}")

@dp.message(F.content_type == ContentType.AUDIO)
async def handle_audio(message: Message):
    file = await bot.get_file(message.audio.file_id)
    file_path = file.file_path
    input_filename = f"audio_{message.chat.id}.mp3"
    output_filename = f"voice_{message.chat.id}.ogg"

    await bot.download_file(file_path, destination=input_filename)

    subprocess.run([
        "ffmpeg", "-y",
        "-i", input_filename,
        "-c:a", "libopus",
        "-b:a", "64k",
        "-vbr", "on",
        "-compression_level", "10",
        output_filename
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    if os.path.exists(output_filename):
        voice = FSInputFile(output_filename)
        await message.answer_voice(voice, caption="Вот твой файл как голосовое сообщение 🎤")

    else:
        await message.answer("Ошибка при конвертации в голосовое.")

    try:
        os.remove(input_filename)
        os.remove(output_filename)
    except Exception as e:
        print(f"Ошибка удаления: {e}")


async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
