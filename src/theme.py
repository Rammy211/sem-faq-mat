THEMES = {
    "Dark": dict(bg="#0a1020", panel="#111a2e", panel2="#0c1424", border="#1e2a45",
                 text="#e8edf8", muted="#8b97b3", accent="#6d8dff", accent2="#2dd4bf",
                 good="#34d399", warn="#fbbf24", on_accent="#ffffff",
                 glow="rgba(109,141,255,.16)", scheme="dark"),
    "Purple": dict(bg="#130a24", panel="#1d1235", panel2="#160d2a", border="#34234f",
                   text="#f2ecff", muted="#a99bc9", accent="#a78bfa", accent2="#f472b6",
                   good="#4ade80", warn="#fbbf24", on_accent="#1a0b33",
                   glow="rgba(167,139,250,.18)", scheme="dark"),
    "Brown": dict(bg="#17110c", panel="#241a13", panel2="#1c140e", border="#3c2c20",
                  text="#f6ece0", muted="#b39d88", accent="#d4a373", accent2="#e9c46a",
                  good="#a3c76a", warn="#f4a261", on_accent="#1c120a",
                  glow="rgba(212,163,115,.16)", scheme="dark"),
    "Light": dict(bg="#f2f5fb", panel="#ffffff", panel2="#f6f8fc", border="#e1e6f0",
                  text="#18213a", muted="#64708a", accent="#4a67f0", accent2="#0d9488",
                  good="#16a34a", warn="#d97706", on_accent="#ffffff",
                  glow="rgba(74,103,240,.10)", scheme="light"),
}

_CSS = """
.stApp{background:var(--bg);color:var(--text);color-scheme:var(--scheme);}
header[data-testid="stHeader"]{background:transparent;}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"]{visibility:hidden;}
.block-container{max-width:1320px;padding-top:1.6rem;padding-bottom:3rem;}
.stApp [data-testid="stMarkdownContainer"]{color:var(--text);}
.stApp [data-testid="stRadio"] label p{color:var(--text);}
.st-key-themebox{align-items:flex-end;}

[class*="st-key-panel"]{background:var(--panel);border:1px solid var(--border);border-radius:16px;padding:1.1rem 1.25rem;}
[data-testid="stForm"]{border:none;padding:0;}

.stTextInput input{background:var(--panel2);color:var(--text);border-radius:10px;}
.stTextInput input::placeholder{color:var(--muted);}
div[data-baseweb="input"],div[data-baseweb="base-input"]{background:var(--panel2);border-color:var(--border);border-radius:10px;}
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button{background:var(--panel2);color:var(--text);border:1px solid var(--border);border-radius:10px;font-weight:600;}
.stButton>button p,.stDownloadButton>button p{color:var(--text);}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:var(--accent);color:var(--accent);}
.stButton>button:hover p{color:var(--accent);}
.stFormSubmitButton>button{background:var(--accent);border-color:var(--accent);}
.stFormSubmitButton>button p{color:var(--on-accent);}
.stButton>button:disabled,.stDownloadButton>button:disabled{opacity:.45;}

.app-title{font-size:2.3rem;font-weight:800;letter-spacing:-.02em;line-height:1.1;color:var(--text);}
.app-sub{color:var(--muted);margin-top:.35rem;}
.kpi{display:flex;gap:1rem;align-items:center;background:var(--panel);border:1px solid var(--border);border-radius:16px;padding:1.1rem 1.25rem;}
.kpi-icon{width:52px;height:52px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:1.5rem;background:var(--glow);flex:0 0 auto;}
.kpi-label{font-weight:600;font-size:.95rem;color:var(--text);}
.kpi-value{font-size:2.1rem;font-weight:800;line-height:1.15;color:var(--text);}
.kpi-sub{font-size:.84rem;color:var(--muted);}
.good{color:var(--good)!important;}.warn{color:var(--warn)!important;}

.panel-title{font-size:1.45rem;font-weight:750;color:var(--text);margin:0 0 .15rem;}
.panel-title.sm{font-size:1.15rem;margin-top:.4rem;}
.panel-sub{color:var(--muted);font-size:.92rem;margin-bottom:.6rem;}
.muted{color:var(--muted);font-size:.85rem;}
.hint{color:var(--muted);font-size:.88rem;margin-top:.4rem;}
.perf-head{display:flex;justify-content:space-between;align-items:flex-start;gap:1rem;flex-wrap:wrap;}
.legend{display:flex;gap:.5rem;flex-wrap:wrap;}
.chip{padding:.28rem .7rem;border-radius:8px;font-size:.82rem;font-weight:600;border:1px solid var(--border);color:var(--text);}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:.4rem;}
.dot.high{background:var(--good);}.dot.med{background:var(--warn);}.dot.low{background:var(--muted);}
.stat3{display:flex;justify-content:space-around;gap:1rem;margin-top:.6rem;flex-wrap:wrap;}
.stat3 .lab{font-size:.85rem;color:var(--muted);}.stat3 .val{font-weight:700;font-size:1.05rem;color:var(--text);}

.gl{stroke:var(--border);stroke-width:1;}.gt{fill:var(--muted);font-size:11px;}
.ln{fill:none;stroke:var(--accent);stroke-width:2.5;stroke-linejoin:round;}.pt{fill:var(--accent);}
.thr{stroke:var(--warn);stroke-width:1.5;stroke-dasharray:5 5;}

.pin{stroke-width:1.5;stroke-dasharray:2 3;}
.pin.high{stroke:var(--good);}.pin.med{stroke:var(--warn);}.pin.low{stroke:var(--muted);}
.pind{stroke:var(--panel);stroke-width:2;}
.pind.high{fill:var(--good);}.pind.med{fill:var(--warn);}.pind.low{fill:var(--muted);}

.row{display:flex;align-items:center;gap:.9rem;padding:.75rem 0;border-top:1px solid var(--border);}
.pill{min-width:54px;text-align:center;padding:.25rem .5rem;border-radius:10px;font-weight:700;font-size:.9rem;color:var(--bg);}
.pill.high{background:var(--good);}.pill.med{background:var(--warn);}.pill.low{background:var(--muted);}
.row-main{flex:1;min-width:0;}.row-q{font-weight:650;color:var(--text);}
.row-sub{font-size:.82rem;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.tag{padding:.2rem .65rem;border-radius:999px;background:var(--glow);color:var(--accent);font-size:.8rem;font-weight:650;white-space:nowrap;}
.ago{color:var(--muted);font-size:.82rem;white-space:nowrap;}
.empty{color:var(--muted);padding:1.2rem 0;text-align:center;border-top:1px solid var(--border);}

.result{border:1px solid var(--border);background:var(--panel2);border-radius:12px;padding:.9rem 1rem;margin:.6rem 0;}
.result-head{display:flex;gap:.7rem;align-items:flex-start;margin-top:.5rem;}
.check{width:28px;height:28px;border-radius:7px;display:flex;align-items:center;justify-content:center;font-weight:800;color:var(--bg);flex:0 0 auto;}
.check.high{background:var(--good);}.check.med{background:var(--warn);}.check.low{background:var(--muted);}
.meter{height:5px;border-radius:99px;background:var(--border);margin:.7rem 0 .45rem;overflow:hidden;}
.meter>div{height:100%;border-radius:99px;background:linear-gradient(90deg,var(--accent2),var(--good));}
.answer{margin-top:.3rem;line-height:1.5;color:var(--text);}
.answer-item{display:flex;gap:.75rem;padding:.75rem 0;border-top:1px solid var(--border);}
.answer-result-head{display:flex;flex-direction:column;align-items:center;gap:.35rem;}
.answer-rank{width:1.7rem;height:1.7rem;display:flex;align-items:center;justify-content:center;border-radius:50%;background:var(--glow);color:var(--accent);font-weight:700;}
.answer-content{min-width:0;}
"""


def build_css(name):
    t = THEMES[name]
    root = ":root{" + "".join(f"--{k.replace('_', '-')}:{v};" for k, v in t.items()) + "}"
    return "<style>" + " ".join((root + _CSS).split()) + "</style>"