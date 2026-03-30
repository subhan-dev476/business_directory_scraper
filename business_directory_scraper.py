from playwright.sync_api import sync_playwright
from datetime import datetime
import csv
import logging
import random
import time


logging.basicConfig(
    filename="error.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

filename = f"Business_Data_{datetime.now().strftime('%y_%m_%d')}.csv"


def scrap_business(page, base_url, max_pages=2):
    all_business = []
    seen = set()
    page_num = 1

    while True:
        try:
        
            if page_num > max_pages:
                print("Demo limit reached, stopping scrape")
                break


            url = base_url if page_num == 1 else f"{base_url}&page={page_num}"
            print(f"Opening page {page_num}: {url}")
            page.goto(url)

            time.sleep(random.uniform(2, 4))

            if "captcha" in page.content().lower():
                print("Blocked by website (CAPTCHA)")
                break

        
            page.wait_for_selector(".result", timeout=5000)
            results = page.query_selector_all(".result")

            if not results:
                print("No results found, stopping")
                break

    
            page.mouse.wheel(0, 2000)
            time.sleep(random.uniform(1, 2))

            for r in results:
                try:
                    name_t = r.query_selector(".business-name")
                    business_name = name_t.inner_text().strip() if name_t else "Not Available"

                    num_t = r.query_selector(".phone")
                    phone_number = num_t.inner_text().strip() if num_t else "Not Available"

                
                    unique_key = (business_name, phone_number)
                    if unique_key in seen:
                        continue
                    seen.add(unique_key)

                    street_t = r.query_selector(".street-address")
                    local_t = r.query_selector(".locality")

                    street_address = street_t.inner_text().strip() if street_t else "Not Available"
                    local_address = local_t.inner_text().strip() if local_t else "Not Available"

                    web_t = r.query_selector(".track-visit-website")
                    website_url = web_t.get_attribute("href") if web_t else "Not Available"

                    all_business.append({
                        "Business Name": business_name,
                        "Phone Number": phone_number,
                        "Street Address": street_address,
                        "Local Address": local_address,
                        "Website URL": website_url
                    })

                except Exception as e:
                    logging.error(f"Record error: {e}")
                    continue

            print(f"Page {page_num} scraped successfully")

            page_num += 1
            time.sleep(random.uniform(3, 6))

        except Exception as e:
            logging.error(f"Page error (page {page_num}): {e}")
            print(f"Error on page {page_num}, stopping...")
            break

    return all_business


def save_to_csv(data):
    if not data:
        print("No data to save")
        return

    headers = data[0].keys()

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(data)

    print("CSV file saved successfully")


def main():
    base_url = "https://www.yellowpages.com/search?search_terms=restaurants+new+york&geo_location_terms=Los+Angeles%2C+CA"

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            channel="chrome",
            args=["--start-maximized"]
        )

        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 800}
        )

        page = context.new_page()

        print("Starting scraper...")

        data = scrap_business(page, base_url)

        print(f"Total businesses scraped: {len(data)}")

        save_to_csv(data)

        browser.close()

        print("Scraping completed")


if __name__ == "__main__":
    main()