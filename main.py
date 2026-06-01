#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
╔══════════════════════════════════════════════════════════════════════════════════╗
║                                                                                  ║
║    ████████╗ █████╗ ████████╗███████╗██╗   ██╗    ██████╗  ██████╗ ████████╗   ║
║       ██╔══╝██╔══██╗╚══██╔══╝██╔════╝██║   ██║    ██╔══██╗██╔═══██╗╚══██╔══╝   ║
║       ██║   ███████║   ██║   ███████╗██║   ██║    ██████╔╝██║   ██║   ██║      ║
║       ██║   ██╔══██║   ██║   ╚════██║██║   ██║    ██╔══██╗██║   ██║   ██║      ║
║       ██║   ██║  ██║   ██║   ███████║╚██████╔╝    ██████╔╝╚██████╔╝   ██║      ║
║       ╚═╝   ╚═╝  ╚═╝   ╚═╝   ╚══════╝ ╚═════╝     ╚═════╝  ╚═════╝   ╚═╝      ║
║                                                                                  ║
║              🌟 ECONOMY & GAMING SYSTEM FOR TELEGRAM 🌟                          ║
║                  Inspired by Tatsu Discord Bot                                   ║
║                                                                                  ║
║  📦 Features:                                                                    ║
║     • 💬 ChatTokens — 1 токен за каждые 10 минут общения                        ║
║     • 🌾 Ферма — выращивай культуры и продавай                                  ║
║     • 🏪 Магазин — покупай баффы, титулы, кейсы                                 ║
║     • 🎁 Кейсы с предметами                                                     ║
║     • 👑 Титулы и ачивки                                                        ║
║     • ⚡ Баффы и усилители                                                       ║
║     • 🛠️  Полная админ-панель                                                   ║
║                                                                                  ║
║  ⚙️  Установка:  pip install python-telegram-bot aiosqlite                      ║
║  🔑 Токен:      Вставь BOT_TOKEN ниже                                            ║
║  🚀 Запуск:     python tatsu_bot.py                                              ║
║                                                                                  ║
╚══════════════════════════════════════════════════════════════════════════════════╝
"""

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  📦 ИМПОРТЫ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

import asyncio
import json
import logging
import os
import random
import time
from datetime import datetime, timedelta
from typing import Optional

import aiosqlite
from telegram import (
    Bot,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Update,
)
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  ⚙️  КОНФИГУРАЦИЯ БОТА
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

BOT_TOKEN = "8873462876:AAH_zWuWLSKOZrtcKm2OwGuduf0GMUmnFVg"   # ← Получить у @BotFather
ADMIN_IDS = [123456789]                  # ← Telegram ID администраторов
DATABASE_PATH = "tatsu_bot.db"

# Настройки экономики
CHAT_TOKEN_INTERVAL_MINUTES = 10         # Каждые N минут = 1 токен
DAILY_BONUS_TOKENS = 50                  # Ежедневный бонус
VOTE_BONUS_TOKENS = 20                   # Бонус за голосование
FARM_CHECK_INTERVAL_SECONDS = 60        # Как часто проверять ферму

# Логирование
logging.basicConfig(
    format="%(asctime)s │ %(levelname)s │ %(name)s │ %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("TatsuBot")

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🌾 ДАННЫЕ ФЕРМЫ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

FARM_CROPS = {
    "wheat": {
        "name": "🌾 Пшеница",
        "cost": 10,
        "sell_price": 25,
        "grow_time": 30,       # минут
        "description": "Обычная пшеница. Быстро растёт.",
    },
    "carrot": {
        "name": "🥕 Морковь",
        "cost": 20,
        "sell_price": 55,
        "grow_time": 60,
        "description": "Сладкая морковка. Ценится больше.",
    },
    "corn": {
        "name": "🌽 Кукуруза",
        "cost": 35,
        "sell_price": 100,
        "grow_time": 120,
        "description": "Золотая кукуруза. Долго зреет, но выгодно.",
    },
    "strawberry": {
        "name": "🍓 Клубника",
        "cost": 60,
        "sell_price": 180,
        "grow_time": 240,
        "description": "Редкая ягода. Очень прибыльная!",
    },
    "pumpkin": {
        "name": "🎃 Тыква",
        "cost": 100,
        "sell_price": 320,
        "grow_time": 480,
        "description": "Огромная тыква. Настоящее богатство.",
    },
    "golden_apple": {
        "name": "🍎 Золотое яблоко",
        "cost": 250,
        "sell_price": 850,
        "grow_time": 1440,     # 24 часа
        "description": "Легендарный фрукт. Требует терпения!",
    },
}

FARM_SLOTS_DEFAULT = 3          # Начальное кол-во слотов на ферме
FARM_SLOT_UPGRADE_COST = 200    # Цена за дополнительный слот

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  ⚡ БАФФЫ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

BUFFS_DATA = {
    "xp_boost_small": {
        "name": "⚡ Малый XP Буст",
        "description": "Удваивает получение токенов на 1 час",
        "price": 150,
        "duration_minutes": 60,
        "multiplier": 2.0,
        "type": "token_boost",
        "emoji": "⚡",
    },
    "xp_boost_large": {
        "name": "🔥 Большой XP Буст",
        "description": "Утраивает получение токенов на 3 часа",
        "price": 400,
        "duration_minutes": 180,
        "multiplier": 3.0,
        "type": "token_boost",
        "emoji": "🔥",
    },
    "farm_boost": {
        "name": "🌿 Фермерский Буст",
        "description": "Ускоряет рост культур в 2 раза на 2 часа",
        "price": 300,
        "duration_minutes": 120,
        "multiplier": 2.0,
        "type": "farm_boost",
        "emoji": "🌿",
    },
    "lucky_charm": {
        "name": "🍀 Талисман Удачи",
        "description": "Повышает шанс редких предметов из кейсов на 30 минут",
        "price": 500,
        "duration_minutes": 30,
        "multiplier": 1.5,
        "type": "luck_boost",
        "emoji": "🍀",
    },
    "daily_bonus_boost": {
        "name": "💰 Бонус Дня",
        "description": "Удваивает ежедневный бонус на 24 часа",
        "price": 250,
        "duration_minutes": 1440,
        "multiplier": 2.0,
        "type": "daily_boost",
        "emoji": "💰",
    },
}

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  👑 ТИТУЛЫ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

TITLES_DATA = {
    # Купленные титулы
    "novice": {
        "name": "🌱 Новичок",
        "description": "Только начинаю свой путь",
        "price": 0,
        "type": "free",
        "display": "[Новичок]",
    },
    "farmer": {
        "name": "🌾 Фермер",
        "description": "Мастер сельского хозяйства",
        "price": 300,
        "type": "shop",
        "display": "[Фермер]",
    },
    "merchant": {
        "name": "🏪 Торговец",
        "description": "Профессиональный торговец",
        "price": 500,
        "type": "shop",
        "display": "[Торговец]",
    },
    "warrior": {
        "name": "⚔️ Воин",
        "description": "Непобедимый боец",
        "price": 800,
        "type": "shop",
        "display": "[Воин]",
    },
    "wizard": {
        "name": "🧙 Волшебник",
        "description": "Мастер магических искусств",
        "price": 1200,
        "type": "shop",
        "display": "[Волшебник]",
    },
    "king": {
        "name": "👑 Король",
        "description": "Правитель всего",
        "price": 3000,
        "type": "shop",
        "display": "[Король]",
    },
    # Достижения
    "rich": {
        "name": "💎 Богач",
        "description": "Накопил 10,000 токенов",
        "price": 0,
        "type": "achievement",
        "requirement": {"type": "tokens", "amount": 10000},
        "display": "[Богач]",
    },
    "chatter": {
        "name": "💬 Болтун",
        "description": "Написал 1000 сообщений",
        "price": 0,
        "type": "achievement",
        "requirement": {"type": "messages", "amount": 1000},
        "display": "[Болтун]",
    },
    "legend": {
        "name": "🌟 Легенда",
        "description": "Секретный статус для избранных",
        "price": 0,
        "type": "admin_only",
        "display": "[ЛЕГЕНДА]",
    },
}

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🎁 КЕЙСЫ С ПРЕДМЕТАМИ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CASES_DATA = {
    "basic_case": {
        "name": "📦 Базовый Кейс",
        "description": "Обычный кейс с небольшими наградами",
        "price": 100,
        "emoji": "📦",
        "rewards": [
            {"type": "tokens",  "amount": 50,   "weight": 40, "display": "50 токенов"},
            {"type": "tokens",  "amount": 100,  "weight": 25, "display": "100 токенов"},
            {"type": "tokens",  "amount": 200,  "weight": 15, "display": "200 токенов"},
            {"type": "buff",    "id": "xp_boost_small", "weight": 12, "display": "⚡ Малый XP Буст"},
            {"type": "tokens",  "amount": 500,  "weight": 5,  "display": "500 токенов 🎉"},
            {"type": "title",   "id": "farmer", "weight": 3,  "display": "👑 Титул Фермер"},
        ],
    },
    "premium_case": {
        "name": "💎 Премиум Кейс",
        "description": "Богатый кейс с ценными наградами",
        "price": 400,
        "emoji": "💎",
        "rewards": [
            {"type": "tokens",  "amount": 200,  "weight": 30, "display": "200 токенов"},
            {"type": "tokens",  "amount": 500,  "weight": 25, "display": "500 токенов"},
            {"type": "buff",    "id": "farm_boost",  "weight": 15, "display": "🌿 Фермерский Буст"},
            {"type": "buff",    "id": "xp_boost_large", "weight": 12, "display": "🔥 Большой XP Буст"},
            {"type": "tokens",  "amount": 1000, "weight": 10, "display": "1000 токенов 🎉"},
            {"type": "title",   "id": "wizard",  "weight": 5,  "display": "🧙 Титул Волшебник"},
            {"type": "tokens",  "amount": 2000, "weight": 3,  "display": "2000 токенов 💫"},
        ],
    },
    "legendary_case": {
        "name": "🌟 Легендарный Кейс",
        "description": "Редчайший кейс. Внутри может быть всё что угодно!",
        "price": 1500,
        "emoji": "🌟",
        "rewards": [
            {"type": "tokens",  "amount": 500,  "weight": 20, "display": "500 токенов"},
            {"type": "buff",    "id": "lucky_charm", "weight": 20, "display": "🍀 Талисман Удачи"},
            {"type": "tokens",  "amount": 2000, "weight": 15, "display": "2000 токенов"},
            {"type": "buff",    "id": "xp_boost_large", "weight": 15, "display": "🔥 Большой XP Буст"},
            {"type": "title",   "id": "king",   "weight": 10, "display": "👑 Титул Король"},
            {"type": "tokens",  "amount": 5000, "weight": 10, "display": "5000 токенов 🎊"},
            {"type": "title",   "id": "legend", "weight": 5,  "display": "🌟 Легендарный Титул"},
            {"type": "tokens",  "amount": 10000, "weight": 5, "display": "ДЖЕКПОТ 10,000 💰"},
        ],
    },
    "farm_case": {
        "name": "🌾 Фермерский Кейс",
        "description": "Специальный кейс для фермеров",
        "price": 200,
        "emoji": "🌾",
        "rewards": [
            {"type": "tokens",    "amount": 100,  "weight": 30, "display": "100 токенов"},
            {"type": "farm_slot", "amount": 1,    "weight": 20, "display": "+1 Слот на ферме 🌱"},
            {"type": "buff",      "id": "farm_boost", "weight": 25, "display": "🌿 Фермерский Буст"},
            {"type": "tokens",    "amount": 300,  "weight": 15, "display": "300 токенов"},
            {"type": "farm_slot", "amount": 2,    "weight": 10, "display": "+2 Слота на ферме 🌱🌱"},
        ],
    },
}

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🗄️  БАЗА ДАННЫХ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class Database:
    """Управление базой данных SQLite."""

    def __init__(self, path: str):
        self.path = path

    async def init(self):
        """Создаёт все таблицы при первом запуске."""
        async with aiosqlite.connect(self.path) as db:

            # Пользователи
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id      INTEGER PRIMARY KEY,
                    username     TEXT,
                    tokens       INTEGER DEFAULT 0,
                    total_earned INTEGER DEFAULT 0,
                    messages     INTEGER DEFAULT 0,
                    last_message REAL    DEFAULT 0,
                    last_daily   REAL    DEFAULT 0,
                    active_title TEXT    DEFAULT 'novice',
                    farm_slots   INTEGER DEFAULT 3,
                    created_at   REAL    DEFAULT (unixepoch())
                )
            """)

            # Инвентарь (титулы, баффы и т.д.)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS inventory (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id    INTEGER,
                    item_type  TEXT,
                    item_id    TEXT,
                    quantity   INTEGER DEFAULT 1,
                    expires_at REAL    DEFAULT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(user_id)
                )
            """)

            # Ферма
            await db.execute("""
                CREATE TABLE IF NOT EXISTS farm (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id    INTEGER,
                    slot       INTEGER,
                    crop_id    TEXT,
                    planted_at REAL,
                    ready_at   REAL,
                    harvested  INTEGER DEFAULT 0,
                    FOREIGN KEY(user_id) REFERENCES users(user_id)
                )
            """)

            # Лог транзакций
            await db.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id    INTEGER,
                    amount     INTEGER,
                    reason     TEXT,
                    created_at REAL DEFAULT (unixepoch())
                )
            """)

            # Кастомные кейсы (добавляются администратором)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS custom_cases (
                    case_id     TEXT PRIMARY KEY,
                    name        TEXT,
                    description TEXT,
                    price       INTEGER,
                    emoji       TEXT,
                    rewards_json TEXT,
                    created_by  INTEGER,
                    created_at  REAL DEFAULT (unixepoch())
                )
            """)

            # Кастомные титулы (добавляются администратором)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS custom_titles (
                    title_id    TEXT PRIMARY KEY,
                    name        TEXT,
                    description TEXT,
                    price       INTEGER,
                    type        TEXT DEFAULT 'shop',
                    display     TEXT,
                    created_by  INTEGER,
                    created_at  REAL DEFAULT (unixepoch())
                )
            """)

            # Настройки бота
            await db.execute("""
                CREATE TABLE IF NOT EXISTS bot_settings (
                    key   TEXT PRIMARY KEY,
                    value TEXT
                )
            """)

            await db.commit()
        logger.info("✅ База данных инициализирована")

    # ── Пользователи ───────────────────────────────────────────────────────────

    async def get_user(self, user_id: int) -> Optional[dict]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM users WHERE user_id = ?", (user_id,)
            ) as cursor:
                row = await cursor.fetchone()
                return dict(row) if row else None

    async def create_user(self, user_id: int, username: str):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
                (user_id, username),
            )
            await db.commit()

    async def update_user(self, user_id: int, **kwargs):
        if not kwargs:
            return
        sets = ", ".join(f"{k} = ?" for k in kwargs)
        values = list(kwargs.values()) + [user_id]
        async with aiosqlite.connect(self.path) as db:
            await db.execute(f"UPDATE users SET {sets} WHERE user_id = ?", values)
            await db.commit()

    async def add_tokens(self, user_id: int, amount: int, reason: str = ""):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "UPDATE users SET tokens = tokens + ?, total_earned = total_earned + ? WHERE user_id = ?",
                (amount, max(0, amount), user_id),
            )
            if reason:
                await db.execute(
                    "INSERT INTO transactions (user_id, amount, reason) VALUES (?, ?, ?)",
                    (user_id, amount, reason),
                )
            await db.commit()

    async def get_leaderboard(self, limit: int = 10) -> list:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM users ORDER BY tokens DESC LIMIT ?", (limit,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [dict(r) for r in rows]

    # ── Инвентарь ──────────────────────────────────────────────────────────────

    async def add_to_inventory(
        self, user_id: int, item_type: str, item_id: str,
        quantity: int = 1, expires_at: Optional[float] = None
    ):
        async with aiosqlite.connect(self.path) as db:
            existing = await db.execute(
                "SELECT id, quantity FROM inventory WHERE user_id=? AND item_type=? AND item_id=? AND expires_at IS NULL",
                (user_id, item_type, item_id),
            )
            row = await existing.fetchone()
            if row and expires_at is None:
                await db.execute(
                    "UPDATE inventory SET quantity = quantity + ? WHERE id = ?",
                    (quantity, row[0]),
                )
            else:
                await db.execute(
                    "INSERT INTO inventory (user_id, item_type, item_id, quantity, expires_at) VALUES (?,?,?,?,?)",
                    (user_id, item_type, item_id, quantity, expires_at),
                )
            await db.commit()

    async def has_item(self, user_id: int, item_type: str, item_id: str) -> bool:
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT 1 FROM inventory WHERE user_id=? AND item_type=? AND item_id=? AND quantity > 0",
                (user_id, item_type, item_id),
            ) as cursor:
                return await cursor.fetchone() is not None

    async def get_inventory(self, user_id: int) -> list:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM inventory WHERE user_id=? AND quantity > 0",
                (user_id,),
            ) as cursor:
                rows = await cursor.fetchall()
                return [dict(r) for r in rows]

    async def get_active_buff(self, user_id: int, buff_type: str) -> Optional[dict]:
        """Возвращает активный бафф если он не истёк."""
        now = time.time()
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                """SELECT i.*, b.multiplier FROM inventory i
                   WHERE i.user_id=? AND i.item_type='buff'
                   AND i.expires_at > ? AND i.quantity > 0
                   ORDER BY i.expires_at DESC LIMIT 1""",
                (user_id, now),
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    row_dict = dict(row)
                    buff_info = BUFFS_DATA.get(row_dict["item_id"], {})
                    if buff_info.get("type") == buff_type:
                        return {**row_dict, **buff_info}
        return None

    # ── Ферма ──────────────────────────────────────────────────────────────────

    async def plant_crop(self, user_id: int, slot: int, crop_id: str) -> bool:
        now = time.time()
        crop = FARM_CROPS.get(crop_id)
        if not crop:
            return False
        grow_time = crop["grow_time"] * 60
        ready_at = now + grow_time
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                """INSERT OR REPLACE INTO farm
                   (user_id, slot, crop_id, planted_at, ready_at, harvested)
                   VALUES (?,?,?,?,?,0)""",
                (user_id, slot, crop_id, now, ready_at),
            )
            await db.commit()
        return True

    async def get_farm(self, user_id: int) -> list:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM farm WHERE user_id=? AND harvested=0 ORDER BY slot",
                (user_id,),
            ) as cursor:
                rows = await cursor.fetchall()
                return [dict(r) for r in rows]

    async def harvest_crop(self, user_id: int, slot: int) -> Optional[str]:
        now = time.time()
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT * FROM farm WHERE user_id=? AND slot=? AND harvested=0",
                (user_id, slot),
            ) as cursor:
                row = await cursor.fetchone()
            if not row:
                return None
            if now < row[5]:  # ready_at
                return "not_ready"
            await db.execute(
                "UPDATE farm SET harvested=1 WHERE user_id=? AND slot=?",
                (user_id, slot),
            )
            await db.commit()
            return row[3]  # crop_id

    # ── Кастомный контент ───────────────────────────────────────────────────────

    async def add_custom_case(self, case_id: str, name: str, description: str,
                               price: int, emoji: str, rewards: list, admin_id: int):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                """INSERT OR REPLACE INTO custom_cases
                   (case_id, name, description, price, emoji, rewards_json, created_by)
                   VALUES (?,?,?,?,?,?,?)""",
                (case_id, name, description, price, emoji, json.dumps(rewards), admin_id),
            )
            await db.commit()

    async def get_custom_cases(self) -> list:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM custom_cases") as cursor:
                rows = await cursor.fetchall()
                result = []
                for r in rows:
                    d = dict(r)
                    d["rewards"] = json.loads(d["rewards_json"])
                    result.append(d)
                return result

    async def add_custom_title(self, title_id: str, name: str, description: str,
                                price: int, display: str, admin_id: int):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                """INSERT OR REPLACE INTO custom_titles
                   (title_id, name, description, price, display, created_by)
                   VALUES (?,?,?,?,?,?)""",
                (title_id, name, description, price, display, admin_id),
            )
            await db.commit()

    async def get_custom_titles(self) -> list:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM custom_titles") as cursor:
                rows = await cursor.fetchall()
                return [dict(r) for r in rows]

    # ── Настройки ──────────────────────────────────────────────────────────────

    async def get_setting(self, key: str, default=None):
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(
                "SELECT value FROM bot_settings WHERE key=?", (key,)
            ) as cursor:
                row = await cursor.fetchone()
                return row[0] if row else default

    async def set_setting(self, key: str, value: str):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT OR REPLACE INTO bot_settings (key, value) VALUES (?,?)",
                (key, value),
            )
            await db.commit()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🛠️  ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

db = Database(DATABASE_PATH)


def get_all_cases() -> dict:
    """Объединяет встроенные и кастомные кейсы (кастомные загружаются отдельно)."""
    return CASES_DATA.copy()


def get_all_titles() -> dict:
    """Объединяет встроенные и кастомные титулы."""
    return TITLES_DATA.copy()


def weighted_choice(rewards: list) -> dict:
    """Выбирает награду из кейса по весу (вероятности)."""
    total = sum(r["weight"] for r in rewards)
    roll = random.uniform(0, total)
    current = 0
    for reward in rewards:
        current += reward["weight"]
        if roll <= current:
            return reward
    return rewards[-1]


def format_time_left(seconds: float) -> str:
    """Красиво форматирует оставшееся время."""
    if seconds <= 0:
        return "Готово! ✅"
    minutes = int(seconds // 60)
    hours = minutes // 60
    minutes = minutes % 60
    if hours > 0:
        return f"{hours}ч {minutes}мин"
    return f"{minutes}мин"


def progress_bar(current: float, maximum: float, length: int = 10) -> str:
    """Возвращает строку прогресс-бара."""
    filled = int((current / maximum) * length) if maximum > 0 else 0
    filled = min(filled, length)
    bar = "█" * filled + "░" * (length - filled)
    return f"[{bar}]"


async def ensure_user(user_id: int, username: str):
    """Создаёт пользователя если его нет."""
    await db.create_user(user_id, username or f"User{user_id}")


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


def admin_only(func):
    """Декоратор — только для администраторов."""
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not is_admin(user_id):
            await update.message.reply_text(
                "🚫 <b>Доступ запрещён!</b>\n"
                "Эта команда только для администраторов.",
                parse_mode="HTML",
            )
            return
        return await func(update, context)
    wrapper.__name__ = func.__name__
    return wrapper


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  💬 ОБРАБОТЧИК СООБЩЕНИЙ (начисление токенов)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Каждые 10 минут общения = +1 токен."""
    if not update.message or not update.effective_user:
        return

    user = update.effective_user
    await ensure_user(user.id, user.username or user.first_name)

    user_data = await db.get_user(user.id)
    if not user_data:
        return

    now = time.time()
    last_message = user_data.get("last_message", 0)
    interval_seconds = CHAT_TOKEN_INTERVAL_MINUTES * 60

    # Обновляем счётчик сообщений
    await db.update_user(
        user.id,
        messages=user_data["messages"] + 1,
        last_message=now,
    )

    # Даём токен раз в N минут
    if now - last_message >= interval_seconds:
        # Проверяем бафф на токены
        buff = await db.get_active_buff(user.id, "token_boost")
        multiplier = buff["multiplier"] if buff else 1.0
        tokens_to_add = int(1 * multiplier)

        await db.add_tokens(user.id, tokens_to_add, reason="chat_activity")
        logger.info(f"💬 +{tokens_to_add} токенов → {user.username} (ID: {user.id})")

    # Проверяем ачивки
    await check_achievements(user.id)


async def check_achievements(user_id: int):
    """Выдаёт достижения если условия выполнены."""
    user = await db.get_user(user_id)
    if not user:
        return

    for title_id, title in TITLES_DATA.items():
        if title.get("type") != "achievement":
            continue
        req = title.get("requirement", {})
        already_has = await db.has_item(user_id, "title", title_id)
        if already_has:
            continue

        if req.get("type") == "tokens" and user["total_earned"] >= req["amount"]:
            await db.add_to_inventory(user_id, "title", title_id)
            logger.info(f"🏆 Ачивка {title_id} выдана пользователю {user_id}")
        elif req.get("type") == "messages" and user["messages"] >= req["amount"]:
            await db.add_to_inventory(user_id, "title", title_id)
            logger.info(f"🏆 Ачивка {title_id} выдана пользователю {user_id}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  📊 /profile — Профиль
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def cmd_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await ensure_user(user.id, user.username or user.first_name)
    data = await db.get_user(user.id)
    if not data:
        return

    active_title_id = data.get("active_title", "novice")
    all_titles = get_all_titles()
    custom_titles = {t["title_id"]: t for t in await db.get_custom_titles()}
    all_titles.update(custom_titles)

    title_info = all_titles.get(active_title_id, TITLES_DATA["novice"])
    display = title_info.get("display", "[?]")

    # Ранг в топе
    lb = await db.get_leaderboard(100)
    rank = next((i + 1 for i, u in enumerate(lb) if u["user_id"] == user.id), "?")

    # Считаем уровень
    level = max(1, data["total_earned"] // 100)
    xp_for_next = level * 100
    xp_current = data["total_earned"] % 100

    # Активные баффы
    inv = await db.get_inventory(user.id)
    now = time.time()
    active_buffs = [
        i for i in inv
        if i["item_type"] == "buff" and i.get("expires_at") and i["expires_at"] > now
    ]

    buffs_text = ""
    for b in active_buffs[:3]:
        buff_info = BUFFS_DATA.get(b["item_id"], {})
        t_left = format_time_left(b["expires_at"] - now)
        buffs_text += f"\n  {buff_info.get('emoji','⚡')} {buff_info.get('name','Бафф')} — {t_left}"

    text = (
        f"╔══════════════════════════╗\n"
        f"║  👤 <b>ПРОФИЛЬ ИГРОКА</b>        ║\n"
        f"╚══════════════════════════╝\n\n"
        f"🧑 <b>{user.first_name}</b>  {display}\n"
        f"📊 Ранг в сервере: <b>#{rank}</b>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💎 <b>Токены:</b> {data['tokens']:,}\n"
        f"📈 <b>Всего заработано:</b> {data['total_earned']:,}\n"
        f"💬 <b>Сообщений:</b> {data['messages']:,}\n"
        f"🏅 <b>Уровень:</b> {level}  {progress_bar(xp_current, xp_for_next)}\n"
        f"🌾 <b>Слоты фермы:</b> {data['farm_slots']}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
    )

    if buffs_text:
        text += f"⚡ <b>Активные баффы:</b>{buffs_text}\n"

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🌾 Ферма", callback_data="farm_menu"),
            InlineKeyboardButton("🎒 Инвентарь", callback_data="inventory"),
        ],
        [
            InlineKeyboardButton("🏪 Магазин", callback_data="shop_menu"),
            InlineKeyboardButton("🏆 Топ", callback_data="leaderboard"),
        ],
    ])

    await update.message.reply_text(text, parse_mode="HTML", reply_markup=keyboard)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🎁 /daily — Ежедневный бонус
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def cmd_daily(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await ensure_user(user.id, user.username or user.first_name)
    data = await db.get_user(user.id)

    now = time.time()
    last_daily = data.get("last_daily", 0)
    cooldown = 86400  # 24 часа

    if now - last_daily < cooldown:
        remaining = cooldown - (now - last_daily)
        hours = int(remaining // 3600)
        minutes = int((remaining % 3600) // 60)
        await update.message.reply_text(
            f"⏳ <b>Ежедневный бонус уже получен!</b>\n\n"
            f"Следующий через: <b>{hours}ч {minutes}мин</b>\n\n"
            f"💡 Возвращайся завтра!",
            parse_mode="HTML",
        )
        return

    # Проверяем бафф на ежедневный бонус
    buff = await db.get_active_buff(user.id, "daily_boost")
    multiplier = buff["multiplier"] if buff else 1.0
    bonus = int(DAILY_BONUS_TOKENS * multiplier)

    await db.add_tokens(user.id, bonus, reason="daily_bonus")
    await db.update_user(user.id, last_daily=now)

    streak_text = "🔥 Отличный старт!" if multiplier == 1.0 else f"🍀 Бафф x{multiplier:.1f} активен!"

    await update.message.reply_text(
        f"🎁 <b>ЕЖЕДНЕВНЫЙ БОНУС!</b>\n\n"
        f"{'━' * 25}\n"
        f"💰 Получено: <b>+{bonus} токенов</b>\n"
        f"{streak_text}\n"
        f"{'━' * 25}\n\n"
        f"💎 Баланс: <b>{data['tokens'] + bonus:,}</b> токенов",
        parse_mode="HTML",
    )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🏪 МАГАЗИН
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def cmd_shop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🎁 Кейсы", callback_data="shop_cases"),
            InlineKeyboardButton("⚡ Баффы", callback_data="shop_buffs"),
        ],
        [
            InlineKeyboardButton("👑 Титулы", callback_data="shop_titles"),
            InlineKeyboardButton("🌱 Ферма", callback_data="shop_farm"),
        ],
        [InlineKeyboardButton("❌ Закрыть", callback_data="close")],
    ])

    text = (
        "🏪 <b>МАГАЗИН</b>\n\n"
        "Выбери категорию товара:\n\n"
        "🎁 <b>Кейсы</b> — испытай удачу!\n"
        "⚡ <b>Баффы</b> — усилители и бонусы\n"
        "👑 <b>Титулы</b> — особые звания\n"
        "🌱 <b>Ферма</b> — улучши свою ферму"
    )

    msg = update.message or update.callback_query.message
    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode="HTML", reply_markup=keyboard)
    else:
        await msg.reply_text(text, parse_mode="HTML", reply_markup=keyboard)


async def shop_cases_menu(query, user_id: int):
    """Меню кейсов в магазине."""
    all_cases = get_all_cases()
    custom = {c["case_id"]: c for c in await db.get_custom_cases()}
    all_cases.update(custom)

    data = await db.get_user(user_id)
    balance = data["tokens"] if data else 0

    text = f"🎁 <b>КЕЙСЫ</b>  │  💎 Баланс: <b>{balance:,}</b>\n{'━' * 30}\n\n"
    buttons = []

    for case_id, case in all_cases.items():
        affordable = "✅" if balance >= case["price"] else "🔒"
        text += (
            f"{case['emoji']} <b>{case['name']}</b>  {affordable}\n"
            f"   {case['description']}\n"
            f"   💰 Цена: <b>{case['price']:,}</b> токенов\n\n"
        )
        buttons.append([InlineKeyboardButton(
            f"{case['emoji']} {case['name']} — {case['price']} т.",
            callback_data=f"buy_case:{case_id}",
        )])

    buttons.append([InlineKeyboardButton("⬅️ Назад", callback_data="shop_menu")])
    await query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(buttons))


async def shop_buffs_menu(query, user_id: int):
    """Меню баффов."""
    data = await db.get_user(user_id)
    balance = data["tokens"] if data else 0

    text = f"⚡ <b>БАФФЫ</b>  │  💎 Баланс: <b>{balance:,}</b>\n{'━' * 30}\n\n"
    buttons = []

    for buff_id, buff in BUFFS_DATA.items():
        affordable = "✅" if balance >= buff["price"] else "🔒"
        dur = buff["duration_minutes"]
        hours = dur // 60
        mins = dur % 60
        dur_str = f"{hours}ч {mins}мин" if hours else f"{mins}мин"
        text += (
            f"{buff['emoji']} <b>{buff['name']}</b>  {affordable}\n"
            f"   {buff['description']}\n"
            f"   💰 {buff['price']:,} т.  │  ⏱ {dur_str}  │  x{buff['multiplier']}\n\n"
        )
        buttons.append([InlineKeyboardButton(
            f"{buff['emoji']} {buff['name']} — {buff['price']} т.",
            callback_data=f"buy_buff:{buff_id}",
        )])

    buttons.append([InlineKeyboardButton("⬅️ Назад", callback_data="shop_menu")])
    await query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(buttons))


async def shop_titles_menu(query, user_id: int):
    """Меню титулов."""
    data = await db.get_user(user_id)
    balance = data["tokens"] if data else 0

    all_titles = get_all_titles()
    custom = {t["title_id"]: t for t in await db.get_custom_titles()}
    all_titles.update(custom)

    text = f"👑 <b>ТИТУЛЫ</b>  │  💎 Баланс: <b>{balance:,}</b>\n{'━' * 30}\n\n"
    buttons = []

    for title_id, title in all_titles.items():
        if title.get("type") not in ("shop",):
            continue
        owned = await db.has_item(user_id, "title", title_id)
        status = "✅ Есть" if owned else ("✅ Доступно" if balance >= title["price"] else "🔒")
        text += (
            f"{title['name']}  [{title['display']}]  {status}\n"
            f"   {title['description']}\n"
            f"   💰 {title['price']:,} токенов\n\n"
        )
        if not owned:
            buttons.append([InlineKeyboardButton(
                f"{title['name']} — {title['price']} т.",
                callback_data=f"buy_title:{title_id}",
            )])

    buttons.append([InlineKeyboardButton("⬅️ Назад", callback_data="shop_menu")])
    await query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(buttons))


async def shop_farm_menu(query, user_id: int):
    """Меню улучшений фермы."""
    data = await db.get_user(user_id)
    balance = data["tokens"] if data else 0
    slots = data["farm_slots"] if data else FARM_SLOTS_DEFAULT
    cost = FARM_SLOT_UPGRADE_COST * slots

    text = (
        f"🌾 <b>УЛУЧШЕНИЯ ФЕРМЫ</b>  │  💎 {balance:,}\n{'━' * 30}\n\n"
        f"🌱 <b>Текущие слоты:</b> {slots}\n"
        f"➕ <b>+1 Слот:</b> {cost:,} токенов\n\n"
        f"Чем больше слотов — тем больше культур одновременно!"
    )
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(f"➕ Купить слот ({cost:,} т.)", callback_data="buy_farm_slot")],
        [InlineKeyboardButton("⬅️ Назад", callback_data="shop_menu")],
    ])
    await query.edit_message_text(text, parse_mode="HTML", reply_markup=keyboard)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🌾 ФЕРМА
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def cmd_farm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await ensure_user(user.id, user.username or user.first_name)
    await show_farm(update.message, user.id)


async def show_farm(message, user_id: int):
    data = await db.get_user(user_id)
    farm_slots = data["farm_slots"]
    farm_data = await db.get_farm(user_id)

    # Создаём карту слотов
    slot_map = {f["slot"]: f for f in farm_data}
    now = time.time()

    text = "🌾 <b>МОЯ ФЕРМА</b>\n" + "━" * 25 + "\n\n"
    buttons = []

    for slot in range(1, farm_slots + 1):
        slot_info = slot_map.get(slot)
        if slot_info:
            crop = FARM_CROPS.get(slot_info["crop_id"], {})
            time_left = slot_info["ready_at"] - now
            if time_left <= 0:
                status = "✅ Готово к сбору!"
                btn_label = f"🌾 Слот {slot}: {crop.get('name','?')} ✅"
                btn_cb = f"harvest:{slot}"
            else:
                status = f"⏳ {format_time_left(time_left)}"
                btn_label = f"🌱 Слот {slot}: {crop.get('name','?')} {format_time_left(time_left)}"
                btn_cb = f"farm_slot_info:{slot}"
            text += f"  Слот {slot}: {crop.get('name','?')}  {status}\n"
        else:
            text += f"  Слот {slot}: 🟫 Пустой\n"
            btn_label = f"🟫 Слот {slot}: Посадить"
            btn_cb = f"plant_menu:{slot}"

        row_btn = InlineKeyboardButton(btn_label, callback_data=btn_cb)
        buttons.append([row_btn])

    buttons.append([InlineKeyboardButton("🔄 Обновить", callback_data="farm_menu")])
    buttons.append([InlineKeyboardButton("🏪 Магазин семян", callback_data="shop_farm_seeds")])

    await message.reply_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(buttons))


async def show_plant_menu(query, slot: int, user_id: int):
    """Показывает меню выбора культуры для посадки."""
    data = await db.get_user(user_id)
    balance = data["tokens"] if data else 0

    text = (
        f"🌱 <b>ПОСАДИТЬ В СЛОТ {slot}</b>\n"
        f"{'━' * 25}\n\n"
        f"💎 Баланс: <b>{balance:,}</b> токенов\n\n"
        f"Выбери что посадить:\n"
    )
    buttons = []

    for crop_id, crop in FARM_CROPS.items():
        affordable = "✅" if balance >= crop["cost"] else "🔒"
        hours = crop["grow_time"] // 60
        mins = crop["grow_time"] % 60
        time_str = f"{hours}ч {mins}мин" if hours else f"{mins}мин"
        text += (
            f"\n{crop['name']}  {affordable}\n"
            f"  💰 {crop['cost']} т.  │  ⏱ {time_str}  │  📦 +{crop['sell_price']} т.\n"
        )
        if balance >= crop["cost"]:
            buttons.append([InlineKeyboardButton(
                f"{crop['name']} ({crop['cost']} т.)",
                callback_data=f"plant:{slot}:{crop_id}",
            )])

    buttons.append([InlineKeyboardButton("⬅️ Назад", callback_data="farm_menu")])
    await query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(buttons))


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🎁 ОТКРЫТИЕ КЕЙСОВ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def open_case(query, user_id: int, case_id: str):
    """Открывает кейс и выдаёт награду."""
    all_cases = get_all_cases()
    custom = {c["case_id"]: c for c in await db.get_custom_cases()}
    all_cases.update(custom)

    case = all_cases.get(case_id)
    if not case:
        await query.answer("❌ Кейс не найден!", show_alert=True)
        return

    data = await db.get_user(user_id)
    if not data or data["tokens"] < case["price"]:
        await query.answer(f"❌ Недостаточно токенов! Нужно {case['price']} т.", show_alert=True)
        return

    # Списываем токены
    await db.add_tokens(user_id, -case["price"], reason=f"case_{case_id}")

    # Выбираем награду
    rewards = case.get("rewards", [])
    if not rewards:
        await query.answer("❌ Кейс пуст!", show_alert=True)
        return

    # Проверяем бафф на удачу
    luck_buff = await db.get_active_buff(user_id, "luck_boost")
    if luck_buff:
        # Смещаем веса в пользу редких предметов
        for r in rewards:
            if r["weight"] <= 10:
                r["weight"] = int(r["weight"] * luck_buff["multiplier"])

    reward = weighted_choice(rewards)

    # Выдаём награду
    reward_text = ""
    if reward["type"] == "tokens":
        await db.add_tokens(user_id, reward["amount"], reason=f"case_reward_{case_id}")
        reward_text = f"💰 <b>{reward['amount']:,} токенов!</b>"
    elif reward["type"] == "buff":
        buff_info = BUFFS_DATA.get(reward["id"], {})
        expires_at = time.time() + buff_info.get("duration_minutes", 60) * 60
        await db.add_to_inventory(user_id, "buff", reward["id"], expires_at=expires_at)
        reward_text = f"⚡ <b>{buff_info.get('name', 'Бафф')}!</b>"
    elif reward["type"] == "title":
        already = await db.has_item(user_id, "title", reward["id"])
        if not already:
            await db.add_to_inventory(user_id, "title", reward["id"])
        title_info = get_all_titles().get(reward["id"], {})
        reward_text = f"👑 <b>Титул: {title_info.get('name', reward['id'])}!</b>"
    elif reward["type"] == "farm_slot":
        new_data = await db.get_user(user_id)
        await db.update_user(user_id, farm_slots=new_data["farm_slots"] + reward["amount"])
        reward_text = f"🌾 <b>+{reward['amount']} слот(а) на ферме!</b>"

    new_data = await db.get_user(user_id)
    rarity_star = "⭐" if reward.get("weight", 10) > 20 else ("💫" if reward.get("weight", 10) > 10 else "🌟")

    text = (
        f"{case['emoji']} <b>КЕЙС ОТКРЫТ!</b> {case['emoji']}\n"
        f"{'━' * 25}\n\n"
        f"🎰 <i>Барабаны крутятся...</i>\n\n"
        f"{rarity_star} Выпало: {reward_text}\n\n"
        f"{'━' * 25}\n"
        f"💎 Баланс: <b>{new_data['tokens']:,}</b> токенов"
    )

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(f"🔄 Ещё раз ({case['price']} т.)", callback_data=f"buy_case:{case_id}"),
            InlineKeyboardButton("🏪 Магазин", callback_data="shop_cases"),
        ],
    ])

    await query.edit_message_text(text, parse_mode="HTML", reply_markup=keyboard)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🎒 ИНВЕНТАРЬ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def cmd_inventory(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await ensure_user(user.id, user.username or user.first_name)

    inv = await db.get_inventory(user.id)
    now = time.time()

    titles_list = [i for i in inv if i["item_type"] == "title"]
    buffs_list = [i for i in inv if i["item_type"] == "buff" and (not i.get("expires_at") or i["expires_at"] > now)]

    all_titles = get_all_titles()
    custom_titles = {t["title_id"]: t for t in await db.get_custom_titles()}
    all_titles.update(custom_titles)

    text = "🎒 <b>МОЙ ИНВЕНТАРЬ</b>\n" + "━" * 25 + "\n\n"

    text += f"👑 <b>Титулы ({len(titles_list)}):</b>\n"
    if titles_list:
        for item in titles_list:
            t = all_titles.get(item["item_id"], {"name": item["item_id"], "display": f"[{item['item_id']}]"})
            text += f"  • {t.get('name','?')}  {t.get('display','')}\n"
    else:
        text += "  Нет титулов\n"

    text += f"\n⚡ <b>Активные баффы ({len(buffs_list)}):</b>\n"
    if buffs_list:
        for item in buffs_list:
            b = BUFFS_DATA.get(item["item_id"], {"name": item["item_id"], "emoji": "⚡"})
            t_left = ""
            if item.get("expires_at"):
                t_left = f" — {format_time_left(item['expires_at'] - now)}"
            text += f"  {b.get('emoji','⚡')} {b.get('name','?')}{t_left}\n"
    else:
        text += "  Нет активных баффов\n"

    # Кнопки смены титула
    buttons = []
    if titles_list:
        buttons.append([InlineKeyboardButton("👑 Сменить титул", callback_data="change_title_menu")])
    buttons.append([InlineKeyboardButton("🔙 Назад", callback_data="close")])

    msg = update.message or update.callback_query.message
    func = msg.reply_text if update.message else update.callback_query.edit_message_text
    await func(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(buttons))


async def show_title_select(query, user_id: int):
    """Позволяет выбрать активный титул."""
    inv = await db.get_inventory(user_id)
    titles_owned = [i for i in inv if i["item_type"] == "title"]

    all_titles = get_all_titles()
    custom = {t["title_id"]: t for t in await db.get_custom_titles()}
    all_titles.update(custom)

    text = "👑 <b>ВЫБОР ТИТУЛА</b>\n\nВыбери активный титул:\n"
    buttons = []

    for item in titles_owned:
        t = all_titles.get(item["item_id"], {"name": item["item_id"], "display": "?"})
        buttons.append([InlineKeyboardButton(
            f"{t.get('name','?')} {t.get('display','')}",
            callback_data=f"set_title:{item['item_id']}",
        )])

    buttons.append([InlineKeyboardButton("⬅️ Назад", callback_data="inventory")])
    await query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(buttons))


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🏆 ЛИДЕРБОРД
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def cmd_top(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lb = await db.get_leaderboard(10)
    medals = ["🥇", "🥈", "🥉"] + ["🔹"] * 7

    text = "🏆 <b>ТОП ИГРОКОВ</b>\n" + "━" * 25 + "\n\n"
    for i, user in enumerate(lb):
        name = user.get("username") or f"User{user['user_id']}"
        text += f"{medals[i]} <b>{name}</b>  —  {user['tokens']:,} токенов\n"

    msg = update.message or update.callback_query.message
    func = msg.reply_text if update.message else update.callback_query.edit_message_text
    await func(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 Закрыть", callback_data="close")]
    ]))


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🛠️  ADMIN КОМАНДЫ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@admin_only
async def cmd_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Главное меню администратора."""
    text = (
        "🛠️ <b>ПАНЕЛЬ АДМИНИСТРАТОРА</b>\n"
        "━" * 30 + "\n\n"
        "Доступные команды:\n\n"
        "💰 <b>Токены:</b>\n"
        "  /give &lt;user_id&gt; &lt;amount&gt; — выдать токены\n"
        "  /take &lt;user_id&gt; &lt;amount&gt; — забрать токены\n\n"
        "👑 <b>Титулы:</b>\n"
        "  /addtitle &lt;id&gt; &lt;name&gt; &lt;price&gt; &lt;display&gt; — добавить титул\n"
        "  /givetitle &lt;user_id&gt; &lt;title_id&gt; — выдать титул\n\n"
        "🎁 <b>Кейсы:</b>\n"
        "  /addcase — интерактивное добавление кейса\n\n"
        "📊 <b>Статистика:</b>\n"
        "  /stats — общая статистика бота\n"
        "  /userinfo &lt;user_id&gt; — инфо о пользователе\n\n"
        "⚙️ <b>Настройки:</b>\n"
        "  /setinterval &lt;minutes&gt; — интервал начисления токенов\n"
        "  /setdaily &lt;amount&gt; — размер ежедневного бонуса\n"
        "  /announce &lt;text&gt; — объявление в чат\n"
        "  /reset &lt;user_id&gt; — сбросить профиль пользователя\n"
    )
    await update.message.reply_text(text, parse_mode="HTML")


@admin_only
async def cmd_give(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/give <user_id> <amount>"""
    args = context.args
    if len(args) < 2:
        await update.message.reply_text("❌ Использование: /give <user_id> <amount>")
        return
    try:
        target_id = int(args[0])
        amount = int(args[1])
    except ValueError:
        await update.message.reply_text("❌ Неверные аргументы")
        return

    target = await db.get_user(target_id)
    if not target:
        await update.message.reply_text("❌ Пользователь не найден")
        return

    await db.add_tokens(target_id, amount, reason=f"admin_give:{update.effective_user.id}")
    await update.message.reply_text(
        f"✅ Выдано <b>{amount:,}</b> токенов пользователю <b>{target.get('username', target_id)}</b>",
        parse_mode="HTML",
    )


@admin_only
async def cmd_take(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/take <user_id> <amount>"""
    args = context.args
    if len(args) < 2:
        await update.message.reply_text("❌ Использование: /take <user_id> <amount>")
        return
    try:
        target_id = int(args[0])
        amount = int(args[1])
    except ValueError:
        await update.message.reply_text("❌ Неверные аргументы")
        return

    target = await db.get_user(target_id)
    if not target:
        await update.message.reply_text("❌ Пользователь не найден")
        return

    await db.add_tokens(target_id, -amount, reason=f"admin_take:{update.effective_user.id}")
    await update.message.reply_text(
        f"✅ Списано <b>{amount:,}</b> токенов у пользователя <b>{target.get('username', target_id)}</b>",
        parse_mode="HTML",
    )


@admin_only
async def cmd_givetitle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/givetitle <user_id> <title_id>"""
    args = context.args
    if len(args) < 2:
        await update.message.reply_text("❌ Использование: /givetitle <user_id> <title_id>")
        return
    try:
        target_id = int(args[0])
    except ValueError:
        await update.message.reply_text("❌ Неверный user_id")
        return

    title_id = args[1]
    all_titles = get_all_titles()
    custom = {t["title_id"]: t for t in await db.get_custom_titles()}
    all_titles.update(custom)

    if title_id not in all_titles:
        await update.message.reply_text(f"❌ Титул '{title_id}' не найден\nДоступные: {', '.join(all_titles.keys())}")
        return

    await db.add_to_inventory(target_id, "title", title_id)
    title = all_titles[title_id]
    await update.message.reply_text(
        f"✅ Титул <b>{title['name']}</b> выдан пользователю <b>{target_id}</b>",
        parse_mode="HTML",
    )


@admin_only
async def cmd_addtitle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/addtitle <id> <цена> <display> <name>"""
    args = context.args
    if len(args) < 4:
        await update.message.reply_text(
            "❌ Использование: /addtitle <id> <цена> <[display]> <Название>\n"
            "Пример: /addtitle vip 1000 [VIP] ✨ VIP Пользователь"
        )
        return
    title_id = args[0]
    try:
        price = int(args[1])
    except ValueError:
        await update.message.reply_text("❌ Неверная цена")
        return
    display = args[2]
    name = " ".join(args[3:])

    await db.add_custom_title(
        title_id=title_id,
        name=name,
        description=f"Кастомный титул {name}",
        price=price,
        display=display,
        admin_id=update.effective_user.id,
    )
    await update.message.reply_text(
        f"✅ Титул <b>{name}</b> добавлен!\n"
        f"ID: <code>{title_id}</code>  │  Цена: {price}  │  Дисплей: {display}",
        parse_mode="HTML",
    )


@admin_only
async def cmd_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Общая статистика бота."""
    async with aiosqlite.connect(DATABASE_PATH) as conn:
        total_users = (await (await conn.execute("SELECT COUNT(*) FROM users")).fetchone())[0]
        total_tokens = (await (await conn.execute("SELECT SUM(tokens) FROM users")).fetchone())[0] or 0
        total_messages = (await (await conn.execute("SELECT SUM(messages) FROM users")).fetchone())[0] or 0
        total_cases = (await (await conn.execute("SELECT COUNT(*) FROM custom_cases")).fetchone())[0]
        total_titles = (await (await conn.execute("SELECT COUNT(*) FROM custom_titles")).fetchone())[0]

    text = (
        "📊 <b>СТАТИСТИКА БОТА</b>\n"
        "━" * 25 + "\n\n"
        f"👥 Пользователей: <b>{total_users}</b>\n"
        f"💰 Токенов в обороте: <b>{total_tokens:,}</b>\n"
        f"💬 Всего сообщений: <b>{total_messages:,}</b>\n"
        f"🎁 Кастомных кейсов: <b>{total_cases}</b>\n"
        f"👑 Кастомных титулов: <b>{total_titles}</b>\n"
    )
    await update.message.reply_text(text, parse_mode="HTML")


@admin_only
async def cmd_userinfo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/userinfo <user_id>"""
    args = context.args
    if not args:
        await update.message.reply_text("❌ Использование: /userinfo <user_id>")
        return
    try:
        target_id = int(args[0])
    except ValueError:
        await update.message.reply_text("❌ Неверный user_id")
        return

    data = await db.get_user(target_id)
    if not data:
        await update.message.reply_text("❌ Пользователь не найден")
        return

    inv = await db.get_inventory(target_id)
    titles = [i["item_id"] for i in inv if i["item_type"] == "title"]
    buffs = [i["item_id"] for i in inv if i["item_type"] == "buff"]

    text = (
        f"👤 <b>ИНФОРМАЦИЯ О ПОЛЬЗОВАТЕЛЕ</b>\n"
        f"━" * 30 + "\n\n"
        f"🆔 ID: <code>{target_id}</code>\n"
        f"📛 Username: @{data.get('username', 'нет')}\n"
        f"💰 Токены: <b>{data['tokens']:,}</b>\n"
        f"📈 Всего заработано: <b>{data['total_earned']:,}</b>\n"
        f"💬 Сообщений: <b>{data['messages']:,}</b>\n"
        f"🌾 Слоты фермы: <b>{data['farm_slots']}</b>\n"
        f"👑 Активный титул: <b>{data['active_title']}</b>\n"
        f"🏅 Титулов в инвентаре: <b>{len(titles)}</b>\n"
        f"⚡ Баффов: <b>{len(buffs)}</b>\n"
        f"📅 Создан: {datetime.fromtimestamp(data.get('created_at', 0)).strftime('%d.%m.%Y')}\n"
    )
    await update.message.reply_text(text, parse_mode="HTML")


@admin_only
async def cmd_setinterval(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/setinterval <minutes>"""
    global CHAT_TOKEN_INTERVAL_MINUTES
    args = context.args
    if not args:
        await update.message.reply_text(f"⏱ Текущий интервал: {CHAT_TOKEN_INTERVAL_MINUTES} минут\nИспользование: /setinterval <минуты>")
        return
    try:
        minutes = int(args[0])
        if minutes < 1:
            raise ValueError
    except ValueError:
        await update.message.reply_text("❌ Минимальный интервал: 1 минута")
        return
    CHAT_TOKEN_INTERVAL_MINUTES = minutes
    await db.set_setting("chat_token_interval", str(minutes))
    await update.message.reply_text(f"✅ Интервал обновлён: <b>1 токен каждые {minutes} минут</b>", parse_mode="HTML")


@admin_only
async def cmd_setdaily(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/setdaily <amount>"""
    global DAILY_BONUS_TOKENS
    args = context.args
    if not args:
        await update.message.reply_text(f"🎁 Текущий дневной бонус: {DAILY_BONUS_TOKENS} токенов\nИспользование: /setdaily <кол-во>")
        return
    try:
        amount = int(args[0])
    except ValueError:
        await update.message.reply_text("❌ Неверное значение")
        return
    DAILY_BONUS_TOKENS = amount
    await db.set_setting("daily_bonus", str(amount))
    await update.message.reply_text(f"✅ Ежедневный бонус обновлён: <b>{amount} токенов</b>", parse_mode="HTML")


@admin_only
async def cmd_reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/reset <user_id>"""
    args = context.args
    if not args:
        await update.message.reply_text("❌ Использование: /reset <user_id>")
        return
    try:
        target_id = int(args[0])
    except ValueError:
        await update.message.reply_text("❌ Неверный user_id")
        return

    async with aiosqlite.connect(DATABASE_PATH) as conn:
        await conn.execute("DELETE FROM users WHERE user_id=?", (target_id,))
        await conn.execute("DELETE FROM inventory WHERE user_id=?", (target_id,))
        await conn.execute("DELETE FROM farm WHERE user_id=?", (target_id,))
        await conn.commit()

    await update.message.reply_text(f"✅ Профиль пользователя <code>{target_id}</code> сброшен", parse_mode="HTML")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🔘 CALLBACK ОБРАБОТЧИКИ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = query.from_user
    await ensure_user(user.id, user.username or user.first_name)
    data = query.data

    # ── Общее ──────────────────────────────────────────────────────────────────
    if data == "close":
        await query.message.delete()
        return

    # ── Профиль ────────────────────────────────────────────────────────────────
    elif data == "leaderboard":
        await cmd_top(update, context)

    elif data == "inventory":
        await cmd_inventory(update, context)

    elif data == "change_title_menu":
        await show_title_select(query, user.id)

    elif data.startswith("set_title:"):
        title_id = data.split(":")[1]
        await db.update_user(user.id, active_title=title_id)
        all_titles = get_all_titles()
        custom = {t["title_id"]: t for t in await db.get_custom_titles()}
        all_titles.update(custom)
        t = all_titles.get(title_id, {"name": title_id})
        await query.edit_message_text(
            f"✅ Титул <b>{t.get('name','?')}</b> установлен как активный!",
            parse_mode="HTML",
        )

    # ── Магазин ────────────────────────────────────────────────────────────────
    elif data == "shop_menu":
        await cmd_shop(update, context)

    elif data == "shop_cases":
        await shop_cases_menu(query, user.id)

    elif data == "shop_buffs":
        await shop_buffs_menu(query, user.id)

    elif data == "shop_titles":
        await shop_titles_menu(query, user.id)

    elif data == "shop_farm":
        await shop_farm_menu(query, user.id)

    elif data.startswith("buy_case:"):
        case_id = data.split(":")[1]
        await open_case(query, user.id, case_id)

    elif data.startswith("buy_buff:"):
        buff_id = data.split(":")[1]
        buff = BUFFS_DATA.get(buff_id)
        if not buff:
            await query.answer("❌ Бафф не найден!", show_alert=True)
            return
        user_data = await db.get_user(user.id)
        if user_data["tokens"] < buff["price"]:
            await query.answer(f"❌ Нужно {buff['price']} токенов!", show_alert=True)
            return
        await db.add_tokens(user.id, -buff["price"], reason=f"buy_buff:{buff_id}")
        expires_at = time.time() + buff["duration_minutes"] * 60
        await db.add_to_inventory(user.id, "buff", buff_id, expires_at=expires_at)
        await query.answer(f"✅ {buff['name']} куплен!", show_alert=True)
        await shop_buffs_menu(query, user.id)

    elif data.startswith("buy_title:"):
        title_id = data.split(":")[1]
        all_titles = get_all_titles()
        custom = {t["title_id"]: t for t in await db.get_custom_titles()}
        all_titles.update(custom)
        title = all_titles.get(title_id)
        if not title:
            await query.answer("❌ Титул не найден!", show_alert=True)
            return
        user_data = await db.get_user(user.id)
        if user_data["tokens"] < title["price"]:
            await query.answer(f"❌ Нужно {title['price']} токенов!", show_alert=True)
            return
        already = await db.has_item(user.id, "title", title_id)
        if already:
            await query.answer("✅ Этот титул уже у тебя есть!", show_alert=True)
            return
        await db.add_tokens(user.id, -title["price"], reason=f"buy_title:{title_id}")
        await db.add_to_inventory(user.id, "title", title_id)
        await query.answer(f"✅ Титул {title['name']} куплен!", show_alert=True)
        await shop_titles_menu(query, user.id)

    elif data == "buy_farm_slot":
        user_data = await db.get_user(user.id)
        cost = FARM_SLOT_UPGRADE_COST * user_data["farm_slots"]
        if user_data["tokens"] < cost:
            await query.answer(f"❌ Нужно {cost} токенов!", show_alert=True)
            return
        await db.add_tokens(user.id, -cost, reason="buy_farm_slot")
        await db.update_user(user.id, farm_slots=user_data["farm_slots"] + 1)
        await query.answer(f"✅ +1 слот на ферме куплен!", show_alert=True)
        await shop_farm_menu(query, user.id)

    # ── Ферма ──────────────────────────────────────────────────────────────────
    elif data == "farm_menu":
        user_data = await db.get_user(user.id)
        farm = await db.get_farm(user.id)
        slot_map = {f["slot"]: f for f in farm}
        now = time.time()
        farm_slots = user_data["farm_slots"]

        text = "🌾 <b>МОЯ ФЕРМА</b>\n" + "━" * 25 + "\n\n"
        buttons = []

        for slot in range(1, farm_slots + 1):
            slot_info = slot_map.get(slot)
            if slot_info:
                crop = FARM_CROPS.get(slot_info["crop_id"], {})
                time_left = slot_info["ready_at"] - now
                if time_left <= 0:
                    status = "✅ ГОТОВО!"
                    btn_label = f"🌾 Слот {slot}: {crop.get('name','?')} ✅"
                    btn_cb = f"harvest:{slot}"
                else:
                    status = f"⏳ {format_time_left(time_left)}"
                    btn_label = f"🌱 Слот {slot}: {crop.get('name','?')} ({format_time_left(time_left)})"
                    btn_cb = f"farm_slot_info:{slot}"
                text += f"  Слот {slot}: {crop.get('name','?')}  {status}\n"
            else:
                text += f"  Слот {slot}: 🟫 Пустой\n"
                btn_label = f"🟫 Слот {slot}: Посадить"
                btn_cb = f"plant_menu:{slot}"
            buttons.append([InlineKeyboardButton(btn_label, callback_data=btn_cb)])

        buttons.append([InlineKeyboardButton("🔄 Обновить", callback_data="farm_menu")])
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(buttons))

    elif data.startswith("plant_menu:"):
        slot = int(data.split(":")[1])
        await show_plant_menu(query, slot, user.id)

    elif data.startswith("plant:"):
        _, slot, crop_id = data.split(":")
        slot = int(slot)
        crop = FARM_CROPS.get(crop_id)
        if not crop:
            return
        user_data = await db.get_user(user.id)
        if user_data["tokens"] < crop["cost"]:
            await query.answer(f"❌ Нужно {crop['cost']} токенов!", show_alert=True)
            return
        await db.add_tokens(user.id, -crop["cost"], reason=f"plant:{crop_id}")
        await db.plant_crop(user.id, slot, crop_id)
        hours = crop["grow_time"] // 60
        mins = crop["grow_time"] % 60
        dur_str = f"{hours}ч {mins}мин" if hours else f"{mins}мин"
        await query.answer(f"✅ {crop['name']} посажена! Готова через {dur_str}", show_alert=True)
        # Обновляем меню фермы
        context.user_data["_"] = None
        await query.data.__class__
        from telegram import Update as TU
        fake_data = "farm_menu"
        query.data = fake_data
        await callback_handler(update, context)

    elif data.startswith("harvest:"):
        slot = int(data.split(":")[1])
        result = await db.harvest_crop(user.id, slot)
        if result == "not_ready":
            await query.answer("⏳ Ещё не созрело!", show_alert=True)
            return
        if result is None:
            await query.answer("❌ Слот пустой!", show_alert=True)
            return
        crop = FARM_CROPS.get(result, {})
        sell = crop.get("sell_price", 0)

        # Проверяем бафф фермы
        buff = await db.get_active_buff(user.id, "farm_boost")
        if buff:
            sell = int(sell * buff["multiplier"])

        await db.add_tokens(user.id, sell, reason=f"harvest:{result}")
        await query.answer(f"✅ {crop.get('name','?')} собрана! +{sell} токенов!", show_alert=True)
        query.data = "farm_menu"
        await callback_handler(update, context)

    elif data.startswith("farm_slot_info:"):
        slot = int(data.split(":")[1])
        farm = await db.get_farm(user.id)
        slot_info = next((f for f in farm if f["slot"] == slot), None)
        if slot_info:
            crop = FARM_CROPS.get(slot_info["crop_id"], {})
            t_left = format_time_left(slot_info["ready_at"] - time.time())
            await query.answer(f"{crop.get('name','?')} — {t_left}", show_alert=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🚀 /start — Приветствие
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await ensure_user(user.id, user.username or user.first_name)
    data = await db.get_user(user.id)

    text = (
        f"╔══════════════════════════════╗\n"
        f"║  🌟 ДОБРО ПОЖАЛОВАТЬ! 🌟       ║\n"
        f"╚══════════════════════════════╝\n\n"
        f"Привет, <b>{user.first_name}</b>!\n\n"
        f"Я — экономический бот с системой\n"
        f"как у <b>Tatsu</b> в Discord!\n\n"
        f"💎 Твой баланс: <b>{data['tokens']:,}</b> токенов\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📜 <b>Команды:</b>\n"
        f"/profile — профиль\n"
        f"/daily — ежедневный бонус\n"
        f"/farm — ферма\n"
        f"/shop — магазин\n"
        f"/inventory — инвентарь\n"
        f"/top — лидерборд\n"
        f"/help — справка\n\n"
        f"💡 Каждые <b>{CHAT_TOKEN_INTERVAL_MINUTES} минут</b> общения = <b>1 токен</b>!"
    )

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("👤 Профиль", callback_data="profile_menu"),
            InlineKeyboardButton("🎁 Ежедневно", callback_data="daily_menu"),
        ],
        [
            InlineKeyboardButton("🌾 Ферма", callback_data="farm_menu"),
            InlineKeyboardButton("🏪 Магазин", callback_data="shop_menu"),
        ],
        [InlineKeyboardButton("🏆 Топ игроков", callback_data="leaderboard")],
    ])

    await update.message.reply_text(text, parse_mode="HTML", reply_markup=keyboard)


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "📖 <b>СПРАВКА</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "💬 <b>Как зарабатывать токены:</b>\n"
        f"  • Пиши сообщения (+1 токен/{CHAT_TOKEN_INTERVAL_MINUTES} мин)\n"
        f"  • /daily — ежедневный бонус\n"
        f"  • 🌾 Выращивай урожай на ферме\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🏪 <b>Магазин:</b>\n"
        "  • Покупай баффы для усиления\n"
        "  • Открывай кейсы с наградами\n"
        "  • Получай титулы и звания\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🌾 <b>Ферма:</b>\n"
        "  • Сажай культуры за токены\n"
        "  • Продавай урожай дороже\n"
        "  • Покупай доп. слоты\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🎁 <b>Кейсы:</b>\n"
        "  • Разные типы с разными шансами\n"
        "  • Можно выиграть токены, баффы, титулы\n"
        "  • Бафф 🍀 повышает удачу!\n"
    )
    await update.message.reply_text(text, parse_mode="HTML")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  🚀 ЗАПУСК БОТА
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def post_init(application: Application):
    """Инициализация при запуске."""
    await db.init()

    # Загружаем настройки из БД
    global CHAT_TOKEN_INTERVAL_MINUTES, DAILY_BONUS_TOKENS
    interval = await db.get_setting("chat_token_interval")
    if interval:
        CHAT_TOKEN_INTERVAL_MINUTES = int(interval)
    daily = await db.get_setting("daily_bonus")
    if daily:
        DAILY_BONUS_TOKENS = int(daily)

    logger.info("🤖 Бот запущен и готов к работе!")
    logger.info(f"⚙️  Интервал токенов: {CHAT_TOKEN_INTERVAL_MINUTES} мин")
    logger.info(f"🎁 Ежедневный бонус: {DAILY_BONUS_TOKENS} токенов")
    logger.info(f"👑 Администраторы: {ADMIN_IDS}")


def main():
    print("""
╔══════════════════════════════════════════════════╗
║         🤖 TATSU BOT — ЗАПУСК СИСТЕМЫ 🤖         ║
╚══════════════════════════════════════════════════╝
    """)

    if BOT_TOKEN == "ВСТАВЬ_СВОЙ_ТОКЕН_СЮДА":
        print("❌ ОШИБКА: Вставь токен бота в переменную BOT_TOKEN!")
        print("   Получи токен у @BotFather в Telegram")
        return

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    # Команды пользователя
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("profile", cmd_profile))
    app.add_handler(CommandHandler("daily", cmd_daily))
    app.add_handler(CommandHandler("farm", cmd_farm))
    app.add_handler(CommandHandler("shop", cmd_shop))
    app.add_handler(CommandHandler("inventory", cmd_inventory))
    app.add_handler(CommandHandler("top", cmd_top))

    # Команды администратора
    app.add_handler(CommandHandler("admin", cmd_admin))
    app.add_handler(CommandHandler("give", cmd_give))
    app.add_handler(CommandHandler("take", cmd_take))
    app.add_handler(CommandHandler("givetitle", cmd_givetitle))
    app.add_handler(CommandHandler("addtitle", cmd_addtitle))
    app.add_handler(CommandHandler("stats", cmd_stats))
    app.add_handler(CommandHandler("userinfo", cmd_userinfo))
    app.add_handler(CommandHandler("setinterval", cmd_setinterval))
    app.add_handler(CommandHandler("setdaily", cmd_setdaily))
    app.add_handler(CommandHandler("reset", cmd_reset))

    # Callback кнопки
    app.add_handler(CallbackQueryHandler(callback_handler))

    # Обычные сообщения (начисление токенов)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))

    print("✅ Все обработчики зарегистрированы")
    print("🚀 Бот запущен! Нажми Ctrl+C для остановки\n")

    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
