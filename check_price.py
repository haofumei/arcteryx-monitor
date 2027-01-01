import os
import smtplib
from email.message import EmailMessage
from playwright.sync_api import sync_playwright

URL = "https://arcteryx.com/us/en/shop/mens/strato-jacket-0564?_br_psugg_q=strato&search_type=top&search_term=strato&colour=17687"
EMAIL_USER = os.environ.get("EMAIL_USER")
EMAIL_PASS = os.environ.get("EMAIL_PASS")
TO_EMAIL = os.environ.get("TO_EMAIL")

# 用前缀匹配，避开会变的哈希和 isOnSale_false 状态
PRICE_SELECTOR = "[class*='Price_priceStyle']"

def send_email(subject, body):
    msg = EmailMessage()
    msg.set_content(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_USER
    msg["To"] = TO_EMAIL

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(EMAIL_USER, EMAIL_PASS)
        smtp.send_message(msg)

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page.goto(URL, wait_until="networkidle", timeout=60000)

        # 等价格元素加载出来再读，避免网页还没渲染完误报
        price_el = page.locator(PRICE_SELECTOR).first
        price_el.wait_for(state="visible", timeout=15000)
        price_text = price_el.inner_text().strip()
        print("当前抓到的价格:", price_text)

        if "$900" not in price_text:
            send_email(
                "🚨 Strato Jacket Black/Mongoose 降价提醒",
                f"当前价格已变为：{price_text}\n快去官网确认：\n{URL}"
            )
            print(f"已发送提醒邮件至 {TO_EMAIL}")
        else:
            print("仍为原价 $900，不发邮件")

        browser.close()

if __name__ == "__main__":
    main()
