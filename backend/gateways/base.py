from abc import ABC, abstractmethod


class SMSGateway(ABC):
    """Abstract SMS Gateway Interface."""

    @abstractmethod
    def send_sms(self, to_phone: str, message: str) -> dict:
        """Dispatches an SMS notification to the recipient."""
        pass
