"""허용된 카페 게시글을 한 건씩 읽는다. 로그인 정보는 저장하지 않는다."""
import csv
import sys


def read_article(driver):
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.support.ui import WebDriverWait

    wait = WebDriverWait(driver, 15)
    wait.until(EC.frame_to_be_available_and_switch_to_it("cafe_main"))
    try:
        title = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "h3.title_text"))).text
        body = ""
        for selector in ("div.se-module.se-module-text", "div.ContentRenderer", "div.scrap_added"):
            parts = driver.find_elements(By.CSS_SELECTOR, selector)
            if parts:
                body = " ".join(part.text for part in parts)
                break
        comments = driver.find_elements(By.CSS_SELECTOR, "span.text_comment")
        return title, body, " ".join(item.text for item in comments)
    finally:
        driver.switch_to.default_content()


if __name__ == "__main__":
    from selenium import webdriver
    from urllib.parse import urlparse

    with webdriver.Chrome() as driver, open("posts.csv", "x", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["title", "body", "comment"])
        for url in sys.argv[1:]:
            parsed = urlparse(url)
            if parsed.scheme != "https" or parsed.hostname != "cafe.naver.com":
                raise ValueError("네이버 카페 HTTPS 게시글 주소를 입력하세요.")
            driver.get(url)
            writer.writerow(read_article(driver))
