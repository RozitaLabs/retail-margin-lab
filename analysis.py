"""Reconcile monthly gross profit changes using integer cents."""
import argparse
import json
import random
import sqlite3
from pathlib import Path

CHANNELS = ("Stores", "Online", "Wholesale")


def demo():
    rng = random.Random(73)
    for month in range(1, 13):
        for i, channel in enumerate(CHANNELS):
            count = [520, 320, 240][i] + month * [4, 16, 3][i]
            for _ in range(count):
                units = rng.randint(1, 4)
                price = rng.randrange(3000, 6000)
                discount = (month - 9) * 4 if month > 9 and i == 1 else 0
                cost = price * [63, 68, 79][i] // 100
                yield month, channel, units * (price * (100-discount)//100), units * cost


def analyze(rows):
    with sqlite3.connect(':memory:') as db:
        db.execute("""CREATE TABLE orders (
            month INTEGER CHECK(month BETWEEN 1 AND 12),
            channel TEXT NOT NULL, sales INTEGER CHECK(sales > 0),
            cost INTEGER CHECK(cost >= 0))""")
        db.executemany('INSERT INTO orders VALUES (?,?,?,?)', rows)
        result = db.execute("""
            WITH totals AS (
                SELECT month, channel, SUM(sales) s, SUM(sales-cost) p
                FROM orders GROUP BY month, channel
                UNION ALL
                SELECT month, 'All', SUM(sales), SUM(sales-cost)
                FROM orders GROUP BY month
            )
            SELECT month, channel, s, p, 100.0*p/s FROM totals
            ORDER BY month, channel
        """).fetchall()
    return {c: [dict(month=m, sales=s, profit=p, margin=r)
                for m, name, s, p, r in result if name == c]
            for c in ('All', *CHANNELS)}


def bridge(series):
    start, end = series[8], series[11]
    change = end['profit'] - start['profit']
    volume = round((end['sales']-start['sales'])*start['profit']/start['sales'])
    return dict(revenue_effect=volume, margin_effect=change-volume, change=change)


def report(data, path):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    ink, teal, rust = '#152e46', '#00786e', '#bd492d'
    fig = plt.figure(figsize=(13, 7.6), facecolor='#f6f5ef')
    def label(x, y, text, size=12, color=ink, weight='normal'):
        fig.text(x, y, text, fontsize=size, color=color, weight=weight)
    label(.06,.925,'RETAIL    /    GROSS PROFIT                                      Q4   •   SYNTHETIC DATA',11,teal,'bold')
    label(.06,.837,'Sales grew, but online margins fell',29,ink,'bold')
    total = data['All']
    a,b = total[8],total[11]
    for x,k,name in [(.06,'sales','NET SALES'),(.37,'profit','GROSS PROFIT'),(.68,'margin','GROSS MARGIN')]:
        label(x,.747,name+'    /    DEC',10)
        pct = k == 'margin'
        delta = b[k]-a[k] if pct else (b[k]/a[k]-1)*100
        label(x,.68, f"{b[k]:.1f}%" if pct else f"${b[k]/100:,.0f}",23,ink,'bold')
        label(x,.635,f"{delta:+.1f}"+(' pp' if pct else '%')+' vs Sep',12,teal if delta>=0 else rust)
    label(.06,.54,'Monthly gross margin',15,ink,'bold')
    ax=fig.add_axes([.10,.215,.415,.275],facecolor='none')
    for c,col in zip(CHANNELS,[ink,rust,teal]):
        ax.plot(range(1,13),[r['margin'] for r in data[c]],color=col,lw=2.6,label=c,marker='o',ms=4)
    ax.set_xticks([1,3,5,7,9,12],['Jan','Mar','May','Jul','Sep','Dec'])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:.0f}%'))
    ax.grid(axis='y',color='#d9dfdc')
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=7,colors=ink)
    ax.legend(frameon=False,ncol=3,loc='upper center',bbox_to_anchor=(.5,-.17))
    label(.57,.54,'Profit change by channel',15,ink,'bold')
    label(.57,.483,'SEP TO DEC',9)
    for x,title in zip([.693,.797,.897],['Sales¹','Margin²','Total']):
        label(x,.483,title,10)
    for j,c in enumerate((*CHANNELS,'All')):
        y=.42-j*.065
        label(.57,y,c,11,ink,'bold' if j==3 else 'normal')
        d=bridge(data[c])
        if c=='All':
            d={key:sum(bridge(data[ch])[key] for ch in CHANNELS) for key in d}
        for x,val in zip([.693,.797,.897],d.values()):
            label(x,y,'≈$0' if abs(val)<50 else ('−' if val<0 else '+')+f'${abs(val)/100:,.0f}',11,rust if val<0 else teal)
    label(.57,.157,'¹ Sales change at September margin.   ² Remaining change.',9)
    label(.06,.05,'Next check    /    Compare incremental online orders against the gross profit lost to discounts.',12,ink,'bold')
    fig.savefig(path,dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path('results'))
    out=parser.parse_args().out
    out.mkdir(parents=True,exist_ok=True)
    data=analyze(demo())
    (out/'monthly.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    report(data,out/'overview.png')
