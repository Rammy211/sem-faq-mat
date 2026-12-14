import html
import re
import time
from datetime import datetime, timedelta, timezone

import pandas as pd
import streamlit as st

from src.categories import category_of
from src.config import ARTIFACTS_DIR, CONFIDENCE_THRESHOLD, HIGH_CONFIDENCE

GREETING = ("Hello! 👋 I'm the Banking FAQ Assistant. Ask me about cards, transfers, "
            "top-ups, ATMs, exchange rates or your account.")
STARTERS = ["How do I order a card?", "Why was I charged twice?", "I forgot my passcode"]
SMALL = [
    (r"^\s*(hi|hello|hey|good (morning|afternoon|evening))\W*$", "Hello! 👋 How can I help you today?"),
    (r"^\s*(thanks|thank you|thx|thank u)\W*( a lot| so much)?\W*$",
     "You're welcome! Is there anything else I can help you with?"),
    (r"^\s*(bye|goodbye|see you)\W*$", "Goodbye! Have a great day."),
    (r"^\s*(help|what can you do|who are you)\W*$",
     "I answer common banking questions about cards, transfers, top-ups, ATM withdrawals, "
     "exchange rates and your account. Just type your question."),
]
CSS = """
.st-key-chatbox{max-width:600px;margin:0 auto;background:var(--panel);border:1px solid var(--border);border-radius:18px;padding:0 1.1rem 1.1rem;overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,.25);}
.cb-head{display:flex;gap:12px;align-items:center;background:var(--accent);padding:14px 18px;margin:0 -1.1rem;}
.cb-hav{width:42px;height:42px;border-radius:50%;background:rgba(255,255,255,.22);display:flex;align-items:center;justify-content:center;font-size:1.3rem;}
.cb-ht{font-weight:700;font-size:1.05rem;color:var(--on-accent);}
.cb-hs{font-size:.85rem;color:var(--on-accent);opacity:.9;}
.cb-body{height:440px;overflow-y:auto;display:flex;flex-direction:column-reverse;}
.cb-inner{display:flex;flex-direction:column;gap:16px;padding:16px 2px;}
.cb-row{display:flex;gap:10px;align-items:flex-end;}
.cb-row.user{justify-content:flex-end;}
.cb-row>div:last-child{max-width:80%;}
.cb-av{width:36px;height:36px;border-radius:50%;background:var(--accent);color:var(--on-accent);display:flex;align-items:center;justify-content:center;flex:0 0 auto;}
.cb-bub{padding:10px 14px;line-height:1.45;font-size:.98rem;}
.cb-bub.bot{background:var(--panel2);border:1px solid var(--border);color:var(--text);border-radius:16px 16px 16px 4px;}
.cb-bub.user{background:var(--accent);color:var(--on-accent);border-radius:16px 16px 4px 16px;}
.cb-ts{font-size:.75rem;color:var(--muted);margin-top:4px;}
.cb-ts.user{text-align:right;}
.cb-meta{font-size:.75rem;color:var(--muted);margin-top:5px;}
"""
CSS = "<style>" + " ".join(CSS.split()) + "</style>"

_matcher = None


def now():
    return datetime.now(timezone(timedelta(hours=2))).strftime("%H:%M")  # Kigali time (UTC+2)


def esc(t):
    return html.escape(str(t)).replace("\n", "<br>").replace("$", "&#36;")


def bot_reply(text):
    for pat, ans in SMALL:
        if re.search(pat, text, re.I):
            return {"text": ans, "kind": "small"}
    t0 = time.perf_counter()
    res = _matcher.match(text, top_k=3)
    ms = (time.perf_counter() - t0) * 1000
    best = res[0]
    ss = st.session_state
    entry = {"ts": time.time(), "time": datetime.now().strftime("%H:%M:%S"), "query": text,
             "intent": best["intent"], "question": best["question"], "answer": best["answer"],
             "score": best["score"], "ms": round(ms, 1), "confident": _matcher.is_confident(res),
             "category": category_of(best["intent"])}
    ss.history.append(entry)          # also feeds the Dashboard view
    ss.last = {**entry, "results": res}
    out = {"query": text, "score": best["score"], "intent": best["intent"], "question": best["question"]}
    if best["score"] >= HIGH_CONFIDENCE:
        out.update(text=best["answer"], kind="high")
    elif best["score"] >= CONFIDENCE_THRESHOLD:
        out.update(text=f'I think you are asking: "{best["question"]}"\n{best["answer"]}',
                   kind="medium", related=[r["question"] for r in res[1:3]])
    else:
        out.update(text="Sorry, I couldn't find a confident answer to that. Please rephrase "
                        "your question, or contact customer support for help.", kind="low")
    return out


def send(text):
    text = (text or "").strip()
    if not text:
        return
    ss = st.session_state
    ss.chat.append({"role": "user", "text": text, "ts": now()})
    ss.chat.append({"role": "bot", "ts": now(), **bot_reply(text)})
    ss.fb_given = False


def submit():
    send(st.session_state.chat_q)


def feedback(val):
    ss = st.session_state
    last = ss.chat[-1]
    if last.get("score") is None:
        return
    path = ARTIFACTS_DIR / "feedback.csv"
    row = pd.DataFrame([{"time": now(), "query": last["query"], "intent": last["intent"],
                         "score": round(last["score"], 4), "feedback": val}])
    row.to_csv(path, mode="a", header=not path.exists(), index=False)
    ss.fb_given = True


def reset_chat():
    st.session_state.chat = [{"role": "bot", "text": GREETING, "ts": now(), "kind": "small"}]
    st.session_state.fb_given = False


def bubble(m):
    if m["role"] == "user":
        return (f'<div class="cb-row user"><div><div class="cb-bub user">{esc(m["text"])}</div>'
                f'<div class="cb-ts user">✓ {m["ts"]}</div></div></div>')
    meta = ""
    if m.get("kind") in ("high", "medium"):
        meta = f'<div class="cb-meta">Matched: {esc(m["question"])} · {m["score"] * 100:.0f}%</div>'
    return (f'<div class="cb-row"><div class="cb-av">💬</div><div>'
            f'<div class="cb-bub bot">{esc(m["text"])}</div>{meta}<div class="cb-ts">{m["ts"]}</div></div></div>')


def render(matcher):
    global _matcher
    _matcher = matcher
    ss = st.session_state
    if "chat" not in ss:
        reset_chat()
    ss.setdefault("fb_given", False)
    st.markdown(CSS, unsafe_allow_html=True)
    with st.container(key="chatbox"):
        st.markdown('<div class="cb-head"><div class="cb-hav">💬</div><div>'
                    '<div class="cb-ht">Banking FAQ Assistant</div>'
                    '<div class="cb-hs">● Replies immediately</div></div></div>', unsafe_allow_html=True)
        body = "".join(bubble(m) for m in ss.chat)
        st.markdown(f'<div class="cb-body"><div class="cb-inner">{body}</div></div>', unsafe_allow_html=True)

        n = len(ss.chat)
        last = ss.chat[-1]
        chips = last.get("related") or (STARTERS if n == 1 else [])
        if chips:
            for i, (col, q) in enumerate(zip(st.columns(len(chips)), chips)):
                col.button(q, key=f"chip{n}_{i}", on_click=send, args=(q,), use_container_width=True)
        if last["role"] == "bot" and last.get("score") is not None:
            if ss.fb_given:
                st.caption("Thanks for your feedback ✓")
            else:
                f1, f2, _ = st.columns([1, 1, 6])
                f1.button("👍", key=f"up{n}", on_click=feedback, args=("up",))
                f2.button("👎", key=f"down{n}", on_click=feedback, args=("down",))

        with st.form("chat_form", clear_on_submit=True):
            c1, c2 = st.columns([5, 1.4])
            c1.text_input("Message", key="chat_q", label_visibility="collapsed",
                          placeholder="Type your message here...")
            c2.form_submit_button("Send ➤", on_click=submit, use_container_width=True)
        st.button("↻ New chat", key="newchat", on_click=reset_chat)
