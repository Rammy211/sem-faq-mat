import json
import time
from datetime import datetime

import pandas as pd
import streamlit as st

from src import chat_view, ui
from src.categories import category_of
from src.config import ARTIFACTS_DIR, CONFIDENCE_THRESHOLD
from src.matcher import FAQMatcher
from src.theme import THEMES, build_css

st.set_page_config(page_title="Banking Semantic FAQ Matcher", layout="wide")

EXAMPLES = [
    ("Card not arrived", "my card hasnt shown up yet"),
    ("Charged twice", "why did I get charged twice"),
    ("Off-topic", "what's the weather in Paris"),
]


@st.cache_resource
def load_matcher():
    m = FAQMatcher()
    m.match("warm up")  # load the model once so timings are fair
    return m


@st.cache_data
def load_stats():
    path = ARTIFACTS_DIR / "dashboard_stats.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


matcher = load_matcher()
stats = load_stats()
ss = st.session_state
ss.setdefault("theme", "Dark")
ss.setdefault("history", [])
ss.setdefault("last", None)
ss.setdefault("show_more_results", False)
ss.setdefault("view", "Chatbot")


# ---------- Callbacks (run before the page redraws) ----------
def run_match(query):
    query = (query or "").strip()
    if not query:
        return
    t0 = time.perf_counter()
    results = matcher.match(query, top_k=stats["n_faqs"])
    ms = (time.perf_counter() - t0) * 1000
    best = results[0]
    entry = {
        "ts": time.time(),
        "time": datetime.now().strftime("%H:%M:%S"),
        "query": query,
        "intent": best["intent"],
        "question": best["question"],
        "answer": best["answer"],
        "score": best["score"],
        "ms": round(ms, 1),
        "confident": matcher.is_confident(results),
        "category": category_of(best["intent"]),
    }
    ss.history.append(entry)
    ss.last = {**entry, "results": results}
    ss.show_more_results = False


def submit_form():
    run_match(ss.q_input)


def toggle_results():
    ss.show_more_results = not ss.show_more_results


def reset_session():
    ss.history = []
    ss.last = None
    ss.show_more_results = False
    ss.q_input = ""

# ---------- Page ----------
st.markdown(build_css(ss.theme), unsafe_allow_html=True)

if stats is None:
    st.error("Run `python -m src.make_stats` first, then refresh this page.")
    st.stop()

# Header + theme switcher
c1, c2, c3 = st.columns([3, 2, 1.15], vertical_alignment="center")
with c1:
    st.markdown(
        '<div class="app-title">Banking Semantic FAQ Matcher</div>'
        '<div class="app-sub">AI-powered FAQ matching · Real-time semantic search · Banking77</div>',
        unsafe_allow_html=True)
with c2:
    with st.container(key="themebox"):
        st.radio("View", ["Chatbot", "Dashboard"], key="view", horizontal=True, 
                 label_visibility="collapsed")
        st.radio("Theme", list(THEMES), key="theme", horizontal=True,
                 label_visibility="collapsed")
with c3:
    st.button("↻ Reset", key="reset_btn", on_click=reset_session,
              disabled=not ss.history, width="stretch")

# KPI cards
if ss.view == "Chatbot":
    chat_view.render(matcher)
    st.stop()
hist = ss.history
n = len(hist)
matched = sum(h["confident"] for h in hist)
avg_conf = sum(h["score"] for h in hist) / n if n else None
avg_ms = sum(h["ms"] for h in hist) / n if n else None

k = st.columns(4)
k[0].markdown(ui.kpi("📄", "Total FAQs", f'{stats["n_faqs"]}',
                     f'{stats["n_train"]:,} example queries indexed'), unsafe_allow_html=True)
k[1].markdown(ui.kpi("🎯", "Matched Queries", f"{matched}",
                     f"{matched / n * 100:.1f}% match rate · this session" if n else "Run a query to start",
                     "good" if n else ""), unsafe_allow_html=True)
k[2].markdown(ui.kpi("📊", "Avg. Confidence", f"{avg_conf * 100:.1f}%" if n else "—",
                     f'Test-set average {stats["mean_score"] * 100:.1f}%', "good"),
              unsafe_allow_html=True)
k[3].markdown(ui.kpi("⏱️", "Avg. Response Time", f"{avg_ms:.0f} ms" if n else "—",
                     "per query · this session"), unsafe_allow_html=True)

st.write("")
left, right = st.columns([1.55, 1], gap="medium")

# ---------- Left column ----------
with left:
    with st.container(key="panel_perf"):
        st.markdown(ui.perf_header(
            f'Top-1 similarity score on {stats["n_test"]:,} test queries · dots = your queries'),
            unsafe_allow_html=True)
        h = stats["hist"]
        marks = [(x["score"], ui.level(x["score"])) for x in hist]
        st.markdown(ui.area_chart(h["lo"], h["hi"], h["counts"], CONFIDENCE_THRESHOLD, marks),
                    unsafe_allow_html=True)
        st.markdown(ui.level_stats(stats["levels"], stats["n_test"]), unsafe_allow_html=True)
        st.markdown(ui.session_stats(hist), unsafe_allow_html=True)    

    with st.container(key="panel_top"):
        a, b = st.columns([3.4, 1])
        a.markdown(ui.title("Recent Queries", "Your most recent queries in this session"),
                   unsafe_allow_html=True)
        csv = (pd.DataFrame(hist).drop(columns=["ts", "answer"]).to_csv(index=False)
               if hist else "")
        b.download_button("Export CSV", csv, "session_matches.csv", "text/csv",
                          disabled=not hist, width="stretch")
        st.markdown(ui.match_rows(hist), unsafe_allow_html=True)

# ---------- Right column ----------
with right:
    with st.container(key="panel_search"):
        st.markdown(ui.title("Search & Test"), unsafe_allow_html=True)
        with st.form("search_form"):
            f1, f2 = st.columns([3, 1.4])
            f1.text_input("Query", key="q_input", label_visibility="collapsed",
                          placeholder="Enter a user question to test matching...")
            f2.form_submit_button("Run Match →", on_click=submit_form, width="stretch")

        ex = st.columns(3)
        for col, (label, q) in zip(ex, EXAMPLES):
            col.button(label, key=f"ex_{label}", on_click=run_match, args=(q,),
                       width="stretch")

        st.markdown(ui.result_card(ss.last), unsafe_allow_html=True)

    with st.container(key="panel_answers"):
        st.markdown(ui.title("Answers", "Top related answers for your latest query"),
                    unsafe_allow_html=True)
        st.markdown(ui.answer_results(ss.last, ss.show_more_results),
                    unsafe_allow_html=True)
        if ss.last and len(ss.last["results"]) > ui.ANSWER_PREVIEW_LIMIT:
            label = "View Less" if ss.show_more_results else "View More..."
            st.button(label, key="toggle_results_btn", on_click=toggle_results,
                      width="stretch")
