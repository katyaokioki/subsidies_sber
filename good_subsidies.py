import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from email_config import *
import numpy as np
import re
def is_proper_noun(word):
    if word == 'Российская' or word == 'Российской' or word == 'Российского' or word == 'Российского':
        return True
    if word == 'Федерации' or word == 'Федерации':
        return True
    else:
        return False

def split_text_on_capital_non_proper(text: str) -> list[str]:
    words = re.findall(r'\S+', text)  # Разбиваем текст на слова по пробелам
    sentences = []
    current_sentence = []

    for i, word in enumerate(words):
        # Проверим начинается ли слово с заглавной буквы (для русских и латиницы)
        first_char = word[0]
        if first_char.isupper():
            if not is_proper_noun(word):
                # Если текущее предложение уже есть — заканчиваем его
                if current_sentence:
                    sentences.append(' '.join(current_sentence))
                    current_sentence = []
                # Новое предложение начинается с этого слова
                current_sentence.append(word)
            else:
                # Слово — имя собственное, продолжаем текущий блок
                current_sentence.append(word)
        else:
            # Слово с маленькой буквы — просто добавляем
            current_sentence.append(word)

    # Добавляем последнее накопленное предложение, если есть
    if current_sentence:
        sentences.append(' '.join(current_sentence))

    return sentences

# Пример использования:





def good_subsidies(df, id):
    """Формирует красиво отформатированный текст для конкретной субсидии"""
    print(type(df['Шифр отбора'].values[0]), df['Шифр отбора'].values[0])
    name = df.loc[df['Шифр отбора'] == str(id), 'Полное наименование отбора'].values
    
    if len(name) <=1:
        name = df.loc[df['Шифр отбора'] == str(id), 'Наименование отбора'].values 

    treb = df.loc[df['Шифр отбора'] == str(id), 'Требования к участникам отбора'].values
    org = df.loc[df['Шифр отбора'] == str(id), 'Организатор отбора'].values
    deadline = df.loc[df['Шифр отбора'] == str(id), 'Срок приема заявок'].values
    print(name, treb, org, deadline)
    # Убираем лишние символы из массивов
    name = name[0] if len(name) > 0 else "Не указано"
    treb = treb[0] if len(treb) > 0 else "Не указано"
    org = org[0] if len(org) > 0 else "Не указано"
    deadline = deadline[0] if len(deadline) > 0 else "Не указано"

    html_split = split_text_on_capital_non_proper(treb)
    html_list = "<ul>\n"
    for sentence in html_split:
        html_list += f"  <li>{sentence}</li>\n"
    html_list += "</ul>"
    
    # Создаем HTML-форматированный текст
    html_text = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .header {{ background-color: #f0f8ff; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
            .section {{ margin-bottom: 15px; }}
            .label {{ font-weight: bold; color: #2c3e50; }}
            .value {{ color: #34495e; margin-left: 10px; }}
            .highlight {{ background-color: #fff3cd; padding: 10px; border-radius: 3px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h2>📋 Информация о субсидии</h2>
        </div>
        
        <div class="section">
            <span class="label">🔢 Шифр отбора:</span>
            <span class="value">{id}</span>
        </div>
        
        <div class="section">
            <span class="label">📝 Наименование меры поддержки:</span>
            <div class="value">{name}</div>
        </div>
        
        <div class="section">
            <span class="label">🏢 Организатор отбора:</span>
            <div class="value">{org}</div>
        </div>
        
        <div class="section highlight">
            <span class="label">⏰ Срок приема заявок:</span>
            <div class="value">{deadline}</div>
        </div>
        <div class="section">
            <span class="label">📋 Требования к участникам отбора:</span>
            <div class="value">{html_list}</div>
        </div>
    </body>
    </html>
    """
    
    return html_text

def statistic(df):
    """Формирует статистику по субсидиям"""
    count_good = (df['prediction_code'] == 1).sum()
    count_bad = (df['prediction_code'] == 0).sum()
    total = len(df)
    print(count_good, count_bad, total)
    
    html_text = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .header {{ background-color: #e8f5e8; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
            .stats {{ display: flex; justify-content: space-around; margin: 20px 0; }}
            .stat-box {{ background-color: #f8f9fa; padding: 15px; border-radius: 5px; text-align: center; }}
            .good {{ color: #28a745; }}
            .bad {{ color: #dc3545; }}
            .total {{ color: #007bff; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h2>📊 Итоги парсинга субсидий</h2>
        </div>
        
        <p>Доброе утро, уважаемые коллеги!</p>
        <p>Направляю итоги парсинга сайта <a href="https://promote.budget.gov.ru/">https://promote.budget.gov.ru/</a></p>
        
        <div class="stats">
            <div class="stat-box">
                <h3 class="good">✅ Подходящих субсидий</h3>
                <h2>{count_good}</h2>
            </div>
            <div class="stat-box">
                <h3 class="bad">❌ Неподходящих субсидий</h3>
                <h2>{count_bad}</h2>
            </div>
            <div class="stat-box">
                <h3 class="total">📈 Всего обработано</h3>
                <h2>{total}</h2>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html_text

def bad_subsidies(df):
    """Формирует список неподходящих субсидий"""
    df['combo'] = df['Полное наименование отбора'] + ' (' + df['Шифр отбора'] + ')'
    bad_df = df[df['prediction_code'] == 0]
    
    if len(bad_df) == 0:
        html_text = """
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                .header { background-color: #d4edda; padding: 15px; border-radius: 5px; }
            </style>
        </head>
        <body>
            <div class="header">
                <h2>🎉 Отличные новости!</h2>
                <p>Все найденные субсидии подходят под ваши критерии!</p>
            </div>
        </body>
        </html>
        """
    else:
        items_html = ""
        for idx, row in bad_df.iterrows():
            items_html += f"<li>{row['combo']}</li>"
        
        html_text = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #fff3cd; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
                .list {{ background-color: #f8f9fa; padding: 15px; border-radius: 5px; }}
                ul {{ list-style-type: none; padding: 0; }}
                li {{ padding: 8px 0; border-bottom: 1px solid #dee2e6; }}
                li:last-child {{ border-bottom: none; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h2>📋 Список неподходящих субсидий</h2>
                <p>Найдено {len(bad_df)} субсидий, которые не соответствуют критериям отбора</p>
            </div>
            
            <div class="list">
                <ul>
                    {items_html}
                </ul>
            </div>
        </body>
        </html>
        """
    
    return html_text

def send_email(subject, html_content, to_email, smtp_server=SMTP_SERVER, smtp_port=SMTP_PORT):
    """Отправляет email на mail.ru"""
    # Используем настройки из конфигурации
    sender_email = SENDER_EMAIL
    sender_password = SENDER_PASSWORD
    
    # Создаем сообщение
    msg = MIMEMultipart('alternative')
    msg['From'] = sender_email
    msg['To'] = to_email
    msg['Subject'] = subject
    
    # Добавляем HTML контент
    html_part = MIMEText(html_content, 'html', 'utf-8')
    msg.attach(html_part)
    
    try:
        # Подключаемся к серверу
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        
        # Отправляем письмо
        text = msg.as_string()
        server.sendmail(sender_email, to_email, text)
        server.quit()
        print(f"✅ Письмо '{subject}' успешно отправлено на {to_email}")
        return True
    except Exception as e:
        print(f"❌ Ошибка при отправке письма: {e}")
        return False

def send_three_emails(df, target_email):
    """Отправляет три типа писем"""
    
    # Письмо 1: Информация о конкретной субсидии
    subsidy_id = "22-0540-62294-1-0023"  # Замените на нужный ID
    html_content_1 = good_subsidies(df, subsidy_id)
    send_email(
        subject=f"Информация о субсидии {subsidy_id}",
        html_content=html_content_1,
        to_email=target_email
    )
    
    # Письмо 2: Статистика
    html_content_2 = statistic(df)
    send_email(
        subject="Статистика по субсидиям",
        html_content=html_content_2,
        to_email=target_email
    )
    
    # Письмо 3: Список неподходящих субсидий
    html_content_3 = bad_subsidies(df)
    send_email(
        subject="Список неподходящих субсидий",
        html_content=html_content_3,
        to_email=target_email
    )

# Загрузка данных
df = pd.read_excel('parsed_subsidies_data.xlsx')
cl = pd.read_excel('./Реестр отборов_classified.xlsx')

# Пример использования
if __name__ == "__main__":
    # Используем email из конфигурации
    target_email = RECIPIENT_EMAIL
    
    # Отправка трех писем
    send_three_emails(cl, target_email)
    
    # Для тестирования можно посмотреть на форматированный текст
    # print(good_subsidies(df, '22-0540-62294-1-0023'))
