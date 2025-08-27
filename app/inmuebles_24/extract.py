from playwright.sync_api import sync_playwright
from playwright.async_api import async_playwright, Playwright

import utils
import json

price_element_class = "postingPrices-module__price"
main_container_class = "postingsList-module__card-container"
location_element_class = "postingLocations-module__location-text"
address_element_class = "postingLocations-module__location-address"
new_page_container_element_class = "postingCard-module__posting-top"
extras_element_class = "postingMainFeatures-module__posting-main-features-block"

base_url = "https://www.inmuebles24.com"


def run(playright, url):
    chrome = playright.chromium
    browser = chrome.launch(headless=False)

    page = browser.new_page()
    page.set_extra_http_headers(
        {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
        }
    )
    page.route("**/*.{png,jpg,jpeg}", lambda route: route.abort())
    page.goto(url)
    page.wait_for_selector("#root", timeout=10000)

    while True:
        links = page.locator(
            "div.postingsList-module__postings-container "
            "div.postingCardLayout-module__posting-card-layout"
        ).all()

        for link in links:
            p = browser.new_page(base_url=base_url)
            url = link.get_attribute("data-to-posting")
            if url and url is not None:
                p.route("**/*.{png,jpg,jpeg}", lambda route: route.abort())
                p.goto(url)
            else:
                p.close()

            json_data = (
                p.locator("script[type='application/ld+json']")
                .locator("nth=-1")
                .text_content()
            )
            try:
                data = json.loads(json_data)
            except json.decoder.JSONDecodeError:
                print("Item skkipped due to JSON decode error")
                continue
            p.close()

        button = page.locator("a[data-qa='PAGING_NEXT']")
        exist_next_page = button.is_visible()

        if not exist_next_page:
            break
        else:
            box = button.bounding_box()
            if box:
                center_x = box["x"] + box["width"] / 2
                center_y = box["y"] + box["height"] / 2
                position = {"x": center_x, "y": center_y}
                page.locator("a[data-qa='PAGING_NEXT']").click(
                    position=position, force=True
                )

    browser.close()


def get_data(data, url):
    item = {}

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
        run(playright, url)
