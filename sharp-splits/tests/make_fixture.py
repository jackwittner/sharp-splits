# Builds a fixture shaped like the observed DK Network text layout.
G = [
 ("MEM Grizzlies @ DET Pistons","Wed 12/2 · 7:10 PM ET",
  [("Moneyline",[("DET Pistons","−168",78,43),("MEM Grizzlies","+141",22,57)]),
   ("Spread",[("DET Pistons −3.5","−117",40,25),("MEM Grizzlies +3.5","−103",60,75)]),
   ("Total",[("Over 215.5","−110",63,97),("Under 215.5","−110",37,3)])]),
 ("SAC Kings @ PHO Suns","Wed 12/2 · 9:10 PM ET",
  [("Moneyline",[("PHO Suns","−352",89,25),("SAC Kings","+282",11,75)]),
   ("Spread",[("PHO Suns −9.5","−108",43,73),("SAC Kings +9.5","−112",57,27)]),
   ("Total",[("Over 221.5","−112",29,33),("Under 221.5","−108",71,67)])]),
 ("Bellarmine @ Morehead State","Wed 12/2 · 7:55 PM ET",[]),
]
def card(m,t,mk):
    s=f'<div class="card"><h5><a href="https://sportsbook.draftkings.com/event/1">{m}</a></h5><div class="t">{t}</div>'
    for name,sides in mk:
        s+=f'<div class="mkt"><h6>{name}</h6><table><tr><th>Selection</th><th>Odds</th><th>Handle</th><th>Bets</th></tr>'
        for l,o,h,b in sides:
            s+=f'<tr><td>{l}</td><td><a href="#">{o}</a></td><td>{h}%</td><td>{b}%</td></tr>'
        s+='</table></div>'
    s+='<div class="mv"><span>Line Movement</span><span>Wed 12:20 PM ET</span><span>-160</span>'
    s+='<span>Splits Movement</span><span>46%</span><span>75%</span><span>updated 7 minutes ago</span></div></div>'
    return s
html='<html><body><nav>NFL NBA NHL</nav>'+''.join(card(*g) for g in G)+'<a href="?tb_eg=42648&tb_page=2">2</a></body></html>'
open("tests/fixture.html","w").write(html)
