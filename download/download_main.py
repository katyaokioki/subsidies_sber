from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium import webdriver
import random
from selenium.webdriver.chrome.options import Options
import os
from download.track import get_random_user_agent, insert, click_link, get_treb, download_doc, downl, get_href, click_element, click_link, safe_quit, move_all_pdfs
import time
import random
import pandas as pd
from loguru import logger
import sys


def random_sleep(a=1, b=3):
    time.sleep(random.uniform(a, b))

def download_main():

    USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.5735.198 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.1 Safari/605.1.15',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:106.0) Gecko/20100101 Firefox/106.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.13; rv:79.0) Gecko/20100101 Firefox/79.0'
]
    shifr = {}
    
    options = Options()
    user_agent = get_random_user_agent()
    options.add_argument(f'user-agent={user_agent}')
    driver = webdriver.Chrome(options=options)
    logger.info("Парсер запущен")
    wait = WebDriverWait(driver, 10)


    df = pd.read_excel('Реестр отборов.xlsx').head(5)

    # Получаем список значений из первого столбца
    first_column = df.iloc[:10, 0].tolist()
    # first_column = ['22-0540-62294-1-0023']
    print(len(first_column))

    # Проходим по списку и выводим значения по очереди
    for value in first_column:
        options = Options()
        user_agent = get_random_user_agent()
        options.add_argument(f'user-agent={user_agent}')
        driver = webdriver.Chrome(options=options)
        wait = WebDriverWait(driver, 10)
        status = True
        for _ in range(3):
            try:
                driver.get('https://promote.budget.gov.ru/')
                logger.info('открыли ttps://promote.budget.gov.ru/')
                status = True
            except:
                logger.info(" не получается открыть: https://example.com")
                status = False    
       
        if status:
            #вставка шифра в серч
            random_sleep(2,5)
            if not(insert(driver, value, wait)):
                status = False
        # insert(driver, value)

        #ждем нажимаем отправить ключ
        wait = WebDriverWait(driver, 10)
        random_sleep(1, 2)

        k = 0
        # click = click_link(wait, driver, "div.btn.minfin-search__btn")
        # if click:
        #     logger.info('ключ отправился')

        if status:
            k = 0
            success = click_element(wait, driver, 'button.mrx-btn.btn.icon-left.minfin-search__btn.mrx-btn-lg.mrx-btn-primary.ng-star-inserted')
            while not(success):
                success = click_element(wait, driver, 'button.mrx-btn.btn.icon-left.minfin-search__btn.mrx-btn-lg.mrx-btn-primary.ng-star-inserted')
                k+=1
                if k == 3:
                    continue

            if not success:
                print("Не удалось нажать кнопку поиска.")


        # if not(click):
        #     while not(click):
        #         click = click_link(wait, driver, "div.btn.minfin-search__btn")
        #         random_sleep(1,2)
        #         k+=1
        #         if k == 3:
        #             driver.quit()
        #             sys.exit(1)
        # if not(click):
        #     logger.info('Ключ не отправляется')

        #нажимаем на саму субсидию
        random_sleep(3, 5) 
        url = driver.current_url
        logger.info(f'текущий после серча {url}')
        if status:
            href = get_href(wait, "a.selection-head")
            if not(href):
                status = False
            else:
                logger.info(href)
            
        if status:
            try:
                driver.get(href)
            except:
                logger.error(f'Ошибка получения страницы {href}')
                status = False
        
        #кнопка подробнее
        random_sleep(1, 2)
        wait = WebDriverWait(driver, 30)
        if status:
            flag = click_link(wait, driver, 'div.competition-head-more.ng-tns-c2067363559-1')
            if not(flag):
                logger.error(f'Ошибка получения страницы {href}')
                status = False
            else:
                logger.info('кликнули')
                url = driver.current_url
                shifr[value] = url
        # try:
        #     multy = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'div.minfin-accordion__head.ng-tns-c2067363559-1')))
        #     links = [el.get_attribute('href') for el in multy]
        #     print(links)
        # except:
        #     print('ошибка')

        #объявления и протоколы
        random_sleep(1, 2)
        if status:
            if not(get_treb(driver, wait)):
                status = False
            else:
                logger.info('нажали на документы')
                random_sleep(2,4)
                current_url = driver.current_url
                print("URL текущего окна:", current_url)
        
        #ссылка на сам документ
        random_sleep(2, 5)
        if status:
            for _ in range(3):
                href = download_doc(wait, driver)
            random_sleep(1, 2)
        # скачиваем документ
        if href and status:
            filename = downl(href, value)
            filename_pdf = filename+'.pdf'
            if not(filename):
                status = False
        else:
            logger.info('не удалось получить ссылку на документ')
            status = False
        
        #при надобности перемещаем документ
        if status:
            downloads_path = os.path.expanduser('./')  
            my_folder = os.path.abspath('./subsidies')  # папка относительно скрипта

            move_all_pdfs(downloads_path, my_folder, filename)
    safe_quit(driver)

    downloads_path = os.path.expanduser('./')  
    my_folder = os.path.abspath('./subsidies')
    move_all_pdfs(downloads_path, my_folder, filename)

    return shifr

# if __name__ == "__main__":
#     main()