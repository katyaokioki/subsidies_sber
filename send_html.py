import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_mail_via_mailru(sender_email, app_password, recipient_email, subject, html_body):
    # Создаем сообщение с возможностью альтернативного содержимого (текст + HTML)
    msg = MIMEMultipart('alternative')
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = subject

    # Вставляем HTML-тело
    part = MIMEText(html_body, 'html', 'utf-8')
    msg.attach(part)

    smtp_server = 'smtp.mail.ru'
    smtp_port = 465  # Порт для SSL

    # Подключаемся к SMTP серверу по SSL
    with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
        server.login(sender_email, app_password)
        server.sendmail(sender_email, recipient_email, msg.as_string())
    print("Письмо успешно отправлено")

# --- Использование ---

if __name__ == '__main__':
    sender = "samson_7249@mail.ru"
    app_password = "zGnBqMrZazwQd1V7p2kR"
    recipient = "viatkina.kati@yandex.ru"
    subject = "Тема письма"
    
    # HTML-код письма
    html_content = """
    <html>
        <body>
            <h1>Привет!</h1>
            <p>Это тестовое письмо, отправленное скриптом через Mail.ru с использованием пароля приложения.</p>
        </body>
    </html>
    """
    
    send_mail_via_mailru(sender, app_password, recipient, subject, html_content)
