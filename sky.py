"""Adds a visitor's star and redraws the sky. Standard library only."""
import hashlib, json, os, random, re

W, H = 900, 480
COLORS = {"gold": "#ffd866", "aqua": "#5ee7df", "rose": "#ff8fab"}


def rng(text):
    return random.Random(hashlib.sha256(text.encode()).hexdigest())


def load():
    try:
        with open("stars.json") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def add(stars, login, title):
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", login):
        return stars
    color = title.partition("|")[2].strip().lower()
    color = color if color in COLORS else "gold"
    # one star per person: coming back recolours it and marks it newest
    return [s for s in stars if s["login"] != login] + [{"login": login, "color": color}]


def place(stars):
    spots = []
    for s in stars[-150:]:
        r = rng(s["login"])
        best, score = None, -1
        for _ in range(40):
            x, y = r.uniform(140, W - 140) if len(s["login"]) > 24 else r.uniform(75, W - 75), r.uniform(135, H - 120)
            d = min((((x - a) / 2) ** 2 + (y - b) ** 2 for a, b, _ in spots), default=1e9)
            if d > score:
                best, score = (x, y), d
        spots.append((*best, s))
    return spots


def draw(stars):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="A night sky with {len(stars)} visitor stars. bro smile, you are alive, by ishu">',
         """<style>text{font-family:ui-monospace,Consolas,Menlo,monospace}
.t{animation:t 3s ease-in-out infinite}@keyframes t{50%{opacity:.25}}
.beat{stroke-dasharray:180 1620;animation:b 4s linear infinite}@keyframes b{from{stroke-dashoffset:180}to{stroke-dashoffset:-900}}
.shoot{opacity:0;animation:s 9s ease-in infinite}@keyframes s{0%{opacity:0;transform:translate(0,0)}3%{opacity:1}14%,100%{opacity:0;transform:translate(-260px,110px)}}
@media (prefers-reduced-motion:reduce){.t,.beat,.shoot{animation:none}}</style>""",
         '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#050816"/><stop offset="1" stop-color="#1b1f4b"/></linearGradient></defs>',
         f'<rect width="{W}" height="{H}" rx="16" fill="url(#g)"/>']
    r = rng("background")
    for _ in range(130):
        o.append(f'<circle class="t" style="animation-delay:-{r.uniform(0, 3):.1f}s" cx="{r.uniform(8, W-8):.0f}" '
                 f'cy="{r.uniform(8, H-90):.0f}" r="{r.uniform(.4, 1.3):.1f}" fill="#cbd5ff"/>')
    o.append('<path class="shoot" d="M780 40l48-20" stroke="#fff" stroke-width="2" stroke-linecap="round"/>')
    o.append('<text x="450" y="62" font-size="27" fill="#fff" text-anchor="middle">bro smile, you are alive</text>'
             '<text x="450" y="88" font-size="13" fill="#9aa4d6" text-anchor="middle">~ by ishu</text>')
    spots = place(stars)
    for i, (x, y, s) in enumerate(spots):
        c = COLORS[s["color"]]
        o.append(f'<g transform="translate({x:.0f} {y:.0f})"><circle r="13" fill="{c}" opacity=".16"/>'
                 f'<path class="t" style="animation-delay:-{i % 7 * .4:.1f}s" fill="{c}" d="M0-10Q1.5-1.5 10 0Q1.5 1.5 0 10Q-1.5 1.5-10 0Q-1.5-1.5 0-10Z"/>')
        if i >= len(spots) - 18:  # name only the newest, to keep the sky readable
            o.append(f'<text y="25" font-size="11" fill="#c7ceff" text-anchor="middle">{s["login"]}</text>')
        o.append("</g>")
    if not stars:
        o.append('<text x="450" y="250" font-size="15" fill="#9aa4d6" text-anchor="middle">this sky is waiting for its first star</text>')
    line = "M0 420H330l14-8 12 8h22l12 18 18-70 18 82 14-30h26l16-12 16 12H900"
    o.append(f'<path d="{line}" fill="none" stroke="#313a78" stroke-width="2"/>'
             f'<path class="beat" d="{line}" fill="none" stroke="#5ee7df" stroke-width="3" stroke-linecap="round"/>')
    count = f"{len(stars)} {'person has' if len(stars) == 1 else 'people have'} left a light here"
    o.append(f'<text x="450" y="464" font-size="13" fill="#9aa4d6" text-anchor="middle">{count}</text></svg>')
    return "".join(o)


def update_readme(stars):
    with open("README.md") as f:
        text = f.read()
    names = " · ".join(f'<a href="https://github.com/{s["login"]}">@{s["login"]}</a>' for s in stars[-5:][::-1])
    latest = f"<sub>Latest lights: {names}</sub>" if names else "<sub>No lights yet. Yours could be the first.</sub>"
    text = re.sub(r"(<!--latest-->).*?(<!--/latest-->)", lambda m: m[1] + latest + m[2], text, flags=re.S)
    # new URL each time so GitHub does not show a cached picture
    version = hashlib.sha256(json.dumps(stars).encode()).hexdigest()[:8]
    text = re.sub(r"sky\.svg(\?v=\w+)?", f"sky.svg?v={version}", text)
    with open("README.md", "w") as f:
        f.write(text)


if __name__ == "__main__":
    stars = add(load(), os.environ.get("LOGIN", ""), os.environ.get("TITLE", ""))
    with open("stars.json", "w") as f:
        json.dump(stars, f, indent=1)
    os.makedirs("assets", exist_ok=True)
    with open("assets/sky.svg", "w") as f:
        f.write(draw(stars))
    update_readme(stars)
