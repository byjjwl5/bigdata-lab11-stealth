# -*- coding: utf-8 -*-
"""实验11 公共辅助：内核目录、代理/直连两种启动、sannysoft 检测页加载。"""
import os
import time

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", r"D:/ms-playwright")

PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or ""
SANNY_URL = "https://bot.sannysoft.com/"


def launch(p, headless=True, direct=False, **kwargs):
    """启动 Chromium。

    direct=True 时不走代理（sannysoft 直连更快）；否则如环境配置了代理则走同一代理。
    """
    opts = dict(headless=headless)
    if PROXY and not direct:
        opts["proxy"] = {"server": PROXY}
    opts.update(kwargs)
    return p.chromium.launch(**opts)


def goto(page, url, attempts=4, **kwargs):
    """带重试的 page.goto。"""
    last = None
    for i in range(1, attempts + 1):
        try:
            kwargs.setdefault("timeout", 60000)
            kwargs.setdefault("wait_until", "domcontentloaded")
            return page.goto(url, **kwargs)
        except Exception as e:
            last = e
            print(f"  第 {i} 次访问失败：{type(e).__name__}，{str(e).splitlines()[0][:80]}，重试...")
            time.sleep(2)
    raise last


def open_sannysoft(page, timeout=180000):
    """打开 bot.sannysoft.com：该站很慢，用 commit + 等 table 出现，并屏蔽统计脚本。"""
    page.route("**/*yandex*", lambda route: route.abort())
    page.goto(SANNY_URL, wait_until="commit", timeout=timeout)
    page.wait_for_selector("table", timeout=timeout)
    page.wait_for_timeout(1500)


def read_rows(page, table_index=0):
    """读取检测页某张表的所有行，返回 [(检测项, 结果), ...]"""
    rows = []
    trs = page.locator("table").nth(table_index).locator("tr")
    for i in range(trs.count()):
        cells = [c.strip() for c in trs.nth(i).locator("td,th").all_inner_texts()]
        cells = [c.replace("\n", " ").strip() for c in cells]
        if cells and cells[0] and cells[0] != "Test Name":
            rows.append((cells[0], cells[1] if len(cells) > 1 else ""))
    return rows
