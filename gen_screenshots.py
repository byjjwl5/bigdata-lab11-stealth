# -*- coding: utf-8 -*-
"""实验11：把各任务的真实代码、检测页表格截图与运行输出渲染为报告截图。"""
import os
import html
import pw_util
from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.abspath(__file__))
SHOT = os.path.join(BASE, "screenshots")


def read(p):
    return open(p, encoding="utf-8").read().rstrip()


PAGE_TPL = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:"Microsoft YaHei","Consolas",monospace;background:#eef1f6;padding:18px;width:1000px}}
.card{{background:#fff;border:1px solid #d5dbe5;border-radius:10px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.06)}}
.head{{background:linear-gradient(90deg,#1a5fb4,#3584e4);color:#fff;padding:11px 16px;font-size:16px;font-weight:bold}}
.head small{{font-weight:normal;font-size:12.5px;opacity:.92;margin-left:10px}}
.sub{{background:#eaf2fc;color:#264a7a;padding:6px 16px;font-size:12.5px;border-top:1px solid #d5dbe5;border-bottom:1px solid #d5dbe5}}
.code{{background:#fbfbfd;padding:12px 16px;font-family:Consolas,"Microsoft YaHei",monospace;font-size:12.3px;line-height:1.5;white-space:pre-wrap;color:#1f2328}}
.term{{background:#1e1e1e;color:#d6e2d6;padding:14px 16px;font-family:Consolas,"Microsoft YaHei",monospace;font-size:12.6px;line-height:1.62;white-space:pre-wrap}}
.imgbox{{padding:12px 16px;background:#f7f8fa}}
.imgbox img{{border:1px solid #cfd6e0;border-radius:6px;display:block;margin-right:12px}}
.row{{display:flex;align-items:flex-start;gap:16px}}
.col{{flex:1}}
</style></head><body>
<div class="card"><div class="head">{title}<small>{subtitle}</small></div>{body}</div>
</body></html>"""


def card(title, subtitle, parts):
    return PAGE_TPL.format(title=title, subtitle=subtitle, body="".join(parts))


def code_block(label, code):
    return f'<div class="sub">{label}</div><div class="code">{html.escape(code)}</div>'


def term_block(label, text):
    return f'<div class="sub">{label}</div><div class="term">{html.escape(text)}</div>'


def table_block(label, img, width, caption):
    return (f'<div class="sub">{label}</div><div class="imgbox">'
            f'<img src="{img}" style="width:{width}px">'
            f'<div style="font-size:12px;color:#5f6b7a;margin-top:6px">{caption}</div></div>')


tasks = [
    ("task1_baseline.py", "task1_output.txt", "sannysoft_baseline_table.png",
     "任务一：反爬检测原理分析（未隐身基线）",
     "bot.sannysoft.com · 默认 Playwright 有头模式，记录基线特征",
     "sannysoft_baseline_table.png 局部放大：WebDriver (New) 为 present (failed)"),
    ("task2_stealth.py", "task2_output.txt", "sannysoft_stealth_table.png",
     "任务二：playwright-stealth 2.x 配置与隐身前后对比",
     "Stealth(navigator_languages_override=('zh-CN','zh')).use_sync(sync_playwright())",
     "sannysoft_stealth_table.png 局部放大：隐身后全部 passed，无 failed 行"),
    ("task3_fingerprint.py", "task3_output.txt", "sannysoft_fingerprint_table.png",
     "任务三：浏览器指纹与请求头伪装",
     "UA / viewport / screen / locale / extra_http_headers / Navigator.prototype.webdriver",
     "sannysoft_fingerprint_table.png 局部放大：手动伪装后无 failed 行"),
    ("task4_human_behavior.py", "task4_output.txt", "sannysoft_combined_table.png",
     "任务四：随机延时与人类行为模拟 + 综合隐身实践",
     "random_delay / human_mouse_move / human_scroll / human_type + Stealth 综合",
     "sannysoft_combined_table.png 局部放大：综合隐身检测全部通过"),
]

targets = []
for i, (py, out, tabimg, title, sub, cap) in enumerate(tasks, 1):
    code = read(os.path.join(BASE, py))
    output = read(os.path.join(BASE, "data", out))
    parts = [code_block(py, code),
             table_block("检测页截图（" + tabimg + "）", tabimg, 430, cap),
             term_block("运行结果（控制台输出）", output)]
    open(os.path.join(SHOT, f"l11_s{i}.html"), "w", encoding="utf-8").write(card(title, sub, parts))
    targets.append((f"l11_s{i}.html", f"task{i}.png"))

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    for hname, pname in targets:
        pg = b.new_page(viewport={"width": 1040, "height": 900})
        pg.goto("file:///" + os.path.join(SHOT, hname).replace("\\", "/"))
        pg.wait_for_timeout(400)
        out = os.path.join(SHOT, pname)
        pg.screenshot(path=out, full_page=True)
        print("生成", pname, os.path.getsize(out), "字节")
        pg.close()
    b.close()
