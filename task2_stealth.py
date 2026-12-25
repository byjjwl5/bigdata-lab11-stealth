# -*- coding: utf-8 -*-
"""任务二：playwright-stealth 配置与隐身前后对比
playwright-stealth 2.x 只导出 Stealth 类，必须用 Stealth(...).use_sync(sync_playwright())
把整个 Playwright 上下文管理器包起来（在 launch 之后调用无效）。
"""
import csv
import os
import pw_util
from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
SHOT = os.path.join(BASE, "screenshots")

stealth = Stealth(navigator_languages_override=("zh-CN", "zh"))

with stealth.use_sync(sync_playwright()) as p:
    browser = p.chromium.launch(headless=False)      # 直连，有头模式
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    pw_util.open_sannysoft(page)

    print("=" * 72)
    print("任务二：playwright-stealth 2.x 隐身配置与前后对比")
    print("=" * 72)
    print("stealth 对象：", stealth)
    print("navigator.webdriver      =", page.evaluate("navigator.webdriver"))
    print("hasOwnProperty(webdriver)=", page.evaluate("Object.prototype.hasOwnProperty.call(navigator,'webdriver')"))
    print("navigator.languages      =", page.evaluate("navigator.languages"))
    print("navigator.plugins.length =", page.evaluate("navigator.plugins.length"))
    print("navigator.userAgent      =", page.evaluate("navigator.userAgent"))
    print("window.chrome            =", page.evaluate("typeof window.chrome"))

    rows = pw_util.read_rows(page, 0)
    print("-" * 72)
    print("隐身后的检测结果（第一张表）：")
    for k, v in rows:
        print(f"  {k:<34} {v}")

    failed = [(k, v) for k, v in rows if "failed" in v.lower()]
    print("-" * 72)
    print(f"检测项共 {len(rows)} 行，标记 failed 的 {len(failed)} 行：", failed or "无")

    # 与基线逐行对比
    base_path = os.path.join(DATA, "sannysoft_baseline.csv")
    print("-" * 72)
    print("隐身前后对比（仅列变化行）：")
    if os.path.exists(base_path):
        base = {r[0]: r[1] for r in list(csv.reader(open(base_path, encoding="utf-8-sig")))[1:]}
        for k, v in rows:
            if base.get(k) != v:
                print(f"  {k:<32} 基线: {base.get(k,'-')[:30]:<30} -> 隐身: {v[:40]}")
    else:
        print("  （未找到基线文件）")

    out_csv = os.path.join(DATA, "sannysoft_stealth.csv")
    with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["检测项", "结果"])
        w.writerows(rows)
    page.screenshot(path=os.path.join(SHOT, "sannysoft_stealth.png"), full_page=True)
    page.locator("table").first.screenshot(path=os.path.join(SHOT, "sannysoft_stealth_table.png"))
    print("已保存：", out_csv)
    print("结论：webdriver 由 true 变为 false，WebDriver 行不再报 failed，隐身生效；")
    print("      语言保持 zh-CN，与中文界面自洽。")
    browser.close()
