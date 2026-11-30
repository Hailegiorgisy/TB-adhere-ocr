import datetime
from typing import Any, Dict
from gateways.base import SMSGateway


class TelegramBotDispatcher:
    """Zero-cost Telegram Bot dispatcher (dry-run when TELEGRAM_BOT_TOKEN is unset)."""

    def __init__(self, bot_token: str = ""):
        self.bot_token = bot_token

    def send_message(self, chat_id: str, message: str) -> Dict[str, Any]:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        print(f"[DRY-RUN TELEGRAM] -> chat_id={chat_id} | Body: '{message}'")
        return {
            "success": True,
            "provider": "TELEGRAM_BOT",
            "timestamp": now,
            "target": chat_id,
        }


class IVRVoiceDispatcher:
    """Automated IVR voice callback dispatcher (stub for Ethio Telecom SIP / Africa's Talking Voice)."""

    def trigger_call(self, to_phone: str, language: str, prompt_text: str) -> Dict[str, Any]:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        print(f"[DRY-RUN IVR CALL ({language})] -> {to_phone} | Prompt: '{prompt_text}'")
        return {
            "success": True,
            "provider": "IVR_VOICE",
            "timestamp": now,
            "target": to_phone,
        }


class MultiChannelRouter:
    """Routes patient reminders and HEW escalations across IVR, SMS/USSD, and Telegram."""

    def __init__(self, sms_gateway: SMSGateway, ivr: IVRVoiceDispatcher, telegram: TelegramBotDispatcher):
        self.sms_gateway = sms_gateway
        self.ivr = ivr
        self.telegram = telegram

    def send_escalation(self, target_phone: str, telegram_chat_id: str, message: str) -> Dict[str, Any]:
        if telegram_chat_id:
            res = self.telegram.send_message(telegram_chat_id, message)
            return {**res, "channel": "TELEGRAM"}
        res = self.sms_gateway.send_sms(target_phone, message)
        return {**res, "channel": "SMS_USSD", "target": target_phone}
