#!/usr/bin/env python3
"""Build the 《意识前沿》 podcast RSS feed.

Mirrors build_jiangshu_feed.py: episodes are read from
content/yishixianfeng/<date>/index.md + audio.mp3, enclosures point at
raw.githubusercontent.com URLs of the committed audio files.

Series:
  yishixianfeng  中文（主 feed）  -> docs/podcast/yishixianfeng.xml

index.md episode format (same parser family as jiangshu):
  # <episode title>
  Date: YYYY-MM-DD
  Duration: M:SS
  Summary: <one-paragraph show notes>

节目定位：流传甚广的历史事件与超常说法，先过科学的检验，再过圣经的标准，
两头都验一验。封面 docs/podcast/cover-yishi.png（3000x3000，本线新建）。
"""
import os
import re
import html
from datetime import datetime, time
from email.utils import format_datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "https://raw.githubusercontent.com/Ezra-Zhao/ezra-content-hub/main"
PAGES = "https://ezrazhao.com"
LOCAL = ZoneInfo("America/Los_Angeles")

AUTHOR = "Guangyi Zhao"
EMAIL = "ezra777.zhao@gmail.com"

SERIES = "yishixianfeng"
FNAME = "yishixianfeng.xml"
TITLE = "意识前沿｜Guangyi Zhao"
DESC = ("意识前沿：Guangyi Zhao 的考据节目——流传甚广的历史事件与超常说法，"
        "先过科学的检验，再过圣经的标准，两头都验一验：灵魂出体、预知实验、"
        "濒死体验、双耳节拍……哪些站得住，哪些只是传说。"
        "关键词：意识、科学检验、信仰、超常现象。全部节目：https://ezrazhao.com/ "
        "同组节目：《每日灵修》《瓦器分享》《小憩片刻》也在本枢纽更新。")
KEYWORDS = "意识,科学,信仰,灵魂出体,濒死体验,超常现象"
COVER = "cover-yishi.png"


def parse_episode(ep_dir):
    d = os.path.join(ROOT, "content", SERIES, ep_dir)
    md_path = os.path.join(d, "index.md")
    au_path = os.path.join(d, "audio.mp3")
    if not (os.path.exists(md_path) and os.path.exists(au_path)):
        return None
    text = open(md_path, encoding="utf-8").read()
    m = re.search(r"^#\s+(.+)$", text, re.M)
    title = m.group(1).strip() if m else ep_dir
    date_m = re.search(r"^Date:\s*(\d{4}-\d{2}-\d{2})", text, re.M)
    date_s = date_m.group(1) if date_m else ep_dir
    dur = re.search(r"^Duration:\s*([0-9:]+)", text, re.M)
    summ = re.search(r"^Summary:\s*(.+)$", text, re.M)
    pub = datetime.combine(
        datetime.strptime(date_s, "%Y-%m-%d").date(), time(20, 0), tzinfo=LOCAL
    )
    return {
        "title": title,
        "desc": summ.group(1).strip() if summ else title,
        "pub": pub,
        "url": RAW + "/content/" + SERIES + "/" + ep_dir + "/audio.mp3",
        "size": os.path.getsize(au_path),
        "guid": SERIES + "-" + ep_dir,
        "duration": dur.group(1) if dur else "",
    }


def main():
    base = os.path.join(ROOT, "content", SERIES)
    eps = []
    if os.path.isdir(base):
        for ep_dir in sorted(os.listdir(base)):
            ep = parse_episode(ep_dir)
            if ep:
                eps.append(ep)
    eps.sort(key=lambda e: e["pub"], reverse=True)
    items = []
    for ep in eps:
        dur_xml = ""
        if ep["duration"]:
            dur_xml = ("\n      <itunes:duration>" + ep["duration"]
                       + "</itunes:duration>")
        items.append(
            "    <item>\n"
            "      <title>" + html.escape(ep["title"]) + "</title>\n"
            "      <description>" + html.escape(ep["desc"])
            + "</description>\n"
            "      <pubDate>" + format_datetime(ep["pub"]) + "</pubDate>\n"
            "      <guid isPermaLink=\"false\">" + ep["guid"] + "</guid>\n"
            "      <enclosure url=\"" + ep["url"] + "\" length=\""
            + str(ep["size"]) + "\" type=\"audio/mpeg\"/>" + dur_xml + "\n"
            "    </item>"
        )
    cover_url = PAGES + "/podcast/" + COVER
    feed = (
        "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
        "<rss version=\"2.0\" xmlns:itunes=\"http://www.itunes.com/dtds/podcast-1.0.dtd\" "
        "xmlns:atom=\"http://www.w3.org/2005/Atom\">\n"
        "  <channel>\n"
        "    <title>" + html.escape(TITLE) + "</title>\n"
        "    <link>" + PAGES + "/</link>\n"
        "    <atom:link href=\"" + PAGES + "/podcast/" + FNAME
        + "\" rel=\"self\" type=\"application/rss+xml\"/>\n"
        "    <description>" + html.escape(DESC) + "</description>\n"
        "    <language>zh-CN</language>\n"
        "    <itunes:author>" + AUTHOR + "</itunes:author>\n"
        "    <itunes:owner>\n"
        "      <itunes:name>" + AUTHOR + "</itunes:name>\n"
        "      <itunes:email>" + EMAIL + "</itunes:email>\n"
        "    </itunes:owner>\n"
        "    <itunes:image href=\"" + cover_url + "\"/>\n"
        "    <image>\n"
        "      <url>" + cover_url + "</url>\n"
        "      <title>" + html.escape(TITLE) + "</title>\n"
        "      <link>" + PAGES + "/</link>\n"
        "    </image>\n"
        "    <itunes:category text=\"History\"/>\n"
        "    <itunes:keywords>" + html.escape(KEYWORDS) + "</itunes:keywords>\n"
        "    <itunes:explicit>false</itunes:explicit>\n"
        + ("\n".join(items) + "\n" if items else "")
        + "  </channel>\n</rss>\n"
    )
    out = os.path.join(ROOT, "docs", "podcast", FNAME)
    with open(out, "w", encoding="utf-8") as f:
        f.write(feed)
    print(f"{SERIES}: {len(eps)} episodes -> {out}")


if __name__ == "__main__":
    main()
