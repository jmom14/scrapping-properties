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


async def run(playright, url):
    chrome = playright.chromium
    browser = await chrome.launch(headless=False)

    page = await browser.new_page()
    await page.set_extra_http_headers(
        {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
        }
    )
    await page.route("**/*.{png,jpg,jpeg}", lambda route: route.abort())
    await page.goto(url)
    await page.wait_for_selector("#root", timeout=10000)

    while True:
        links = await page.locator(
            "div.postingsList-module__postings-container "
            "div.postingCardLayout-module__posting-card-layout"
        ).all()

        for link in links[:1]:
            base_url = "https://www.inmuebles24.com"
            p = await browser.new_page(base_url=base_url)
            url = await link.get_attribute("data-to-posting")
            # full_url = f"{base_url}{url}"
            if url and url is not None:
                await p.route("**/*.{png,jpg,jpeg}", lambda route: route.abort())
                await p.goto(url)
            else:
                await p.close()

            json_data = (
                await p.locator("script[type='application/ld+json']")
                .locator("nth=-1")
                .text_content()
            )
            try:
                data = json.loads(json_data)
            except json.decoder.JSONDecodeError:
                print("Item skkipped due to JSON decode error")
                continue
            await p.close()

        button = page.locator("a[data-qa='PAGING_NEXT']")
        exist_next_page = await button.is_visible()

        if not exist_next_page:
            break
        else:
            box = await button.bounding_box()
            if box:
                center_x = box["x"] + box["width"] / 2
                center_y = box["y"] + box["height"] / 2
                # page.mouse.click(center_x, center_y)
                position = {"x": center_x, "y": center_y}
                await page.locator("a[data-qa='PAGING_NEXT']").click(position=position)
            # await page.get_by_role("button").click(force=True)

    await browser.close()


def get_data(data, url):
    item = {}
    # item["price"] = price

    item["rooms"] = data.get("numberOfRooms")
    item["size"] = data.get("floorSize", {}).get("value")
    item["bathrooms"] = data.get("numberOfBathroomsTotal")

    item["locality"] = data.get("address", {}).get("addressLocality")
    item["region"] = data.get("address", {}).get("addressRegion")
    item["address"] = data.get("address", {}).get("streetAddress")

    item["phone"] = data.get("telephone")

    item["url"] = url

    return item


async def extract(url):

    async with async_playwright() as playright:
        await run(playright, url)


# asyncio.run(main())


# import asyncio
# from playwright.async_api import async_playwright, Playwright

# async def run(playwright: Playwright):
#     chromium = playwright.chromium # or "firefox" or "webkit".
#     browser = await chromium.launch()
#     page = await browser.new_page()
#     await page.goto("http://example.com")
#     # other actions...
#     await browser.close()

# async def main():
#     async with async_playwright() as playwright:
#         await run(playwright)
# asyncio.run(main())
