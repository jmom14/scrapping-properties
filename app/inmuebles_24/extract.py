from playwright.sync_api import sync_playwright
from playwright.async_api import async_playwright, Playwright
import time
import utils
import json


BASE_URL = "https://www.inmuebles24.com"


def run(playright, url):
    browser = playright.chromium.launch(
        headless=False,
        args=[
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
            "--disable-infobars",
            "--disable-dev-shm-usage",
            "--disable-blink-features",
            "--disable-extensions",
        ],
    )
    context = browser.new_context()
    page = context.new_page()

    page.route("**/*.{png,jpg,jpeg}", lambda route: route.abort())
    page.goto(url, wait_until="domcontentloaded")

    time.sleep(2)

    pages_count = 1
    items = []

    while True:
        time.sleep(2)

        links = page.locator(
            "div.postingsList-module__postings-container "
            "div.postingCardLayout-module__posting-card-layout"
        ).all()

        for link in links:
            p = browser.new_page(base_url=BASE_URL)
            url = link.get_attribute("data-to-posting")

            if url and url is not None:
                p.route("**/*.{png,jpg,jpeg}", lambda route: route.abort())
                p.goto(url, wait_until="domcontentloaded")
            else:
                p.close()

            json_data = (
                p.locator("script[type='application/ld+json']")
                .locator("nth=-1")
                .text_content()
            )
            try:
                data = json.loads(json_data)
                item = {}
                price = utils.extract_numbers(
                    p.query_selector(".price-value span span").text_content()
                )
                item = get_data(data, price, BASE_URL + url)
                items.append(item)
            except json.decoder.JSONDecodeError:
                print("Item skkipped due to JSON decode error")
                continue
            p.close()

        button_next = page.query_selector("a[data-qa='PAGING_NEXT']")

        if button_next:
            pages_count += 1
            page.click("a[data-qa='PAGING_NEXT']")
        else:
            print(f"Navigated {pages_count} pages ")
            break

    context.close()
    browser.close()

    return items


def get_data(data, price, url):
    item = {}

    item["price"] = price
    item["rooms"] = data.get("numberOfRooms")
    item["size"] = data.get("floorSize", {}).get("value")
    item["bathrooms"] = data.get("numberOfBathroomsTotal")

    item["locality"] = data.get("address", {}).get("addressLocality")
    item["region"] = data.get("address", {}).get("addressRegion")
    item["address"] = data.get("address", {}).get("streetAddress")

    item["phone"] = data.get("telephone")

    item["url"] = url

    return item


def extract(url):

    with sync_playwright() as playright:
        items = run(playright, url)
        return items
