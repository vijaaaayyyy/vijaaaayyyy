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

# Count consecutive active calendar days. Allow today to be unfinished.
recent = [days[today-datetime.timedelta(days=i)] for i in range(365)]
run = best = 0
for count in reversed(recent):
    run = run + 1 if count else 0
    best = max(run, best)
active = recent if recent[0] else recent[1:]
current = next((i for i, n in enumerate(active) if not n), len(active))
step = max(5, math.ceil(max(v[-1] for _, _, v in series)/20)*5)
colors = ['#c74125','#176959','#3b68ae','#815494']
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="380" viewBox="0 0 800 380" font-family="Arial,sans-serif" fill="#14332b" font-size="16">',
       '<rect width="800" height="380" rx="14" fill="#f8f5e9"/>']
def label(x,y,value,size=16,weight=400,anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{value}</text>')
label(26,32,'Last 365 days',18,600)
label(774,32,today.strftime('Through %d %b %Y'),16,400,'end')
for i,(name,value) in enumerate([('Contributions', sum(recent)),('Current streak',f'{current} days'),('Best streak',f'{best} days')]):
    x = 26+185*i
    label(x,80,value,32,700)
    label(x,106,name)
bars = recent[:30][::-1]
for i,n in enumerate(bars):
    h = max(2, round(42*n/max(1,max(bars))))
    svg.append(f'<rect x="{566+i*7}" y="{84-h}" width="5" height="{h}" rx="2" fill="#176959"><title>{n} contributions</title></rect>')
label(666,106,'Last 30 days',16,400,'middle')
svg.append('<path d="M26 130H774" stroke="#d1d9c9"/>')
label(26,160,'Contributions by day of month',19,600)
for i in range(5):
    y=332-30*i
    svg.append(f'<path d="M52 {y}H765" stroke="#dadfd1"/>')
    label(42,y+5,i*step,14,400,'end')
for day in [1,5,10,15,20,25,31]:
    label(52+day*23,358,day,14,400,'middle')
for i,(month,_,values) in enumerate(series):
    x=28+190*i
    points=' '.join(f'{52+j*23},{332-v*30/step:.1f}' for j,v in enumerate(values))
    dash=['none','9 4','3 4','12 4 2 4'][i]
    svg.append(f'<g fill="none" stroke="{colors[i]}" stroke-width="3" stroke-dasharray="{dash}"><path d="M{x} 186h32"/><polyline points="{points}"/></g>')
    label(x+40,192,f'{month} · {values[-1]}',17,600)
pathlib.Path('months.svg').write_text('\n'.join(svg+['</svg>','']))
