import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from ssl import create_default_context
import mimetypes
from email.mime.base import MIMEBase
from email import encoders
import os
import time
from good_subsidies import statistic, good_subsidies
import pandas as pd
from email.utils import formataddr

def send_mail_via_mailru(sender_email, app_password, recipient_email, subject, html_body, file_path=None):
    # Создаем сообщение multipart/mixed, чтобы тело и вложения были в одном письме
    msg = MIMEMultipart('mixed')
    msg['From'] = formataddr(("Помощник по субсидиям", sender_email))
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



# Использование:
sender = "samcon_7249@mail.ru"
app_password = "fz4NtE2P7RMQ3vSOd8jQ"
recipient = "viatkina.kati@yandex.ru"
subject = "Тема письма"
db = pd.read_excel("db.xlsx").head(5)

html_content = statistic(db)
file_path = "subsidies/22-174-62687-2-0005"
# send_mail_via_mailru(sender, app_password, recipient, subject, html_content, file_path=file_path)
# # send_mail_via_mailru(sender, app_password, recipient, subject, html_content)
def main_send_email(db, recipients=None):
    sender = "samcon_7249@mail.ru"
    app_password = "fz4NtE2P7RMQ3vSOd8jQ"
    
    # Список получателей по умолчанию
    if recipients is None:
        recipients = [
            # "viatkina.kati@yandex.ru",
            "segfedoseev2@sberbank.ru"
            # "osokina.d.m@sberbank.ru",
            # "kalmashkov@sberbank.ru"
        ]
    
    subject_statistic = "Отчет о субсидиях"
    html_content_statistic = statistic(db)
    
    # Отправляем статистику всем получателям
    for recipient in recipients:
        send_mail_via_mailru(sender, app_password, recipient, subject_statistic, html_content_statistic, file_path=None)
    
    subject_statistic_good = "Подходящие субсидии"
    db_good = db[db['prediction_code'] == 1]
    
    for value in db_good['Шифр отбора']:
        html_content = good_subsidies(db, value)
        file_path = f"subsidies/{value}.pdf"
        
        # Отправляем каждую субсидию всем получателям
        for recipient in recipients:
            send_mail_via_mailru(sender, app_password, recipient, subject_statistic_good, html_content, file_path)

    # send_mail_via_mailru(sender, app_password, recipient, subject, html_content_good_subsidies, file_path=file_path)
# df = pd.read_excel("Реестр отборов_classified.xlsx")
# cl = pd.read_excel("parsed_subsidies_data.xlsx")
# db = pd.read_excel("db.xlsx")
# main_send_email(db)

def send_subsidy_to_recipient(db, shifr_id, recipient_email):
    """Отправляет конкретную субсидию одному получателю"""
    sender = "samcon_7249@mail.ru"
    app_password = "fz4NtE2P7RMQ3vSOd8jQ"
    subject = f"Субсидия {shifr_id}"
    
    html_content = good_subsidies(db, shifr_id)
    file_path = f"subsidies/{shifr_id}.pdf"
    
    send_mail_via_mailru(sender, app_password, recipient_email, subject, html_content, file_path)
    print(f"Субсидия {shifr_id} отправлена на {recipient_email}")

def send_statistics_to_recipients(db, recipients):
    """Отправляет статистику всем получателям"""
    sender = "samcon_7249@mail.ru"
    app_password = "fz4NtE2P7RMQ3vSOd8jQ"
    subject = "Отчет о субсидиях"
    html_content = statistic(db)
    
    for recipient in recipients:
        send_mail_via_mailru(sender, app_password, recipient, subject, html_content, file_path=None)
        print(f"Статистика отправлена на {recipient}")

# Использование:
# recipients = ["viatkina.kati@yandex.ru", "example@mail.ru"]
# send_statistics_to_recipients(db, recipients)
# send_subsidy_to_recipient(db, "22-0540-62294-1-0023", "viatkina.kati@yandex.ru")