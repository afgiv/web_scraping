from bs4 import BeautifulSoup
import requests

# the TIN number of a company registered in Kazakhstan
tin = '051015550796'

# pass through the file and change the link number using tin
scrape = f'https://ba.prg.kz/710000000-astana/{tin}-too-kaz-adamant/'
response = requests.get(scrape)
website = response.text

soup = BeautifulSoup(website, "html.parser")

# parse the main info
name_tag= soup.find_all(name='div', class_='main-info')
for i in name_tag:
    print(i.text.replace('ОКЭД:', '\nОКЭД:').replace('БИН:', '\nБИН:').replace('ИИН', '\nИИН'))
    # this will print the main info (company name, description, and TIN)

# the emails are protected by CloudFlare, using this will decode the email
def decode_cf_email(encoded):
    r = int(encoded[:2], 16)
    email = ''.join(
        chr(int(encoded[i:i+2], 16) ^ r)
        for i in range(2, len(encoded), 2)
    )
    return email

# get the phone numbers and emails
num_tag = soup.find_all(name='a', class_='link', rel="nofollow noopener", href=True)
for q in num_tag:
    text = q['href'].replace('tel:', "").replace('+', "").replace('mailto:', "")
    sep = text.split('\n')
    for i in sep:
        print(i) # this will print the phone numbers and emails
        #sometimes, the email will be printed out as protected so use the function to decode the protection
        if 'protection' in i:
            em = decode_cf_email(i)
            print(em) # this will print the decoded emails