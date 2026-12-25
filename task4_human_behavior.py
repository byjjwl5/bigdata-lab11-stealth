# -*- coding: utf-8 -*-
"""任务四：随机延时与人类行为模拟 + 综合隐身实践
第一部分：在本地页面演示 random_delay / human_mouse_move / human_scroll / human_type
          （press_sequentially 的 delay 单位是毫秒，本身就是逐字符间隔）。
第二部分：把 Stealth 2.x + 手动指纹伪装 + 随机延时 + 鼠标/滚动行为组合起来，
          访问 bot.sannysoft.com，验证是否通过检测，并把检测结果提取保存为 CSV。
"""
import csv
import os
import random
import time
import pw_util
from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
SHOT = os.path.join(BASE, "screenshots")
LOCAL_URL = "file:///" + os.path.join(BASE, "human_demo.html").replace("\\", "/")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def random_delay(page, lo=1.0, hi=3.0, label=""):
    ms = random.uniform(lo, hi) * 1000
    print(f"  [延时] {label:<10} {ms / 1000:.2f} 秒")
    page.wait_for_timeout(ms)


def human_mouse_move(page):
    x, y = random.randint(100, 900), random.randint(100, 600)
    steps = random.randint(15, 30)
    page.mouse.move(x, y, steps=steps)
    print(f"  [鼠标] 移动到 ({x}, {y})，分 {steps} 步插值完成")


def human_scroll(page, times=3):
    for i in range(times):
        dy = random.randint(200, 600)
        page.mouse.wheel(0, dy)
        wait_ms = random.randint(300, 900)
        print(f"  [滚动] 第 {i + 1} 次向下滚动 {dy}px，停顿 {wait_ms}ms")
        page.wait_for_timeout(wait_ms)


def human_type(locator, text):
    locator.click()
    delay = int(random.uniform(80, 160))
    t0 = time.time()
    locator.press_sequentially(text, delay=delay)
    cost = time.time() - t0
    print(f"  [输入] 逐字符输入「{text}」，每字符间隔 {delay}ms，共 {len(text)} 字符，耗时 {cost:.2f} 秒")


# ==================== 第一部分：本地页面行为演示 ====================
print("=" * 74)
print("任务四：随机延时与人类行为模拟 —— 第一部分：本地页面行为演示")
print("=" * 74)
with sync_playwright() as p:
    browser = pw_util.launch(p, headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    page.goto(LOCAL_URL, wait_until="domcontentloaded")
    random_delay(page, 1.0, 2.0, "加载后")
    human_mouse_move(page)
    human_type(page.locator("#search"), "Playwright 反爬隐身综合实践")
    print("  输入框当前值：", page.locator("#search").input_value())
    human_scroll(page, 2)
    print("  结论：延时随机、鼠标插值移动、逐字符输入都带随机节奏，不再是机械的固定间隔。")
    browser.close()

# ==================== 第二部分：综合隐身访问检测页 ====================
print("\n" + "=" * 74)
print("任务四：第二部分：Stealth + 指纹伪装 + 随机延时 综合实践（bot.sannysoft.com）")
print("=" * 74)

stealth = Stealth(
    navigator_languages_override=("zh-CN", "zh"),
    webgl_vendor=False,       # 有头模式保留真实显卡信息
    chrome_runtime=True,      # 补齐 window.chrome
)
with stealth.use_sync(sync_playwright()) as p:
    browser = p.chromium.launch(headless=False)          # 直连，有头
    context = browser.new_context(
        user_agent=UA,
        locale="zh-CN",
        viewport={"width": 1920, "height": 1080},
        screen={"width": 1920, "height": 1080},
        extra_http_headers={"Accept-Language": "zh-CN,zh;q=0.9"},
    )
    page = context.new_page()
    page.route("**/*yandex*", lambda route: route.abort())
    page.goto(pw_util.SANNY_URL, wait_until="commit", timeout=180000)
    page.wait_for_selector("table", timeout=180000)

    random_delay(page, 1.5, 3.0, "页面加载后")
    human_mouse_move(page)
    human_scroll(page, 2)
    page.wait_for_timeout(1000)

    print("-" * 74)
    print("隐身自检：")
    print("  navigator.webdriver           =", page.evaluate("navigator.webdriver"))
    print("  hasOwnProperty(webdriver)     =", page.evaluate("Object.prototype.hasOwnProperty.call(navigator, 'webdriver')"))
    print("  navigator.languages           =", page.evaluate("navigator.languages"))
    print("  navigator.userAgent           =", page.evaluate("navigator.userAgent"))
    print("  navigator.plugins.length      =", page.evaluate("navigator.plugins.length"))
    print("  window.chrome                 =", page.evaluate("typeof window.chrome"))

    rows = pw_util.read_rows(page, 0)
    print("-" * 74)
    print("检测结果（第一张表）：")
    for k, v in rows:
        print(f"  {k:<34} {v}")
    failed = [(k, v) for k, v in rows if "failed" in v.lower()]
    print("-" * 74)
    print(f"检测项共 {len(rows)} 行，标记 failed 的 {len(failed)} 行：", failed or "无")
    print("检测结论：", "通过（未出现 failed）" if not failed else "未通过")

    # 提取检测数据保存为 CSV
    out_csv = os.path.join(DATA, "sannysoft_combined.csv")
    with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["检测项", "结果"])
        w.writerows(rows)
    page.screenshot(path=os.path.join(SHOT, "sannysoft_combined.png"), full_page=True)
    page.locator("table").first.screenshot(path=os.path.join(SHOT, "sannysoft_combined_table.png"))
    print("检测数据已保存：", out_csv)
    browser.close()
