"""Week of 2026-11-30: 1 LinkedIn visual (1080x1350). Mon and Wed are text-only.

Reuses CSS, page() and FOOT from build.py; only content changes.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build import page, FOOT  # noqa: E402
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent.parent / "2026-11-30"
OUT.mkdir(parents=True, exist_ok=True)

X = """<style>
.rule{margin-top:30px;background:rgba(255,90,69,.08);border:1px solid rgba(255,90,69,.55);border-radius:20px;
  padding:24px 30px;font-size:30px;font-weight:800;color:#fff;line-height:1.3}
.rule span{color:#FF5A45}
.out{margin-top:14px;font-family:'DejaVu Sans Mono',monospace;font-size:27px;border-radius:16px;padding:16px 24px}
.out.bad{background:rgba(255,90,69,.10);border:1px solid rgba(255,90,69,.55);color:#FF8A78}
.out.good{background:rgba(63,207,142,.10);border:1px solid rgba(63,207,142,.5);color:#5FE0A5}
.out b{color:#fff;font-weight:700;font-family:'Inter',sans-serif;font-size:22px;letter-spacing:.06em;text-transform:uppercase;margin-right:14px}
table{width:100%;border-collapse:separate;border-spacing:0 10px;margin-top:6px}
td{background:#161B22;border-top:1px solid #262C36;border-bottom:1px solid #262C36;padding:15px 22px;font-size:27px;color:#C9D1D9}
td:first-child{border-left:1px solid #262C36;border-radius:16px 0 0 16px;font-family:'DejaVu Sans Mono',monospace;color:#A5D6FF;font-size:25px}
td:last-child{border-right:1px solid #262C36;border-radius:0 16px 16px 0;text-align:right;white-space:nowrap;font-family:'DejaVu Sans Mono',monospace}
td .o{color:#8B949E}td .n{color:#5FE0A5;font-weight:700}
.col li{font-size:25px;padding:8px 0 8px 34px}.col li:before{top:20px}
</style>"""

SAT = f"""{X}<div class="card">
<div class="kicker">Laravel &middot; Eloquent &middot; MySQL</div>
<h1 style="font-size:60px">firstOrCreate() is only race-safe <em>with a unique index.</em></h1>
<div class="block" style="margin-top:26px"><span class="label neutral">Webhook delivered twice</span>
<pre><span class="v">$order</span> = <span class="f">Order</span>::<span class="f">firstOrCreate</span>(
    [<span class="s">'payment_id'</span> =&gt; <span class="v">$id</span>], [...]
);</pre></div>
<table style="margin-top:18px">
<tr><td>No unique index</td><td><span style="color:#FF8A78">2 orders, 2 emails</span></td></tr>
<tr><td>Unique index</td><td><span class="n">1 order</span></td></tr>
</table>
<div class="block" style="margin-top:22px"><span class="label good">Fix it in the migration</span>
<pre><span class="v">$table</span>-&gt;<span class="f">unique</span>(<span class="s">'payment_id'</span>);

<span class="k">if</span> (<span class="v">$order</span>-&gt;<span class="v">wasRecentlyCreated</span>) {{
    <span class="c">// send the confirmation email</span>
}}</pre></div>
<div class="rule" style="margin-top:24px">If a column must be unique, <span>the database enforces it.</span> Checks in code still race.</div>
{FOOT.format(tag="Where else does check-then-insert break?")}
</div>"""


def main() -> None:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        for name, body in [("6-sat-firstorcreate-unique", SAT)]:
            pg.set_content(page(body))
            pg.wait_for_timeout(200)
            info = pg.evaluate("""() => { const c = document.querySelector('.card'); const f = c.querySelector('.foot');
                const kids = [...c.children].filter(k => k !== f && k.tagName !== 'STYLE');
                const last = Math.max(...kids.map(k => k.getBoundingClientRect().bottom));
                const wide = [...c.querySelectorAll('pre')].map(e => e.scrollWidth - e.clientWidth);
                return {gap: Math.round(f.getBoundingClientRect().top - last), sh: c.scrollHeight, preOverflow: wide}; }""")
            print(name, info)
            pg.screenshot(path=str(OUT / f"{name}.png"), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
        b.close()


if __name__ == "__main__":
    main()
