# from good_subsidies import split_text_on_capital_non_proper
import re
import pandas as pd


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

def good_subsidies_tg(df, id):
    """Формирует красиво отформатированный текст для конкретной субсидии"""
    print(type(df['Шифр отбора'].values[0]), df['Шифр отбора'].values[0])

    try:
        name = df.loc[df['Шифр отбора'] == str(id), 'Полное наименование отбора'].values
    except:
        name = df.loc[df['Шифр отбора'] == str(id), 'Полное наименование отбора'].values
      
    if len(name) <=1:
        name = df.loc[df['Шифр отбора'] == str(id), 'Полное наименование отбора'].values 

    # treb = df.loc[df['Шифр отбора'] == str(id), 'requirements'].values
    org = df.loc[df['Шифр отбора'] == str(id), 'Организация, предоставляющая субсидию'].values
    deadline = df.loc[df['Шифр отбора'] == str(id), 'Дата окончания приема заявок'].values
    link = df.loc[df['Шифр отбора'] == str(id), 'ссылка'].values
    print(name, org, deadline)
    # Убираем лишние символы из массивов
    name = name[0] if len(name) > 0 else "Не указано"
    # treb = treb[0] if len(treb) > 0 else "Не указано"
    org = org[0] if len(org) > 0 else "Не указано"
    deadline = deadline[0] if len(deadline) > 0 else "Не указано"
    link = link[0] if len(link) > 0 else "Не указано"

    # Обрабатываем требования с разбивкой на строки
    # try:
    #     if pd.isna(treb) or treb == "Не указано":
    #         requirements_text = "Требования не указаны"
    #     else:
    #         from good_subsidies import split_text_on_capital_non_proper
    #         html_split = split_text_on_capital_non_proper(str(treb))
    #         requirements_text = ""
    #         for i, sentence in enumerate(html_split):
    #             requirements_text += f"• {sentence}\n"
    #             # Добавляем пустую строку между пунктами, кроме последнего
    #             if i < len(html_split) - 1:
    #                 requirements_text += "\n"
    # except Exception as e:
    #     print(f'Ошибка при обработке требований для {id}: {e}')
    #     requirements_text = str(treb)
    
    # Создаем HTML-форматированный текст для Telegram
    html_text = (
        f"<b>📋 Информация о субсидии</b>\n\n"
        f"🔢 <b>Шифр отбора:</b> {id}\n\n"
        f"📝 <b>Наименование меры поддержки:</b>\n{name}\n\n"
        f"🏢 <b>Организатор отбора:</b>\n{org}\n\n"
        f"⏰ <b>Дата окончания приема заявок:</b>\n<i>{deadline}</i>\n\n"
        # f"📄 <b>Требования к участникам отбора:</b>\n{requirements_text}\n\n"
        f"<a href=\"{link}\">{id}</a>"
    )
    
    return html_text


def statistic_tg(df):
    """Формирует статистику по субсидиям для Telegram"""
    count_good = (df['prediction_code'] == 1).sum()
    count_bad = (df['prediction_code'] == 0).sum()
    total = len(df)
    print(count_good, count_bad, total)
    
    html_text = (
        f"<b>📊 Итоги парсинга субсидий</b>\n\n"
        f"Доброе утро, уважаемые коллеги!\n\n"
        f"Направляю итоги парсинга сайта https://promote.budget.gov.ru/\n\n"
        f"✅ <b>Подходящих субсидий:</b> {count_good}\n"
        f"❌ <b>Неподходящих субсидий:</b> {count_bad}\n"
        f"📈 <b>Всего обработано:</b> {total}\n"
    )
    
    return html_text

def subsidies_list(db):
    """Формирует список неподходящих субсидий для Telegram"""
    bad_df = db[db['prediction_code'] == 0]
    good_df = db[db['prediction_code'] == 1]
    
    shifr = db['Шифр отбора']
    if len(bad_df) == 0:
        items_html = ""
        for idx, row in good_df.iterrows():
            link = db.loc[db['Шифр отбора'] == row['Шифр отбора'], 'ссылка'].iloc[0]
            items_html += f"• {row['Полное наименование отбора']} (<a href=\"{link}\">{row['Шифр отбора']}</a>) \n\n"
        html_text = (
            f"<b>Неподходящих субсидий не обнаружено</b>\n\n"
            f"<b>📋 Подходящие субсидии:</b>\n\n"
            f"{items_html}"
        )

    elif len(bad_df) == 0:
        items_html = ""
        for idx, row in bad_df.iterrows():
            link = db.loc[db['Шифр отбора'] == row['Шифр отбора'], 'ссылка'].iloc[0]
            items_html += f"• {row['Полное наименование отбора']} (<a href=\"{link}\">{row['Шифр отбора']}</a>) \n\n"
        html_text = (
            f"<b>Подходящих субсидий не обнаружено</b>\n\n"
            f"<b>📋 Неподходящие субсидии:</b>\n\n"
            f"{items_html}"
        )
    else:
        items_html_bad = ""
        items_html_good = ""
        for idx, row in bad_df.iterrows():
            link = db.loc[db['Шифр отбора'] == row['Шифр отбора'], 'ссылка'].iloc[0]
            items_html_bad += f"• {row['Полное наименование отбора']} (<a href=\"{link}\">{row['Шифр отбора']}</a>) \n\n"
        for idx, row in good_df.iterrows():
            link = db.loc[db['Шифр отбора'] == row['Шифр отбора'], 'ссылка'].iloc[0]
            items_html_good += f"• {row['Полное наименование отбора']} (<a href=\"{link}\">{row['Шифр отбора']}</a>) \n\n"
        html_text = (
            f"<b>📋 Неподходящие субсидии:</b>\n\n"
            f"{items_html_bad}"
            f"<b>📋 Подходящие субсидии:</b>\n\n"
            f"{items_html_good}"
        )
    return html_text