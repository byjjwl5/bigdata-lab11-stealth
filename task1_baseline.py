# -*- coding: utf-8 -*-
"""任务一：反爬检测原理分析（未隐身基线）
用默认 Playwright 启动 Chromium 访问 https://bot.sannysoft.com/，
记录 navigator.webdriver、UA 等特征以及检测页各行的判定结果，作为后续对比基线。
"""
import csv
import os
import pw_util
from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
SHOT = os.path.join(BASE, "screenshots")
os.makedirs(DATA, exist_ok=True)

with sync_playwright() as p:
    browser = pw_util.launch(p, headless=False, direct=True)   # 有头模式，未做任何隐身
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    pw_util.open_sannysoft(page)

    print("=" * 72)
    print("任务一：反爬检测原理分析 —— 未隐身基线（bot.sannysoft.com）")
    print("=" * 72)
    print("页面标题：", page.title(), "| URL：", page.url)
    print("navigator.webdriver =", page.evaluate("navigator.webdriver"))
    print("navigator.userAgent =", page.evaluate("navigator.userAgent"))
    print("navigator.languages =", page.evaluate("navigator.languages"))
    print("navigator.platform  =", page.evaluate("navigator.platform"))
    print("window.chrome       =", page.evaluate("typeof window.chrome"))

    rows = pw_util.read_rows(page, 0)
    print("-" * 72)
    print("检测结果（第一张表）：")
    for k, v in rows:
        print(f"  {k:<34} {v}")

    # 统计失败项
    failed = [(k, v) for k, v in rows if "failed" in v.lower()]
    print("-" * 72)
    print(f"检测项共 {len(rows)} 行，标记 failed 的 {len(failed)} 行：", [k for k, _ in failed])

    # 保存基线结果
    csv_path = os.path.join(DATA, "sannysoft_baseline.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["检测项", "结果"])
        w.writerows(rows)
    page.screenshot(path=os.path.join(SHOT, "sannysoft_baseline.png"), full_page=True)
    page.locator("table").first.screenshot(path=os.path.join(SHOT, "sannysoft_baseline_table.png"))
    print("已保存：", csv_path)
    print("结论：未隐身时 navigator.webdriver=True，WebDriver 行判为 present (failed)，")
    print("      同时 Headless/Chrome 等特征缺失被标记，页面已识别出自动化浏览器。")
    browser.close()
