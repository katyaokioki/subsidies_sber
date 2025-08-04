from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import random
import requests
import os
import re
import shutil
from loguru import logger
from selenium.common.exceptions import TimeoutException, WebDriverException




logger.add("logs/parser_{time:YYYY-MM-DD}.log", rotation="00:00", retention="7 days", compression="zip")



USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.5735.198 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.1 Safari/605.1.15',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:106.0) Gecko/20100101 Firefox/106.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.13; rv:79.0) Gecko/20100101 Firefox/79.0'
]


def get_random_user_agent():
    return random.choice(USER_AGENTS)


def insert(driver, key, wait):
    response = False
    try:
        input_element = wait.until(
            EC.presence_of_element_located((By.CLASS_NAME, "minfin-search__input"))
    )
        input_element.clear() 
        input_element.send_keys(key)
        logger.info('шифр вставили')
        response = True
    except:
        logger.info(f'Ошибка вставки в серч шифра {key}')   
    return response


def click_link(wait, driver, a):
    response = True
    try:
        wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, ".overlay-class")))
    except TimeoutException:
        logger.info(f'Проблемы с overlay, ссылка: {a}')
        response = False

    try:
        element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, a)))
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        responce = True
    except TimeoutException:
        logger.info(f'Элемент {a} не стал кликабельным')
        response=False 
    try:
        element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, a)))
        element.click()
        responce =  True 
    except WebDriverException as e:
        logger.error(f"Обычный клик не сработал: {e}. Пробуем клик через JS.")
        responce = False
        try:
            driver.execute_script("arguments[0].click();", element)
            response = True # Успешный клик через JS
        except Exception as js_e:
            logger.error(f"Клик через JS тоже не удался: {js_e}")
            response = False
    return response




def get_treb(driver, wait):
    responce = True
    # div_treb = driver.find_elements(By.CSS_SELECTOR, 'div.competition-menu__item.ng-star-inserted')
    div_treb = wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'div.competition-menu__item'))
        )
    driver.execute_script("arguments[0].scrollIntoView(true);", div_treb[-1])
    try:
        WebDriverWait(driver, 10).until(
            EC.invisibility_of_element_located((By.CSS_SELECTOR, '.overlay-selector'))
        )
    except:
        
        logger.error(f'оверлея нет при нажатии на объявление и протоколы')
    

    try:
        div_treb = driver.find_elements(By.CSS_SELECTOR, 'div.competition-menu__item')
        driver.execute_script("arguments[0].scrollIntoView(true);", div_treb[-1])
        div_treb[-1].click()
        logger.info('нажали на объявления и протоколы')
        

    except Exception:
        driver.execute_script("arguments[0].click();", div_treb[-1])
        logger.error(f'не нажимается на объявления и протоколы')
        responce = False
    return responce


def download_doc(wait, driver):
    # current_page_url = driver.current_url
    # print("Текущая страница:", current_page_url)
    href = None
    try:
        link_elements = wait.until(
            EC.presence_of_all_elements_located(
                (By.XPATH, "//a[contains(text(), 'Объявление об отборе')]")
            )
    )
        for link_element in link_elements:
            text = link_element.text
            if re.search(r'^Объявление об отборе.*', text):
                href = link_element.get_attribute('href')
                break
    except:
        print("не перешли на ссылку документв")
    return href

def move_all_pdfs(source_dir, target_dir, filename):
    """
    Перемещает файл filename из source_dir в target_dir, добавляя расширение '.pdf' к имени файла в целевой папке.
    Если папки назначения нет, она создаётся.
    """
    os.makedirs(target_dir, exist_ok=True)

    for name in os.listdir(source_dir):
        if name.lower() == filename.lower():
            src_path = os.path.join(source_dir, name)

            # Формируем новое имя файла с добавлением .pdf, если отсутствует
            base, ext = os.path.splitext(name)
            if ext.lower() != '.pdf':
                new_name = base + '.pdf'
            else:
                new_name = name

            dst_path = os.path.join(target_dir, new_name)

            if os.path.isfile(src_path):
                shutil.move(src_path, dst_path)
                print(f'Перемещён: {name} -> {new_name}')
        else:
            print(f'Не перемещаем: {name}')



def downl(url, filename):
    headers = {'User-Agent': random.choice(USER_AGENTS)}
    response = requests.get(url, stream=True, headers=headers)
    if response.status_code == 200:
        with open(filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"Файл успешно скачан: {filename}")
        return filename
    else:
        print(f"Ошибка при скачивании файла: статус {response.status_code}")
        return False

def get_href(wait, selector):
    href = False
    try:
        link_element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
        href = link_element.get_attribute('href')
        logger.info('ссылка успешно получена')
    except:
        logger.error(f'Ошибка при поучении селектора {selector}')
    return href


# def click_element(wait, driver, css_selector):
    
#     try:
#         # Ждем, пока кнопка станет кликабельной
#         element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, css_selector)))
        
#         # Скроллим к кнопке, чтобы она была в центре экрана
#         driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        
#         # Пытаемся кликнуть обычным способом
#         element.click()
#         logger.info("Кнопка успешно нажата обычным кликом.")
#         return True
#     except TimeoutException:
#         logger.error("Кнопка не стала кликабельной в отведенное время.")
        
  
#         logger.warning(f"Обычный клик не сработал:. Пробуем клик через JS.")
#         try:
#             driver.execute_script("arguments[0].click();", element)
#             logger.info("Кнопка успешно нажата через JS клик.")
#             return True
#         except Exception as js_e:
#             logger.error(f"Клик через JS тоже не удался: {js_e}")
#             return False


def click_element(wait, driver, css_selector):
    try:
        # Ждем, пока оверлей исчезнет
        wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, ".overlay-class")))
    except TimeoutException:
        logger.info(f'Проблемы с overlay, селектор: {css_selector}')
        # Можно продолжить, но лучше вернуть False, если overlay мешает
        return False

    try:
        element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, css_selector)))
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
    except TimeoutException:
        logger.info(f'Элемент {css_selector} не стал кликабельным')
        return False  # Элемент не найден — возвращаем False

    try:
        element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, css_selector)))

        element.click()
        return True
    except WebDriverException as e:
        logger.error(f"Обычный клик не сработал: {e}. Пробуем клик через JS.")
        try:
            driver.execute_script("arguments[0].click();", element)
            return True
        except Exception as js_e:
            logger.error(f"Клик через JS тоже не удался: {js_e}")
            return False

def safe_quit(driver):
    try:
        if driver:
            driver.quit()
    except Exception as e:
        logger.warning(f"Ошибка при закрытии драйвера: {e}")
