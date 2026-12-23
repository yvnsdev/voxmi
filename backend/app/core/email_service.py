"""
Servicio de envío de emails para VoxMi ABM
Soporta SMTP real y modo mock para desarrollo
"""

import os
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

logger = logging.getLogger(__name__)

# Configuración desde variables de entorno
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
SMTP_FROM = os.getenv("SMTP_FROM", "noreply@voxmi.com")


def send_email(to: str, subject: str, body_html: str) -> bool:
    """
    Envía un email usando SMTP o modo mock si no está configurado.
    
    Args:
        to: Dirección de correo del destinatario
        subject: Asunto del email
        body_html: Cuerpo del email en formato HTML
        
    Returns:
        True si se envió correctamente (o en modo mock), False si hubo error
    """
    if not SMTP_HOST:
        # Modo mock: solo loguear
        logger.info(f"[MOCK] Email a {to}: {subject}")
        logger.debug(f"[MOCK] Cuerpo: {body_html[:200]}...")
        return True
    
    try:
        # Crear mensaje
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = SMTP_FROM
        msg["To"] = to
        
        # Adjuntar cuerpo HTML
        part = MIMEText(body_html, "html")
        msg.attach(part)
        
        # Enviar
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(SMTP_FROM, to, msg.as_string())
        
        logger.info(f"Email enviado a {to}: {subject}")
        return True
        
    except Exception as e:
        logger.error(f"Error enviando email a {to}: {e}")
        return False


def send_micropulso_email(to: str, trabajador_hash: str, micropulso_id: str, url_base: str = None) -> bool:
    """
    Envía email de invitación a responder micropulso.
    
    Args:
        to: Email del trabajador
        trabajador_hash: Hash del trabajador para autenticación
        micropulso_id: ID del micropulso
        url_base: Base URL para el enlace (opcional, usa variable de entorno)
        
    Returns:
        True si se envió correctamente
    """
    if not url_base:
        url_base = os.getenv("APP_URL", "http://localhost:8000")
    
    link = f"{url_base}/micropulsos/responder/{micropulso_id}/{trabajador_hash}"
    
    body_html = f"""
    <html>
    <body>
        <h2>Invitación a responder micropulso</h2>
        <p>Has sido invitado a responder un micropulso.</p>
        <p>Haz clic en el siguiente enlace para responder:</p>
        <p><a href="{link}">{link}</a></p>
        <p>Este enlace es personal e intransferible.</p>
        <hr>
        <p>VoxMi ABM - Sistema de monitoreo laboral</p>
    </body>
    </html>
    """
    
    return send_email(to, "Invitación a responder micropulso", body_html)