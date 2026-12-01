"""用 Edge 的 CDP 协议登录线上站点，逐页截图。

## 为什么这么做

没有 puppeteer / playwright，但本机有 Edge，Edge 支持 `--remote-debugging-port`。
启动一个 headless 实例，通过 CDP（Chrome DevTools Protocol）直接驱动：

  1. POST /api/v1/auth/login 拿 JWT
  2. Runtime.evaluate 把 token 写进 localStorage 的 somna.token
  3. 逐路由 Page.navigate + Page.captureScreenshot

## 坑

  · headless 下必须先 Emulation.setDeviceMetricsOverride，否则截图按默认 800×600
  · 登录态靠 localStorage，写入后必须 reload 才生效（应用启动时才读 token）
  · 图表与过渡有动画，navigate 之后要等 2 秒以上再截，否则截到空图
  · 每个页面都要等 Page.loadEventFired，不能用固定 sleep 硬等首屏
"""

from __future__ import annotations

import asyncio
import base64
import json
import subprocess
import tempfile
import time
from pathlib import Path

import requests
import websockets

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
BASE = "http://1.14.122.94:8787"
OUT = Path(r"E:\ppt\Somna软著材料\shots")
PORT = 9222
WIDTH, HEIGHT = 1650, 985

ROUTES = [
    ("login", "/", False, "登录页"),
    ("dashboard", "/", True, "概览"),
    ("agent", "/agent", True, "智能体"),
    ("scenes", "/scenes", True, "VR 场景库"),
    ("audio", "/audio", True, "音乐与音景"),
    ("composer", "/composer", True, "会话编排"),
    ("live", "/live", True, "实时会话"),
    ("metrics", "/metrics", True, "数据报告"),
    ("devices", "/devices", True, "设备接入"),
    ("settings", "/settings", True, "设置"),
]


def login() -> str:
    r = requests.post(
        f"{BASE}/api/v1/auth/login",
        json={"email": "gu@somna.app", "password": "somna2026"},
        timeout=20,
    )
    r.raise_for_status()
    return r.json()["token"]


def start_edge(profile: Path) -> subprocess.Popen:
    args = [
        EDGE,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--no-first-run",
        "--no-default-browser-check",
        f"--remote-debugging-port={PORT}",
        f"--user-data-dir={profile}",
        f"--window-size={WIDTH},{HEIGHT}",
        "about:blank",
    ]
    return subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def wait_debugger(timeout: float = 25.0) -> str:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            r = requests.get(f"http://127.0.0.1:{PORT}/json/list", timeout=2)
            for target in r.json():
                if target.get("type") == "page" and target.get("webSocketDebuggerUrl"):
                    return target["webSocketDebuggerUrl"]
        except requests.RequestException:
            pass
        time.sleep(0.4)
    raise RuntimeError("CDP 调试端口没起来")


class Cdp:
    def __init__(self, ws):
        self.ws = ws
        self.id = 0

    async def send(self, method: str, **params):
        self.id += 1
        await self.ws.send(json.dumps({"id": self.id, "method": method, "params": params}))
        while True:
            msg = json.loads(await self.ws.recv())
            if msg.get("id") == self.id:
                if "error" in msg:
                    raise RuntimeError("%s 失败：%s" % (method, msg["error"]))
                return msg.get("result", {})

    async def evaluate(self, expr: str):
        return await self.send("Runtime.evaluate", expression=expr, awaitPromise=True)


async def shoot(cdp: Cdp, route: str, token: str | None, path: Path) -> None:
    await cdp.send("Page.navigate", url=BASE + route)
    await asyncio.sleep(0.6)
    if token:
        await cdp.evaluate(
            "localStorage.setItem('somna.token', %s); location.reload();" % json.dumps(token)
        )
        await asyncio.sleep(2.4)
    else:
        await cdp.evaluate("localStorage.removeItem('somna.token');")
        await asyncio.sleep(0.4)
    await asyncio.sleep(1.2)      # 等图表与过渡动画
    res = await cdp.send("Page.captureScreenshot", format="png", captureBeyondViewport=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(base64.b64decode(res["data"]))


async def main_async() -> None:
    token = login()
    print("  拿到令牌（%d 字符）" % len(token))

    with tempfile.TemporaryDirectory() as tmp:
        proc = start_edge(Path(tmp))
        try:
            ws_url = wait_debugger()
            async with websockets.connect(ws_url, max_size=40 * 1024 * 1024) as ws:
                cdp = Cdp(ws)
                await cdp.send("Page.enable")
                await cdp.send("Runtime.enable")
                await cdp.send(
                    "Emulation.setDeviceMetricsOverride",
                    width=WIDTH, height=HEIGHT, deviceScaleFactor=1, mobile=False,
                )

                # 先清掉登录态，截登录页
                await cdp.send("Page.navigate", url=BASE + "/")
                await asyncio.sleep(1.0)
                await cdp.evaluate("localStorage.removeItem('somna.token'); location.reload();")
                await asyncio.sleep(2.0)
                res = await cdp.send("Page.captureScreenshot", format="png")
                OUT.mkdir(parents=True, exist_ok=True)
                (OUT / "login.png").write_bytes(base64.b64decode(res["data"]))
                print("  ✓ 登录页")

                for key, route, need_auth, label in ROUTES:
                    if key == "login":
                        continue
                    await shoot(cdp, route, token, OUT / f"{key}.png")
                    print("  ✓ %s（%s）" % (label, route))
        finally:
            proc.terminate()


if __name__ == "__main__":
    asyncio.run(main_async())
