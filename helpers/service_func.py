#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import time                                 # Для представления времени в читаемом формате
import psutil                               # Для вытаскивания данных по ОЗУ сервера
from secret import apol_id, shobla_id, log_file, shobla_member       # Файл с токенами
import constants                            # Файл с константами
from functools import wraps                 # Для декоратора

_bot = None


# Функции для декоратора ошибок
def init_error_handler(bot_instance):
    global _bot
    _bot = bot_instance


def handler_error(error_code):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                # Поддерживаем и (bot, event), и (event,)
                if args and hasattr(args[0], 'send_message'):
                    bot_instance = args[0]
                    event = args[1] if len(args) > 1 else None
                else:
                    bot_instance = _bot
                    event = args[0] if args else None

                if bot_instance is not None:
                    send_error(bot_instance, event, error_code, e)
                else:
                    raise
        return wrapper
    return decorator


# Запись событий в файл log.txt при старте бота
def start_log(bot, text):
    try:
        with open(log_file, 'a', encoding='utf-8') as log_stream:
            log_stream.write(f'{time.ctime(time.time())} - {text}\n')
    except Exception as log_error:
        bot.send_message(apol_id, f'❌ Ошибка при записи лога\nТекст ошибки:\n{log_error}')


# Запись событий в файл log.txt
def log(bot, message, text):
    try:
        with open(log_file, 'a', encoding='utf-8') as log_stream:
            log_stream.write(f'{time.ctime(time.time())} - {text} by {shobla_member[message.from_user.id]["name"]}\n')
    except Exception as log_error:
        bot.send_message(apol_id, f'❌ Ошибка при записи лога\nТекст ошибки:\n{log_error}')


# Функция отправки ошибки
def send_error(bot, event, error_id, error_text):
    message = getattr(event, 'message', event)
    from_user = getattr(event, 'from_user', None) or getattr(message, 'from_user', None)
    chat = getattr(message, 'chat', None)

    first_name = getattr(from_user, 'first_name', '') or ''
    last_name = getattr(from_user, 'last_name', '') or ''
    username = getattr(from_user, 'username', None)
    username_str = f'@{username}' if username else 'N/A'

    chat_title = getattr(chat, 'title', '') or ''
    chat_first_name = getattr(chat, 'first_name', '') or ''
    chat_last_name = getattr(chat, 'last_name', '') or ''
    chat_id = getattr(chat, 'id', 'N/A')

    msg_text = getattr(event, 'text', None)
    if msg_text is None:
        msg_text = getattr(event, 'data', None)
    if msg_text is None:
        msg_text = getattr(message, 'text', None) or getattr(message, 'caption', None) or 'N/A'

    error_label = constants.errors[error_id] if 0 <= error_id < len(constants.errors) else f'Неизвестная ошибка #{error_id}'

    try:
        text = (
            f'❌ {error_label}\n'
            f'From user: {first_name} {last_name}\n'
            f'Username: {username_str}\n'
            f'Chat name: "{chat_title}" {chat_first_name} {chat_last_name}\n'
            f'Chat id: {chat_id}\n'
            f'Message: {msg_text}\n'
            f'Time: {time.ctime(time.time())}\n'
            f'Error text: {error_text}'
        )
        bot.send_message(apol_id, text)
        start_log(bot, text)
    except Exception as send_error_error:
        fallback_text = (
            f'{constants.errors[29]}:\n'
            f'Сообщение: {msg_text}\n'
            f'Текст ошибки: {send_error_error}\n'
            f'Изначальная ошибка: {error_text}'
        )
        start_log(bot, fallback_text)
        try:
            bot.send_message(apol_id, f'❌ {fallback_text}')
        except Exception:
            pass


# Функция отправки статуса загрузки памяти на сервере бота
def server_status(bot, message):
    try:
        if len(message.text) == 2:
            bot.send_message(apol_id, f'🤖 RAM used: {psutil.virtual_memory()[2]}% из 1024 Мбайт')
            log(bot, message, f'Отправка статуса памяти сервера - RAM free: {psutil.virtual_memory()[2]}% из 1024 Мбайт')
        else:
            bot.send_message(shobla_id, message.text[3:len(message.text)])
    except Exception as server_info_error:
        send_error(bot, message, 30, server_info_error)


# Функция отправки предупреждения о загрузке ОП на сервере бота
def alarm(bot):
    if psutil.virtual_memory()[2] > 60:
        bot.send_message(apol_id, f'‼️ *Oh shit, attention* ‼️\n💾 Used RAM: {psutil.virtual_memory()[2]}%', parse_mode='Markdown')
