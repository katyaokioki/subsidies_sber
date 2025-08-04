import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from ssl import create_default_context
import mimetypes
from email.mime.base import MIMEBase
from email import encoders
import os
import time
import pandas as pd
from func import good_subsidies

def send_mail_via_mailru(sender_email, app_password, recipient_email, subject, html_body, file_path=None):
    # Создаем сообщение multipart/mixed, чтобы тело и вложения были в одном письме
    msg = MIMEMultipart('mixed')
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = subject

    # Создаем альтернативный блок для html (и можно текст, если надо)
    alternative_part = MIMEMultipart('alternative')
    msg.attach(alternative_part)

    # HTML часть
    html_part = MIMEText(html_body, 'html', 'utf-8')
    alternative_part.attach(html_part)

    # Прикрепляем файл, если есть
    if file_path is not None:
        if not os.path.isfile(file_path):
            print(f"Ошибка: файл '{file_path}' не найден")
        else:
            ctype, encoding = mimetypes.guess_type(file_path)
            if ctype is None or encoding is not None:
                ctype = 'application/octet-stream'
            maintype, subtype = ctype.split('/', 1)

            with open(file_path, 'rb') as f:
                mime = MIMEBase(maintype, subtype)
                mime.set_payload(f.read())
            encoders.encode_base64(mime)

            filename = os.path.basename(file_path)
            mime.add_header('Content-Disposition', 'attachment', filename=filename)
            msg.attach(mime)
            print(f"Файл '{file_path}' прикреплен")

    # Отправляем письмо
    smtp_server = 'smtp.mail.ru'
    try:
        server = smtplib.SMTP_SSL(smtp_server, context=create_default_context())
        server.login(sender_email, app_password)
        server.sendmail(sender_email, recipient_email, msg.as_string())
        server.quit()
        print(f"Письмо '{subject}' успешно отправлено на {recipient_email}")
    except Exception as e:
        print(f"Ошибка при отправке письма: {smtp_server}, {e}")

def send_mail_to_multiple_recipients(sender_email, app_password, recipient_emails, subject, html_body, file_path=None):
    """
    Отправляет письмо нескольким получателям
    
    Args:
        sender_email (str): Email отправителя
        app_password (str): Пароль приложения
        recipient_emails (list): Список email адресов получателей
        subject (str): Тема письма
        html_body (str): HTML содержимое письма
        file_path (str, optional): Путь к файлу для вложения
    """
    if not recipient_emails:
        print("Ошибка: список получателей пуст")
        return
    
    # Создаем сообщение multipart/mixed
    msg = MIMEMultipart('mixed')
    msg['From'] = sender_email
    msg['To'] = ', '.join(recipient_emails)  # Все получатели в поле To
    msg['Subject'] = subject

    # Создаем альтернативный блок для html
    alternative_part = MIMEMultipart('alternative')
    msg.attach(alternative_part)

    # HTML часть
    html_part = MIMEText(html_body, 'html', 'utf-8')
    alternative_part.attach(html_part)

    # Прикрепляем файл, если есть
    if file_path is not None:
        if not os.path.isfile(file_path):
            print(f"Ошибка: файл '{file_path}' не найден")
        else:
            ctype, encoding = mimetypes.guess_type(file_path)
            if ctype is None or encoding is not None:
                ctype = 'application/octet-stream'
            maintype, subtype = ctype.split('/', 1)

            with open(file_path, 'rb') as f:
                mime = MIMEBase(maintype, subtype)
                mime.set_payload(f.read())
            encoders.encode_base64(mime)

            filename = os.path.basename(file_path)
            mime.add_header('Content-Disposition', 'attachment', filename=filename)
            msg.attach(mime)
            print(f"Файл '{file_path}' прикреплен")

    # Отправляем письмо
    smtp_server = 'smtp.mail.ru'
    try:
        server = smtplib.SMTP_SSL(smtp_server, context=create_default_context())
        server.login(sender_email, app_password)
        server.sendmail(sender_email, recipient_emails, msg.as_string())
        server.quit()
        print(f"Письмо '{subject}' успешно отправлено на {len(recipient_emails)} получателей: {', '.join(recipient_emails)}")
    except Exception as e:
        print(f"Ошибка при отправке письма: {smtp_server}, {e}")

# Использование:
# sender = "samcon_7249@mail.ru"
# app_password = "fz4NtE2P7RMQ3vSOd8jQ"
# recipient = "viatkina.kati@yandex.ru"
# subject = "Тема письма"
# db = pd.read_excel("db.xlsx").head(5)

# html_content = statistic(db)
# file_path = "subsidies/22-174-62687-2-0005"
# send_mail_via_mailru(sender, app_password, recipient, subject, html_content, file_path=file_path)
# # send_mail_via_mailru(sender, app_password, recipient, subject, html_content)

def main_send_email(db, value, recipients=None):
    """
    Отправляет письмо с информацией о субсидии
    
    Args:
        db: База данных с субсидиями
        value: Значение для поиска субсидии
        recipients (list, optional): Список email адресов получателей. 
                                   Если None, используется список по умолчанию
    """
    sender = "samcon_7249@mail.ru"
    app_password = "fz4NtE2P7RMQ3vSOd8jQ"
    
    # Если получатели не указаны, используем список по умолчанию
    if recipients is None:
        recipients = ["viatkina.kati@yandex.ru"]
    
    subject = "Субсидия с телеграмма"
    # html_content_statistic  = statistic(db)
    # send_mail_via_mailru(sender, app_password, recipient, subject, html_content_statistic, file_path=None)

    html_content = good_subsidies(db, value)
    file_path = f"subsidies/{value}" + ".pdf"
    
    # Если получатель один, используем старую функцию
    if len(recipients) == 1:
        send_mail_via_mailru(sender, app_password, recipients[0], subject, html_content, file_path)
    else:
        # Если получателей несколько, используем новую функцию
        send_mail_to_multiple_recipients(sender, app_password, recipients, subject, html_content, file_path)

    # send_mail_via_mailru(sender, app_password, recipient, subject, html_content_good_subsidies, file_path=file_path)

# Примеры использования:
# df = pd.read_excel("Реестр отборов_classified.xlsx")
# cl = pd.read_excel("parsed_subsidies_data.xlsx")
# db = pd.read_excel("db.xlsx")

# Отправка одному получателю (как раньше)
# main_send_email(db, value)

# Отправка нескольким получателям
# recipients_list = ["viatkina.kati@yandex.ru", "another@example.com", "third@example.com"]
# main_send_email(db, value, recipients=recipients_list)