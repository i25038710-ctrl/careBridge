"""Telegram channel for CareBridge AI using verified contact-based roles."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from telegram import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove, Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from carebridge.database import HospitalDatabase
from carebridge.gemini import GeminiResponder
from carebridge.service import CareBridgeService
from carebridge.workflow import ChatWorkflow


ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
database = HospitalDatabase(ROOT / "carebridge.db")
service = CareBridgeService(GeminiResponder())
workflow = ChatWorkflow(database, service)


def admin_ids() -> set[int]:
    values = os.getenv("TELEGRAM_ADMIN_IDS", "")
    return {int(value.strip()) for value in values.split(",") if value.strip().isdigit()}


def contact_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [[KeyboardButton("Share my phone number", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    message = update.effective_message
    if not user or not message:
        return
    profile = database.telegram_user(user.id)
    if profile:
        await message.reply_text(
            f"Welcome back, {profile['user_alias']}. You are signed in as {profile['role_type']}. "
            "Describe your appointment or support request in ordinary language.",
            reply_markup=ReplyKeyboardRemove(),
        )
        return
    await message.reply_text(
        "Welcome to CareBridge AI. Share your own Telegram phone contact to continue. "
        "A number in the approved doctor registry is assigned the doctor role; all others are patients. "
        "Do not send medical details or emergency requests here.",
        reply_markup=contact_keyboard(),
    )


async def receive_contact(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    message = update.effective_message
    contact = message.contact if message else None
    if not user or not message or not contact:
        return
    if contact.user_id != user.id:
        await message.reply_text("For security, use the button to share your own Telegram contact.")
        return
    display_name = " ".join(value for value in (user.first_name, user.last_name) if value).strip()
    try:
        profile = database.upsert_telegram_user(user.id, contact.phone_number, display_name)
    except ValueError as exc:
        await message.reply_text(str(exc), reply_markup=contact_keyboard())
        return
    context.user_data.pop("pending", None)
    await message.reply_text(
        f"Registration complete. You are signed in as {profile['role_type']}: {profile['user_alias']}. "
        "You can now ask for appointment scheduling or support using natural language.",
        reply_markup=ReplyKeyboardRemove(),
    )


async def whoami(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    message = update.effective_message
    if not user or not message:
        return
    profile = database.telegram_user(user.id)
    if not profile:
        await message.reply_text("You are not registered. Use /start and share your contact.")
        return
    await message.reply_text(f"Role: {profile['role_type']}\nAlias: {profile['user_alias']}")


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    message = update.effective_message
    if user and message:
        await message.reply_text(f"Your Telegram administrator ID is: {user.id}")


async def register_doctor(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    message = update.effective_message
    if not user or not message:
        return
    if user.id not in admin_ids():
        await message.reply_text("This command is restricted to configured CareBridge administrators.")
        return
    if len(context.args) < 2:
        await message.reply_text("Usage: /register_doctor +60123456789 Dr Name")
        return
    phone, name = context.args[0], " ".join(context.args[1:])
    try:
        normalized = database.register_doctor(phone, name)
    except ValueError as exc:
        await message.reply_text(str(exc))
        return
    await message.reply_text(f"Doctor registered: {name} ({normalized[-4:].rjust(len(normalized), '*')})")


async def unregister_doctor(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    message = update.effective_message
    if not user or not message:
        return
    if user.id not in admin_ids():
        await message.reply_text("This command is restricted to configured CareBridge administrators.")
        return
    if len(context.args) != 1:
        await message.reply_text("Usage: /unregister_doctor +60123456789")
        return
    try:
        removed = database.deactivate_doctor(context.args[0])
    except ValueError as exc:
        await message.reply_text(str(exc))
        return
    await message.reply_text("Doctor access removed." if removed else "Active doctor number not found.")


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    message = update.effective_message
    if not user or not message or not message.text:
        return
    profile = database.telegram_user(user.id)
    if not profile:
        await message.reply_text("Use /start and share your own contact before using CareBridge.", reply_markup=contact_keyboard())
        return
    conversation_id = f"telegram-{user.id}"
    try:
        result = workflow.handle(
            message.text,
            profile["role_type"],
            profile["user_alias"],
            conversation_id,
            context.user_data.get("pending"),
        )
        context.user_data["pending"] = result["pending"]
        await message.reply_text(result["answer"])
    except ValueError as exc:
        await message.reply_text(f"I could not complete that action: {exc}")


def build_application() -> Application:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not configured in .env.")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CommandHandler("whoami", whoami))
    app.add_handler(CommandHandler("register_doctor", register_doctor))
    app.add_handler(CommandHandler("unregister_doctor", unregister_doctor))
    app.add_handler(MessageHandler(filters.CONTACT, receive_contact))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    return app


if __name__ == "__main__":
    build_application().run_polling(allowed_updates=Update.ALL_TYPES)
