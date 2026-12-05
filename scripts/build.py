#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
家庭版影视订阅 · 自动更新脚本
工作原理：抓取作者的原始订阅 → 按下面的规则删站 → 写成 easytv.json
跑在 GitHub Actions 上，每天一次，仓库里的 easytv.json 就是你的固定地址。

要改规则，只动下面四个列表，别的不碰。
"""

import json
import os
import sys
import urllib.request

# ── 1. 上游地址 ────────────────────────────────────────────────
UPSTREAM = os.environ.get("UPSTREAM_URL", "https://15318.kstore.space/easytv.jpg")
# 上游对 User-Agent 做了风控，普通浏览器 UA 会返回 "access denied"，
# 必须带这个 UA，别改成 Mozilla 开头的。
UPSTREAM_UA = "okhttp/3.12.0"

# ── 2. 按关键词删（站点名里包含任一词就删） ────────────────────
DROP_KEYWORDS = [
    "磁力",     # 磁力站，内容完全不可控
    "网盘",     # 网盘站（夸克/UC 这类，内容为用户上传）
    "云盘",     # 同上（百度/阿里/光鸭/天翼/123 等）
    "短剧",     # 短剧站擦边内容多
    "朝鲜族",   # 非家庭向资源
    "动漫",     # 动漫聚合站，容易夹带里番
]

# ── 3. 按 key 精确删（关键词删不干净的，单独列） ───────────────
# 这些是原订阅里的第三方影视聚合站，我手工剔掉的那批。
DROP_KEYS = [
    "可可影视", "VIP兔", "厂长影视", "金牌影视", "骚火影视",
    "看剧", "懂片", "星辰影视", "瓜子影视",
    "爱看机器人", "1905",
]

# ── 4. 强制保留（即使命中上面的规则也留下） ────────────────────
FORCE_KEEP = ["配置中心"]

# ── 5. 内容侧兜底：站点名或配置里出现这些词，直接删 ─────────────
ADULT_WORDS = ["伦理", "里番", "福利", "无码", "激情", "嫩模", "探花", "写真", "色情", "成人"]


OUT_FILE = "easytv.json"
MIN_EXPECTED = 30  # 少于这个数就判定上游异常，不覆盖旧文件


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UPSTREAM_UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
    return json.loads(raw.decode("utf-8-sig", errors="replace"))


def purge(data):
    sites = data.get("sites") or []
    kept, dropped = [], []
    for s in sites:
        name = str(s.get("name", ""))
        key = str(s.get("key", ""))
        blob = json.dumps(s, ensure_ascii=False)

        if key in FORCE_KEEP:
            kept.append(s)
            continue
        if key in DROP_KEYS:
            dropped.append((name, "名单"))
            continue
        if any(w in name for w in DROP_KEYWORDS):
            dropped.append((name, "关键词"))
            continue
        if any(w in blob for w in ADULT_WORDS):
            dropped.append((name, "成人词"))
            continue
        kept.append(s)
    data["sites"] = kept
    return kept, dropped


def main():
    try:
        data = fetch(UPSTREAM)
    except Exception as e:
        print(f"[失败] 抓取上游出错：{e}")
        return 1

    sites = data.get("sites") or []
    if len(sites) < MIN_EXPECTED:
        print(f"[失败] 上游只返回 {len(sites)} 个站点，格式可疑，保留旧文件")
        return 1

    kept, dropped = purge(data)
    if len(kept) < MIN_EXPECTED:
        print(f"[失败] 过滤后只剩 {len(kept)} 个站，疑似规则误伤，保留旧文件")
        return 1

    tmp = OUT_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, OUT_FILE)

    print(f"上游 {len(sites)} 个站点 → 保留 {len(kept)} 个，删除 {len(dropped)} 个")
    if dropped:
        print("删除明细：")
        for name, why in dropped:
            print(f"  - {name}（{why}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
