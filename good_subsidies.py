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
from datetime import datetime

today_str = datetime.now().strftime("%d-%m-%y")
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
        name = df.loc[df['Шифр отбора'] == str(id), 'Полное наименование отбора'].values 

    treb = df.loc[df['Шифр отбора'] == str(id), 'requirements'].values
    org = df.loc[df['Шифр отбора'] == str(id), 'Организация, предоставляющая субсидию'].values
    deadline = df.loc[df['Шифр отбора'] == str(id), 'Дата окончания приема заявок'].values
    print(name, treb, org, deadline)
    # Убираем лишние символы из массивов
    name = name[0] if len(name) > 0 else "Не указано"
    treb = treb[0] if len(treb) > 0 else "Не указано"
    org = org[0] if len(org) > 0 else "Не указано"
    deadline = deadline[0] if len(deadline) > 0 else "Не указано"

    try:
        html_split = split_text_on_capital_non_proper(treb)
        html_list = "<ul>\n"
        for sentence in html_split:
            html_list += f"  <li>{sentence}</li>\n"
        html_list += "</ul>"
    except Exception as e:
        print(f'Ошибка при обработке требований для {id}: {e}')
        print(f'treb: {treb}')
        html_list = f"<p>{treb}</p>"
    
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

def statistic(db):
    count_good = (db['prediction_code'] == 1).sum()
    count_bad = (db['prediction_code'] == 0).sum()

    good_subsidies = list(zip(
        db.loc[db['prediction_code'] == 1, 'Полное наименование отбора'],
        db.loc[db['prediction_code'] == 1, 'Шифр отбора'].astype(str)
    ))

    bad_subsidies = list(zip(
        db.loc[db['prediction_code'] == 0, 'Полное наименование отбора'],
        db.loc[db['prediction_code'] == 0, 'Шифр отбора'].astype(str)
    ))

    def to_html_list(items, links_df):
        if not items:
            return "<p>Список пуст</p>"
        list_items = ""
        for name, shifr in items:
            url_series = links_df.loc[links_df['Шифр отбора'] == shifr, 'ссылка']
            url = url_series.iloc[0] if not url_series.empty else '#'
            list_items += f'<li>{name} <a href = {url}>ссылка</a></li>'
        return f"<ul>{list_items}</ul>"

    good_html_list = to_html_list(good_subsidies, db)
    bad_html_list = to_html_list(bad_subsidies, db)

    html_text = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .header {{ background-color: #e8f5e8; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
            .stats {{ margin: 20px 0; }}
            .stat-box {{ background-color: #f8f9fa; padding: 15px; border-radius: 5px; text-align: center; margin-bottom: 20px; width: 100%; }}
            .good {{ color: #28a745; }}
            .bad {{ color: #dc3545; }}
            ul {{ text-align: left; margin-top: 10px; padding-left: 20px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h2>📊 Отчет по субсидиям от {today_str}</h2>
        </div>
        
        <p>Здравствуйте, уважаемые коллеги!</p>
        <p>На сайте <a href="https://promote.budget.gov.ru/">https://promote.budget.gov.ru/</a> найдены следующие субсидии:</p>
        
        <div class="stats">
            <div class="stat-box">
                <h3 class="good">✅ Подходящих субсидий</h3>
                <h2>{count_good}</h2>
                {good_html_list}
            </div>
            <div class="stat-box">
                <h3 class="bad">❌ Неподходящих субсидий</h3>
                <h2>{count_bad}</h2>
                {bad_html_list}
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

def send_three_emails(df, target_email, pars):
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
    html_content_2 = statistic(df, pars)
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
# df = pd.read_excel('parsed_subsidies_data.xlsx')
# cl = pd.read_excel('./Реестр отборов_classified.xlsx')

# Пример использования
if __name__ == "__main__":
    # Используем email из конфигурации
    target_email = RECIPIENT_EMAIL
    
    # Отправка трех писем
    send_three_emails(cl, target_email, df)
    
    # Для тестирования можно посмотреть на форматированный текст
    # print(good_subsidies(df, '22-0540-62294-1-0023'))
