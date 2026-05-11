import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from app.core.config import settings


def enviar_email(destinatario: str, assunto: str, corpo_html: str) -> bool:
    """
    Envia um e-mail transacional via SMTP.

    ATENÇÃO: Esta função envia — não decide quando ou por quê enviar.
    A decisão pertence a services/.

    Retorna True se enviado com sucesso, False caso contrário.
    """
    if not settings.SMTP_HOST or not settings.SMTP_USER:
        # SMTP não configurado — log em desenvolvimento
        print(f"[EMAIL] Para: {destinatario} | Assunto: {assunto}")
        print(f"[EMAIL] Corpo (preview):\n{corpo_html[:200]}")
        return True

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = assunto
        msg["From"] = settings.EMAILS_FROM
        msg["To"] = destinatario
        msg.attach(MIMEText(corpo_html, "html", "utf-8"))

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as servidor:
            servidor.starttls()
            servidor.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            servidor.sendmail(settings.EMAILS_FROM, destinatario, msg.as_string())
        return True
    except Exception as e:
        print(f"[EMAIL ERROR] {e}")
        return False

