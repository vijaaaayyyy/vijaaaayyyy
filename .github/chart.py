"""Compare month-to-date contributions from GitHub's public calendar."""
import datetime
import math
import pathlib
import re
import urllib.request

url = "https://github.com/users/vijaaaayyyy/contributions"
html = urllib.request.urlopen(url, timeout=25).read().decode()
counts = dict(re.findall(r'for="(contribution-day-component-[^"]+)"[^>]*>(No|[\d,]+) contributions? on ', html))
days = {datetime.date.fromisoformat(d): int(counts[key].replace(",", "") if counts[key] != "No" else 0)
        for d, key in re.findall(r'data-date="([\d-]+)" id="(contribution-day-component-[^"]+)"', html)}
today = max(days)
if len(days) < 350 or today < datetime.datetime.now(datetime.timezone.utc).date() - datetime.timedelta(days=1):
    raise ValueError("Incomplete or stale calendar")

series = []
end = today
for color in ["#c7371c", "#175984", "#08705b", "#79518c"]:
    total = 0
    values = [0]
    for day in range(1, end.day + 1):
        total += days[end.replace(day=day)]
        values.append(total)
    series.append((end.strftime("%b"), color, values))
    end = end.replace(day=1) - datetime.timedelta(days=1)

step = max(5, math.ceil(max(v[-1] for _, _, v in series) / 20) * 5)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="268" viewBox="0 0 760 268" font-family="Arial,sans-serif" fill="#171f32" font-size="13">',
       '<rect width="760" height="268" rx="6" fill="#f5efe2"/>',
       '<text x="22" y="30" font-size="18" font-weight="bold">Cumulative contributions</text>',
       f'<text x="738" y="30" text-anchor="end">Through {today:%d %b %Y}</text>']
for i in range(5):
    y = 227 - i * 36
    svg.append(f'<path d="M52 {y}H734" stroke="#d9cdba"/><text x="42" y="{y+4}" text-anchor="end">{step*i}</text>')
for day in [1, 5, 10, 15, 20, 25, 31]:
    svg.append(f'<text x="{52+22*day}" y="250" text-anchor="middle">{day}</text>')
for i, (month, color, values) in enumerate(series):
    x = 52 + 176 * i
    dash = ["none", "9 4", "3 4", "12 4 2 4"][i]
    points = " ".join(f"{52+j*22},{227-v*36/step:.1f}" for j,v in enumerate(values))
    svg.append(f'<g stroke="{color}" stroke-width="3" stroke-dasharray="{dash}" fill="none"><path d="M{x} 57h34"/><polyline points="{points}"/></g>')
    svg.append(f'<text x="{x+42}" y="62" font-weight="bold">{month} · {values[-1]}</text>')
pathlib.Path("months.svg").write_text("\n".join(svg + ["</svg>",""]))
