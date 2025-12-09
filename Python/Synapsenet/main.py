from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.action_chains import ActionChains
import time, re, csv, os
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()


def sign_in (): # function for signing in
    email = driver.find_element(By.NAME, value="email")
    email.send_keys(os.getenv("EMAIL"))

    password = driver.find_element(By.NAME, value="password")
    password.send_keys(os.getenv("PASSWORD"))

    button = driver.find_element(By.CLASS_NAME, value="demand-submit")
    button.click()
    time.sleep(5)
    return

def view_all(): # function for pressing the view all in contacts button
    try:
        phone_view = driver.find_element(By.CLASS_NAME, value="ocb-phone-but-script")
    except NoSuchElementException:
        pass
    else:
        ActionChains(driver).move_to_element(phone_view).click().perform()
    time.sleep(2)

    try:
        email_view = driver.find_element(By.CLASS_NAME, value="ocb-email-but-script")
    except NoSuchElementException:
        pass
    else:
        ActionChains(driver).move_to_element(email_view).click().perform()
    time.sleep(2)
    return

def get_contacts(soup): # function for geting contacts
    to_strip = ["электронная почта", "телефон", "свернуть список", ""]
    try:
        contacts = soup.select(".org-contacts-block")
    except NoSuchElementException:
        pass
    else:
        for contact in contacts:
            divs = contact.find_all(name="div", recursive=False)
            for div in divs:
                text = div.get_text(strip=True)
                if text in to_strip:
                    continue
                inner = div.find_all(name='div', recursive=False)
                if inner:
                    for i in inner:
                        inner_text = i.get_text(strip=True)
                        if "@" in inner_text:
                            emails.append(inner_text)
                        else:
                            phones.append(inner_text)
                else:
                    if "@" in text:
                        emails.append(text)
                    else:
                        phones.append(text)
    return

def s2():
    try:
        # check if org has connections
        relations = driver.find_element(By.XPATH, '//*[@id="org-card-content"]/div[5]/div[9]')           
    except NoSuchElementException:
        pass
    else:
        # if has connections, get all links for each group
        connections = relations.find_elements(By.CSS_SELECTOR, ".org-link.click-link")
        links = []
        for element in connections:
            href = element.get_attribute('data-href')
            links.append("https://synapsenet.ru" + href)

        # go to each link
        for link in links:
            driver.get(link)
            time.sleep(2)
            # inside the link, take all companies' url
            org_links = []
            orgs = driver.find_elements(By.CLASS_NAME, value="org-pcr-title")
            for org in orgs:
                org_href = org.get_attribute('href')
                org_links.append(org_href)
            # visit each from that link and get their contacts if applicable
            for org_link in org_links:
                driver.get(org_link)
                time.sleep(2)

                view_all()

                html = driver.page_source
                soup = BeautifulSoup(html, "html.parser")

                get_contacts(soup)

                driver.back()
                time.sleep(2)
    return

# ------------------------------------------------------------------------------------------------------------#
chrome_options = webdriver.ChromeOptions()
chrome_options.add_experimental_option("detach", True)

driver = webdriver.Chrome(options=chrome_options)
driver.maximize_window()
driver.get(url="https://synapsenet.ru/home/login")

time.sleep(5)

 #cookie
try:
    cookie = driver.find_element(By.ID, value="cookie-message-button-script")
except NoSuchElementException:
    pass
else:
    cookie.click()
    time.sleep(3)

sign_in ()

# if search is by manual TIN:
with open("bins.txt", "r") as f:
    bins = f.readlines()

time.sleep(3)

for bin in bins:
    driver.get("https://synapsenet.ru/organizacii/" + bin)
    time.sleep(5)

# ------------------------------------------------------------------------------------------------------------------------------------------#
# if search is by OKVED or link:
# for i in range(19, 31):
#     if i == 1:
#         url = "https://synapsenet.ru/organizacii?RegMinDate=01.01.2002&RegMaxDate=04.11.2025&Query=&Address=[]&Okveds=[8829608]&Operating=True&Changing=False&Liquidated=False"
#     else:
#         url = "https://synapsenet.ru/organizacii?RegMinDate=01.01.2002&RegMaxDate=04.11.2025&Query=&Address=[]&Okveds=[8829608]&Operating=True&Changing=False&Liquidated=False" + f"&page={i}"
    
#     driver.get(url)
    
#     time.sleep(3)

#     to_get = driver.find_elements(By.CLASS_NAME, value="org-pcr-title")
#     companies_links = []
#     for a in to_get:
#         companies = a.get_attribute('href')
#         companies_links.append(companies)
    
#     for company in companies_links:
#         driver.get(company)
#         time.sleep(3)
# ------------------------------------------------------------------------------------------------------------------------------------------#
    phones = []
    emails = []

    view_all()

    html = driver.page_source
    soup = BeautifulSoup(html, "html.parser")
    company_name = soup.find_all(name="h1")

    get_contacts(soup)
        
    s2()

    # Save to the csv file if there are any contacts parsed
    if len(phones) > 0 or len(emails):
        for i in company_name:
            name = i.get_text(strip=True).replace('\xa0', ' ')
        with open("final.csv", "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([name, "\n".join(phones), "\n".join(emails)])
    # for task Huoke (go full s3)
    else: # This is to get the INN and transfer to the s3.py
        for i in company_name:
            # if company
            match = re.search(r'ИНН\s*(\d+)', i.get_text(strip=True).replace('\xa0', ' '))
            if match:
                tin = match.group(1)
            else:
            # if entrepreneur
                match = re.search(r'ОГРНИП\s*(\d+)', i.get_text(strip=True).replace('\xa0', ' '))
                tin = match.group(1)
            with open("s3.txt", 'a') as file:
                file.write(tin + '\n')
            # for task ozon or any task that the INN is already given
            # this is to get the name of the company even though no contacts was taken just to fill up for easier matching with s3
            name = i.get_text(strip=True).replace('\xa0', ' ')
            with open("final.csv", "a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow([name, "    ", "    "])

# if number of contracts in needed
# contracts_num = soup.find_all(name="div", class_="osb-top-script oc-top-block osb-block-active")
# for contract in contracts_num:
#     true_contract = contract.find_all(name="div", class_="org-card-footnote")
#     for tc in true_contract:
#         text = tc.get_text(strip=True)
#         match = re.search(r'в\s+(\d+)\s+контракт', text)
#         if match:
#             num_contracts = match.group(1)
#             contracts.append(num_contracts)