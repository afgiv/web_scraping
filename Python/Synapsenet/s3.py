from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
import time, csv, random
from bs4 import BeautifulSoup

chrome_options = webdriver.ChromeOptions()
chrome_options.add_experimental_option("detach", True)

driver = webdriver.Chrome(options=chrome_options)
driver.maximize_window()
driver.get(url="https://companium.ru/")
# Sometimes, the website will verify if the user is a human, the input will make selenium wait until using enter in terminal is done
# This will create a time to finish the captcha
input("Captcha!")
time.sleep(random.randint(2, 5))

# open the s3 file containing the tins
with open("s3.txt", 'r') as file:
    tins = file.readlines()

for tin in tins:

    # create the list to store all the phones and emails of a company
    phones = []
    email_list = []
    website = ""

    if len(tin) == 16: # If entreprenuer

        # input the tin at the search bar
        input = driver.find_element(By.ID, value='search')
        input.send_keys(tin)
        time.sleep(random.randint(2, 5))

        # parse the page
        html = driver.page_source
        soup = BeautifulSoup(html, "html.parser")
        try:
            # if there is an email
            email = driver.find_element(By.XPATH, value='//*[@id="top"]/section[2]/a/strong')
        except NoSuchElementException:
            pass
        else:
            # append the email to the list
            email_list.append(email.text)
            name = soup.find(name="h1")
            company_name = name.get_text(strip=True) + " ОГРНИП " + tin + "s3" 
            # append to the csv file the data needed
            with open("final.csv", "a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow([company_name, "\n".join(phones), "\n".join(email_list)])
            time.sleep(random.randint(2, 5))
    else: # if company

        # input the tin at the search nar
        input = driver.find_element(By.ID, value='search')
        input.send_keys(tin)
        time.sleep(random.randint(2, 5))

        # parse the page
        html = driver.page_source
        soup = BeautifulSoup(html, "html.parser")

        # take the company name
        company_name = soup.find(name='h1', class_='mb-2')
        name = company_name.get_text(strip=True).replace('"', '') + " ИНН " + tin + "s3"

        # take the orgn of the company
        orgn = soup.find(name='strong', id='copy-ogrn')
        for num in orgn:
            # use the orgn and input at the endpoint to get all the contacts
            driver.get(url="https://companium.ru/id/" + num.get_text(strip=True) + "/contacts")
        time.sleep(random.randint(2, 5))


        # phone numbers extraction
        parent_phone = soup.find(name='div', class_='col-12 col-lg-4')
        if parent_phone:
            numbers = parent_phone.find_all(name="a", class_='link-black')
            if numbers:
                for number in numbers:
                    phones.append(number.get_text(strip=True).replace('+', ''))

        # emails extractions  
        parent_email = soup.find(name='div', class_='col-12 col-lg-4 border-lg-start')
        if parent_email:
            emails = parent_email.find_all(name='a')
            if emails:
                for email in emails:
                    if "@" in email.get_text(strip=True):
                        email_list.append(email.get_text(strip=True))
                    # for task Huoke
                    # else:
                    #     website = email.get_text(strip=True)
        
        # if either one of the list has a contact, append to the csv file
        if len(email_list) > 0 or len(phones) > 0:
            with open("final.csv", "a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                # for task Huoke, website is added
                writer.writerow([name, "\n".join(phones), "\n".join(email_list)])
        else:
            with open("final.csv", "a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow([name, "    ", "    "])

    time.sleep(random.randint(2, 5))