import logging
import smtplib
from email.message import EmailMessage

from app.core.config import Settings

logger = logging.getLogger("app.email")


class EmailService:
    def __init__(self, settings: Settings):
        self._settings = settings

    def send_contact_notifications(
        self,
        *,
        user_name: str,
        user_email: str,
        user_phone: str,
        comment: str,
        auto_reply: str,
        inquiry_type: str,
        sentiment: str,
    ) -> bool:
        if not self._settings.email_enabled:
            logger.info("Email sending skipped because EMAIL_ENABLED=false")
            return True

        owner_message = EmailMessage()
        owner_message["Subject"] = "Новое обращение с сайта"
        owner_message["From"] = self._settings.email_from
        owner_message["To"] = self._settings.site_owner_email
        owner_message.set_content(
            "\n".join(
                [
                    "Получено новое обращение.",
                    f"Имя: {user_name}",
                    f"Email: {user_email}",
                    f"Телефон: {user_phone}",
                    f"Тип запроса: {inquiry_type}",
                    f"Тональность: {sentiment}",
                    "",
                    "Комментарий:",
                    comment,
                ]
            )
        )

        user_message = EmailMessage()
        user_message["Subject"] = "Копия вашего обращения"
        user_message["From"] = self._settings.email_from
        user_message["To"] = user_email
        user_message.set_content(auto_reply)

        try:
            with smtplib.SMTP(
                self._settings.smtp_host,
                self._settings.smtp_port,
                timeout=20,
            ) as smtp_client:
                if self._settings.smtp_use_tls:
                    smtp_client.starttls()
                if self._settings.smtp_username:
                    smtp_client.login(
                        self._settings.smtp_username,
                        self._settings.smtp_password,
                    )
                smtp_client.send_message(owner_message)
                smtp_client.send_message(user_message)
            return True
        except (OSError, smtplib.SMTPException) as exc:
            logger.exception("SMTP sending failed: %s", exc)
            return False
