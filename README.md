# 实验11 Playwright 实践（三）—— 反爬检测与浏览器隐身

大数据采集与处理 · 实验11（参考书实践11）—— 分析 bot.sannysoft.com 反爬检测项，用 playwright-stealth 与手动指纹伪装绕过检测，并结合随机延时与人类行为模拟。

## 实验内容与结果

| 任务 | 内容 | 关键 API / 配置 | 运行结果 |
|---|---|---|---|
| 任务1 | 反爬检测基线（未隐身） | `sync_playwright()`、直连访问 bot.sannysoft.com | `navigator.webdriver=True`，11 个检测项中 `WebDriver (New)` 标记 **present (failed)**，1 行 failed |
| 任务2 | playwright-stealth 2.x 隐身 | `with Stealth(...).use_sync(p):` | `webdriver=False`，`WebDriver (New)` 变为 **missing (passed)**，0 failed；对比基线变化 4 行（含 WebGL 被替换为 Intel Inc.） |
| 任务3 | 手动指纹与请求头伪装 | `new_context(viewport/screen/locale/user_agent)`、`set_extra_http_headers()`、`add_init_script()` 改写 `Navigator.prototype.webdriver` | 0 failed，`webdriver=False` 且 `hasOwnProperty=False`；UA 为 Chrome/131 但实际 `sec-ch-ua` 仍为 Chromium 161（UA 与 Client Hints 不一致） |
| 任务4 | 随机延时 + 人类行为模拟 + 综合隐身 | `random_delay()`、`human_mouse_move()`（15~30 步插值）、`human_scroll()`、`press_sequentially(delay=80~160ms)`，叠加 Stealth + UA + 指纹 | 本地页输入 19 字符耗时 1.83s；sannysoft 综合访问 0 failed（11 行全部通过） |

## 运行方式

```bash
# 1. 安装依赖与 Chromium 内核（国内可指定镜像源）
python -m pip install -r requirements.txt
set PLAYWRIGHT_BROWSERS_PATH=D:/ms-playwright
set PLAYWRIGHT_DOWNLOAD_HOST=https://npmmirror.com/mirrors/playwright/
python -m playwright install chromium

# 2. 依次运行 4 个任务脚本（项目根目录）
python task1_baseline.py
python task2_stealth.py
python task3_fingerprint.py
python task4_human_behavior.py
```

说明：bot.sannysoft.com 访问较慢（可达 40s 以上），脚本已使用 `wait_until="commit"` + 长超时 + 屏蔽站内 yandex 统计请求，并优先直连以提速。任务1~3 为有头模式便于对照，运行前请保持桌面可见。各脚本运行输出保存到 `data/task*_output.txt`。

## 文件说明

- `task1_baseline.py`：未隐身基线自检与 sannysoft 检测表读取
- `task2_stealth.py`：playwright-stealth 2.x 隐身与前后对比
- `task3_fingerprint.py`：UA / viewport / screen / locale / 请求头 / `webdriver` 属性伪装
- `task4_human_behavior.py`：随机延时、鼠标轨迹、随机滚动、逐字符输入与综合访问
- `human_demo.html`：本地行为演示页
- `pw_util.py`：公共辅助（代理、带重试的 goto、sannysoft 打开与检测表读取）
- `gen_screenshots.py`：把真实代码与运行输出渲染为报告截图
- `data/`：4 个任务的输出日志与 4 份检测结果 CSV（baseline / stealth / fingerprint / combined）
- `screenshots/`：4 张报告截图与 sannysoft 检测表原图
- `大数据采集与处理实验报告-11-已完成.docx`：填写完成的实验报告
- `作业提交说明.txt`：提交说明

## 环境

Python 3.13.14 + playwright 1.66.1 + playwright-stealth 2.0.3 + Chromium 161.0.8219.4，Windows 11。
