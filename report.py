"""Render the dashboard page and the morning email."""
from __future__ import annotations

import html
import json

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sharp Splits</title>
<style>
:root{--bg:#0d1117;--card:#151b23;--line:#232b36;--text:#e6edf3;--mute:#8b98a8;
--green:#3fd47a;--gold:#f2c14e;--blue:#5aa9ff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);
font:14px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 60px}
h1{font-size:26px;margin:0;letter-spacing:.5px}h1 b{color:var(--green)}
.sub{color:var(--mute);margin:4px 0 22px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:18px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.kpi .n{font-size:24px;font-weight:700}.kpi .l{color:var(--mute);font-size:12px;text-transform:uppercase;letter-spacing:.6px}
.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:14px 0}
.chip{border:1px solid var(--line);background:var(--card);color:var(--text);border-radius:999px;
padding:6px 12px;cursor:pointer;font-size:13px}.chip.on{background:var(--green);color:#06210f;border-color:var(--green);font-weight:600}
.bar label{color:var(--mute);margin-left:8px}input[type=range]{accent-color:var(--green)}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
th,td{padding:9px 10px;text-align:left;border-bottom:1px solid var(--line);white-space:nowrap}
th{color:var(--mute);font-size:12px;text-transform:uppercase;letter-spacing:.5px;cursor:pointer}
td.g{white-space:normal}tr:last-child td{border-bottom:0}
.lg{font-size:11px;font-weight:700;padding:2px 7px;border-radius:5px;background:#22303f;color:var(--blue)}
.t-Strong{color:var(--green);font-weight:700}.t-Solid{color:var(--gold);font-weight:600}.t-Lean{color:var(--mute)}
.split{width:150px}.track{position:relative;height:8px;background:#2a3340;border-radius:4px}
.track i{position:absolute;top:0;height:8px;border-radius:4px}
.track .b{background:var(--blue);opacity:.75}.track .h{background:var(--green);height:4px;top:2px}
.mute{color:var(--mute)}h2{font-size:16px;margin:30px 0 8px}
details summary{cursor:pointer;color:var(--blue);margin:24px 0 10px}
.foot{color:var(--mute);font-size:12px;margin-top:26px}
@media(max-width:760px){.hide-m{display:none}}
</style></head><body><div class="wrap">
<h1>SHARP <b>SPLITS</b></h1>
<div class="sub">Sides getting under 50% of tickets but over 50% of the money. Updated __UPDATED__.</div>
<div class="kpis" id="kpis"></div>
<div class="bar" id="leagues"></div>
<div class="bar" id="markets"></div>
<div class="bar"><label>Min gap (handle minus bets): <b id="gv">0</b> pts</label>
<input type="range" id="gap" min="0" max="50" value="0"></div>
<table><thead><tr><th>League</th><th>Game</th><th class="hide-m">Start</th><th>Market</th><th>Sharp side</th>
<th>Bets</th><th>Handle</th><th>Gap</th><th class="hide-m split">Bets vs handle</th></tr></thead>
<tbody id="rows"></tbody></table>
<div id="empty" class="mute" style="display:none;padding:14px 2px">No sides match these filters right now.</div>
<details><summary>All games and splits</summary><table><thead><tr><th>League</th><th>Game</th><th>Market</th>
<th>Side</th><th>Odds</th><th>Bets</th><th>Handle</th></tr></thead><tbody id="all"></tbody></table></details>
<div class="foot">Source: DraftKings Network public betting splits. Football shows the next 7 days, basketball shows today.
For information only. Gambling problem? Call 1-800-GAMBLER.</div>
</div>
<script>
const DATA=__DATA__;
const st={lg:new Set(Object.keys(DATA.counts)),mk:new Set(["Spread","Moneyline","Total"]),gap:0};
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function chips(id,items,set){const el=document.getElementById(id);el.innerHTML="";
 items.forEach(k=>{const b=document.createElement("button");b.className="chip"+(set.has(k)?" on":"");
 b.textContent=k;b.onclick=()=>{set.has(k)?set.delete(k):set.add(k);render()};el.appendChild(b)})}
function render(){
 chips("leagues",Object.keys(DATA.counts),st.lg);chips("markets",["Spread","Moneyline","Total"],st.mk);
 const rows=DATA.signals.filter(s=>st.lg.has(s.league)&&st.mk.has(s.market)&&s.gap>=st.gap);
 document.getElementById("rows").innerHTML=rows.map(s=>`<tr><td><span class="lg">${s.league}</span></td>
 <td class="g">${esc(s.matchup)}</td><td class="hide-m mute">${esc(s.start)}</td><td>${s.market}</td>
 <td><b>${esc(s.side)}</b> <span class="mute">${esc(s.odds)}</span></td><td>${s.bets}%</td><td>${s.handle}%</td>
 <td class="t-${s.tier}">+${s.gap} ${s.tier}</td><td class="hide-m split"><div class="track">
 <i class="b" style="left:0;width:${s.bets}%"></i><i class="h" style="left:0;width:${s.handle}%"></i></div></td></tr>`).join("");
 document.getElementById("empty").style.display=rows.length?"none":"block";
 const strong=rows.filter(r=>r.tier==="Strong").length;
 document.getElementById("kpis").innerHTML=[["Games tracked",DATA.games.length],["Sharp sides",rows.length],
 ["Strong (20+ gap)",strong],...Object.entries(DATA.counts).map(([k,v])=>[k+" games",v])]
 .map(([l,n])=>`<div class="kpi"><div class="n">${n}</div><div class="l">${l}</div></div>`).join("");
 document.getElementById("all").innerHTML=DATA.games.filter(g=>st.lg.has(g.league)).flatMap(g=>g.markets
 .filter(m=>st.mk.has(m.name)).flatMap(m=>m.sides.map(s=>`<tr><td><span class="lg">${g.league}</span></td>
 <td class="g">${esc(g.matchup)}</td><td>${m.name}</td><td>${esc(s.label)}</td><td class="mute">${esc(s.odds)}</td>
 <td>${s.bets}%</td><td${s.bets<50&&s.handle>50?' class="t-Strong"':''}>${s.handle}%</td></tr>`))).join("");
}
document.getElementById("gap").oninput=e=>{st.gap=+e.target.value;document.getElementById("gv").textContent=st.gap;render()};
render();
</script></body></html>"""


def render_page(signals: list[dict], games: list[dict], counts: dict, updated: str) -> str:
    data = json.dumps({"signals": signals, "games": games, "counts": counts})
    data = data.replace("</", "<\\/")
    return PAGE.replace("__DATA__", data).replace("__UPDATED__", html.escape(updated))


def render_email(signals: list[dict], counts: dict, updated: str, page_url: str, limit: int = 25) -> str:
    rows = "".join(
        f"<tr><td style='padding:6px 8px;border-bottom:1px solid #eee'><b>{s['league']}</b></td>"
        f"<td style='padding:6px 8px;border-bottom:1px solid #eee'>{html.escape(s['matchup'])}<br>"
        f"<span style='color:#888;font-size:12px'>{html.escape(s['start'])}</span></td>"
        f"<td style='padding:6px 8px;border-bottom:1px solid #eee'>{s['market']}</td>"
        f"<td style='padding:6px 8px;border-bottom:1px solid #eee'><b>{html.escape(s['side'])}</b> {html.escape(s['odds'])}</td>"
        f"<td style='padding:6px 8px;border-bottom:1px solid #eee'>{s['bets']}%</td>"
        f"<td style='padding:6px 8px;border-bottom:1px solid #eee'>{s['handle']}%</td>"
        f"<td style='padding:6px 8px;border-bottom:1px solid #eee;color:{'#138a43' if s['tier']=='Strong' else '#b8860b' if s['tier']=='Solid' else '#888'}'>"
        f"<b>+{s['gap']}</b></td></tr>"
        for s in signals[:limit])
    league_line = " &nbsp;|&nbsp; ".join(f"{k}: {v} games" for k, v in counts.items())
    more = (f"<p>{len(signals) - limit} more on the dashboard.</p>" if len(signals) > limit else "")
    return f"""<div style="font-family:Arial,sans-serif;font-size:14px;color:#222;max-width:760px">
<h2 style="margin:0 0 4px">Sharp Splits: {len(signals)} sides today</h2>
<p style="color:#666;margin:0 0 12px">Under 50% of bets, over 50% of handle. {html.escape(updated)}<br>{league_line}</p>
<table style="border-collapse:collapse;width:100%"><tr style="background:#0d1117;color:#fff;text-align:left">
<th style="padding:6px 8px">Lg</th><th style="padding:6px 8px">Game</th><th style="padding:6px 8px">Mkt</th>
<th style="padding:6px 8px">Side</th><th style="padding:6px 8px">Bets</th><th style="padding:6px 8px">Handle</th>
<th style="padding:6px 8px">Gap</th></tr>{rows}</table>{more}
<p><a href="{html.escape(page_url)}">Open the live dashboard</a></p></div>"""
