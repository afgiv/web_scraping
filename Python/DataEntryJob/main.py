from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
import requests, time

GOOGLE_FORM = "https://docs.google.com/forms/d/e/1FAIpQLSetVWe9AIlQbEbqm1T8ts91Z1xj9ve2kElu1adRunJ-hYN6yw/viewform?usp=header"
SCRAPE = "https://appbrewery.github.io/Zillow-Clone/"
RESPONSE_EDIT = "https://docs.google.com/forms/d/11shsMdpxR9I-T1NdOaXC5WXqyNWlnCivdESeMe_V_mU/edit#responses"

#get the request to the get the data from the URL
response = requests.get(url=SCRAPE)
data = response.text

soup = BeautifulSoup(data, "html.parser")

#take all the links from the data
links_tag = soup.find_all(name="a", class_="property-card-link" )
property_links = []
for links in links_tag:
    property_links.append(links.get("href"))

# take all the prices of the property
prices_tag = soup.find_all(name="span", class_="PropertyCardWrapper__StyledPriceLine")
property_prices = []
for price in prices_tag:
    prices = price.text.replace("+/mo", "")
    property_prices.append(prices)

#take all the address of each property
property_tag = soup.find_all(name="address")
property_addr = []
for properties in property_tag:
    property_addr.append(properties.text.strip())

# use selenium to open the Google form and input all the data gathered from beautifulsoup automatically
# for i in range(len(property_links)):
#     driver = webdriver.Chrome()
#     driver.maximize_window()
#     driver.get(GOOGLE_FORM)
#
#     time.sleep(1)
#
#     address = driver.find_element(By.XPATH, value='//*[@id="mG61Hd"]/div[2]/div/div[2]/div[1]/div/div/div[2]/div/div[1]/div/div[1]/input')
#     price_input = driver.find_element(By.XPATH, value='//*[@id="mG61Hd"]/div[2]/div/div[2]/div[2]/div/div/div[2]/div/div[1]/div/div[1]/input')
#     link = driver.find_element(By.XPATH, value='//*[@id="mG61Hd"]/div[2]/div/div[2]/div[3]/div/div/div[2]/div/div[1]/div/div[1]/input')
#     submit = driver.find_element(By.XPATH, value="//span[contains(text(), 'Submit')]")
#
#     address.send_keys(property_addr[i])
#     price_input.send_keys(property_prices[i])
#     link.send_keys(property_links[i])
#     submit.click()
#
#     driver.quit()

