import requests
from bs4 import BeautifulSoup

response = requests.get("https://synapsenet.ru/organizacii/1195275053478-ooo-tits")
data = response.text

soup = BeautifulSoup(data, "html.parser")

title = soup.find_all(name="h1")
for i in title:
    print(i.text)

contacts = soup.find_all(name="div", class_="org-contacts-block")
for i in contacts:
    print(i.text)