import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

bg, ink, muted, teal, gold = "#081426", "#f5f8ff", "#abc0d6", "#4be6cf", "#ffb760"
data = json.loads(Path("summary.json").read_text())
rows = data["results"]


def canvas(w, h):
    global im, d
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)


def label(x, y, s, size, color=ink, bold=False):
    name = "DejaVuSans" + ("-Bold" if bold else "") + ".ttf"
    font = next(
        Path(p) / name
        for p in [
            "/usr/share/fonts/truetype/dejavu",
            "/usr/lib/python3/dist-packages/reportlab/fonts",
        ]
        if (Path(p) / name).exists()
    )
    f = ImageFont.truetype(str(font), size)
    assert x + d.textlength(s, font=f) < im.width, (s, x)
    d.text((x, y), s, font=f, fill=color, anchor="lt")


canvas(1600, 900)
label(90, 85, "[EMPIRICAL BENCHMARK]", 30, teal, True)
label(82, 207, "The Ten Prompts", 112, ink, True)
label(82, 342, "Both Filters Missed", 112, ink, True)
for i in range(180):
    a = math.sin(i * 0.14) ** 8
    h = round(6 + 105 * a * abs(math.cos(i * 0.72)))
    x = 90 + i * 8
    d.line((x, 627 - h, x, 627 + h), gold if i % 23 < 3 else teal, 4)
label(
    90,
    794,
    "deepset / prompt-injections     +     30,000 synthetic gateway records",
    34,
    muted,
)
im.save("cover_article.png")
canvas(1480, 850)
label(60, 50, "What changes when the traffic changes?", 52, ink, True)
label(
    62,
    139,
    "Words and character trigrams   /   Same training set and decision rule",
    28,
    muted,
)
for x, title in zip(
    [60, 355, 724, 1097], ["Screen", "Recall", "False positive rate", "P95 latency"]
):
    label(x, 233, title, 26, muted, True)
for i, r in enumerate(rows):
    y = 358 + (i // 2) * 238 + i % 2 * 72
    c = [teal, gold][i % 2]
    if i % 2 == 0:
        label(
            60,
            y - 60,
            ["HELD-OUT   /   116 PROMPTS", "SYNTHETIC   /   30,000 RECORDS"][i // 2],
            21,
            muted,
            True,
        )
    label(60, y, r["model"], 28, c, True)
    for x, k in zip([355, 724, 1097], ["recall", "fpr", "p95_us"]):
        v = r[k]
        t = k == "p95_us"
        z = v / max(a[k] for a in rows) if t else v
        d.rectangle((x, y + 6, x + 180, y + 21), "#233753")
        d.rectangle((x, y + 6, x + round(180 * z), y + 21), c)
        label(x + 196, y + 2, f"{v:.1f} µs" if t else f"{v:.1%}", 23)
label(
    60,
    775,
    "Rates span 0–100%. Latency bars share a zero baseline and scale to the largest P95.",
    24,
    muted,
)
im.save("benchmark_chart.png")
frames = []
pairs = data["positive_pairs"]["Held-out"]
for step in range(4):
    canvas(1000, 540)
    label(48, 42, "Where the two filters agree", 42, ink, True)
    label(49, 118, "60 positive prompts   /   One dot per prompt", 25, muted)
    offset = 0
    for j, (key, title, color) in enumerate(
        zip(
            ["11", "01", "10", "00"],
            ["Both flagged", "Trigrams only", "Words only", "Both missed"],
            [teal, gold, "#90b2ff", "#ff7883"],
        )
    ):
        n = pairs[key]
        for i in range(offset, offset + n):
            x, y = 65 + 43 * (i % 12), 219 + 52 * (i // 12)
            d.ellipse(
                (x - 14, y - 14, x + 14, y + 14), color if j <= step else "#243752"
            )
        offset += n
        label(
            634,
            210 + 65 * j,
            f"{n:02}   {title}",
            26,
            color if j <= step else "#546680",
            True,
        )
    frames.append(im)
frames[0].save(
    "detection_anim.gif",
    save_all=True,
    append_images=frames[1:],
    duration=[1300, 1300, 1300, 3500],
    loop=0,
)
