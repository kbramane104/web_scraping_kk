import requests
from lxml import html
import csv
import os

# function to fetch webpage content
def get_requests(url,timeout=10):    
    try:
        resp = requests.get(url, timeout = timeout)
        resp.raise_for_status() # will raise https error
        return resp.text
    except Exception as e:
        print(f"Error for url:{url} is {e}")
        return None


# function to extract field using xpath
def extract_xpath_data(element, xpath_string):
    try:
        field_data = element.xpath(xpath_string)
        if not field_data:
            return None
        return ''.join(field_data).strip()
    except Exception as e:
        print(f"Error for xpath reason:{e}")
        return None


# function to save extracted data into the csv file
def save_to_csv(dict_data, csvfile):
    try:
        file_exists = os.path.isfile(csvfile)
        with open(csvfile, 'a', newline="", encoding='utf-8') as f:
            fieldnames = dict_data.keys()
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()
            writer.writerow(dict_data)
    except Exception as e:
        print(f"Error while saving csv file: {e}")
        

# Function to extract data from webpage
def data_parser(url):
    url_resp = get_requests(url)
    if not url_resp:
        return 
    try:
        html_tree = html.fromstring(url_resp)
    except Exception as e:
        print(f"Error while html parsing and reason: {e}")
        
    table_elems = html_tree.xpath('//div/ol[@class="row"]/li')
    if not table_elems:
        print(f"No data found on this url:{url}")
        return
        
    csvfile = 'books.csv' 
    
    # Extracting require data i.e. title, price, rating and availability
    for elem in table_elems:
        try:
            title = extract_xpath_data(elem, './/h3/a/@title')
            price = extract_xpath_data(elem, './/div/p[@class="price_color"]/text()').replace('Â£','')
            availability = extract_xpath_data(elem, './/div/p[contains(@class,"instock")]/text()')
            rating = extract_xpath_data(elem, './/p[contains(@class,"rating")]/@class').replace('star-rating','')
            
            # Storing extracted data into the dictionary
            dict_data = {"Page_url": url,"Title ": title ,"Price ":price, "Availability ":availability, "Rating": rating}
            
            # To save data into csvfile
            if dict_data:
                save_to_csv(dict_data,csvfile)
        except Exception as e:
            print(f"Error while saving data for url:{url}")

# pagination logic to etract data from multiple pages
def main():
    main_url = 'https://books.toscrape.com/'
    page_number_limit = 5
    
    for page_number in range(1,page_number_limit+1):
        page_url = f'{main_url}catalogue/page-{page_number}.html'
        print(f"Scraping done for page: {page_url}")
        data_parser(page_url)
        
    print("Data scraping is done")

if __name__ == "__main__":
    main()