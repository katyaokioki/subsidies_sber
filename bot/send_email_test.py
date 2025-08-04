import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from ssl import create_default_context
from func import good_subsidies_tg
from email.utils import formataddr

def send_mail_via_mailru(sender_email, app_password, recipient_email, subject, html_body):
    msg = MIMEMultipart('alternative')
    msg['From'] = formataddr(("Помощник по субсидиям", sender_email))
    msg['To'] = recipient_email
    msg['Subject'] = subject

    part = MIMEText(html_body, 'html', 'utf-8')
    msg.attach(part)

    smtp_server = 'smtp.mail.ru'# SSL порт
    try:
        server = smtplib.SMTP_SSL(smtp_server, context=create_default_context())
        server.login(sender_email, app_password)
        server.sendmail(sender_email, recipient_email, msg.as_string())
        server.quit()
    except Exception as e:
        print(f"Ошибка при отправке письма: {smtp_server}, {e}")


def send_subsidy(db, id):
    sender = "samcon_7249@mail.ru"
    app_password = "fz4NtE2P7RMQ3vSOd8jQ"
    recipient = "viatkina.kati@yandex.ru"
    subject = "Тема письма"
    html_content = good_subsidies_tg(db, id)  # используем переданный id
    send_mail_via_mailru(sender, app_password, recipient, subject, html_content)


