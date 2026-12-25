# -*- coding: utf-8 -*-
"""任务三：浏览器指纹与请求头伪装
不依赖 stealth 插件，手动完成四项伪装并保证彼此自洽：
  ① User-Agent  → new_context(user_agent=...)
  ② 视口与屏幕  → viewport / screen 均为 1920x1080
  ③ 语言        → locale="zh-CN"
  ④ 请求头      → set_extra_http_headers(Accept-Language=...)
  ⑤ webdriver   → add_init_script 只覆盖 Navigator.prototype（不能写实例，否则被 hasOwnProperty 识破）
"""
import csv
import os
import pw_util
from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
SHOT = os.path.join(BASE, "screenshots")

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

with sync_playwright() as p:
    browser = pw_util.launch(p, headless=False, direct=True)
    context = browser.new_context(
        user_agent=UA,
        locale="zh-CN",
        viewport={"width": 1920, "height": 1080},
        screen={"width": 1920, "height": 1080},
    )
    context.set_extra_http_headers({
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Referer": "https://www.baidu.com/",
    })
    # 正确：只覆盖原型，不新增实例自有属性
    context.add_init_script(
        'Object.defineProperty(Navigator.prototype, "webdriver", {get: () => false});')
    page = context.new_page()

    # 抓取主文档实际发出的请求头，验证伪装是否真的生效
    sent = {}
    page.on("request", lambda req: sent.update(req.headers) if req.is_navigation_request() else None)

    pw_util.open_sannysoft(page)

    print("=" * 72)
    print("任务三：浏览器指纹与请求头伪装（手动配置，不依赖 stealth 插件）")
    print("=" * 72)
    print("设置项：UA=Chrome/131.0.0.0 (Win64)  viewport=1920x1080  screen=1920x1080  locale=zh-CN")
    print("-" * 72)
    print("【页面内自检】")
    print("  navigator.userAgent          =", page.evaluate("navigator.userAgent"))
    print("  navigator.platform           =", page.evaluate("navigator.platform"))
    print("  navigator.languages          =", page.evaluate("navigator.languages"))
    print("  $(window).width x height     =", page.evaluate("[window.innerWidth, window.innerHeight]"))
    print("  screen.width x height        =", page.evaluate("[screen.width, screen.height]"))
    print("  navigator.webdriver          =", page.evaluate("navigator.webdriver"))
    print("  hasOwnProperty(webdriver)    =", page.evaluate("Object.prototype.hasOwnProperty.call(navigator, 'webdriver')"))

    print("-" * 72)
    print("【实际发出的请求头】")
    for k in ["user-agent", "accept-language", "referer", "sec-ch-ua"]:
        print(f"  {k:<16}: {sent.get(k, '(未发送)')[:110]}")

    rows = pw_util.read_rows(page, 0)
    print("-" * 72)
    print("【检测结果】")
    for k, v in rows:
        print(f"  {k:<34} {v}")
    failed = [(k, v) for k, v in rows if "failed" in v.lower()]
    print("-" * 72)
    print(f"检测项共 {len(rows)} 行，标记 failed 的 {len(failed)} 行：", failed or "无")
    print("说明：webdriver 只覆盖原型，hasOwnProperty 为 False，检测方看不出实例属性被改写；")
    print("      UA 为 Chrome/131，与 zh-CN 语言、1920x1080 分辨率、Win32 平台相互自洽。")

    out_csv = os.path.join(DATA, "sannysoft_fingerprint.csv")
    with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["检测项", "结果"])
        w.writerows(rows)
    page.screenshot(path=os.path.join(SHOT, "sannysoft_fingerprint.png"), full_page=True)
    page.locator("table").first.screenshot(path=os.path.join(SHOT, "sannysoft_fingerprint_table.png"))
    print("已保存：", out_csv)
    browser.close()
