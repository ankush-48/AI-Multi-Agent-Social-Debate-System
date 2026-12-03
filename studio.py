import json
import streamlit as st
from debate import TOPIC, archive, live, replay

st.set_page_config(page_title="Debate Studio", page_icon="💬")
st.title("Debate Studio")
st.caption("Three perspectives · Technology / Privacy / Markets")
with st.sidebar:
    st.header("Start a debate")
    topic = st.text_area("Motion", TOPIC, max_chars=300)
    rounds = st.slider("Rounds", 1, 3, 2)
    keywords = st.text_input("Wikipedia keywords (optional)", max_chars=80)
    st.caption(f"{rounds * 3} model calls. Groq receives the motion and context. "
               "Wikipedia receives only your search keywords.")
    if st.button("Run live debate", type="primary"):
        try:
            with st.spinner("Routing speakers and generating replies…"):
                st.session_state.record = live(topic, rounds, keywords)
        except Exception as exc:
            st.error(f"Run failed ({type(exc).__name__}). Check dependencies, Groq key, "
                     "model and connection. The previous transcript stays visible.")
    if st.button("Load scripted example"):
        st.session_state.record = replay()
    st.divider()
    st.subheader("Local history")
    st.caption("Saved on this computer. For single-user use only.")
    for i, item in enumerate(archive()):
        if st.button(item["topic"], key=f"history{i}"):
            st.session_state.record = item

record = st.session_state.setdefault("record", replay())
st.caption(record["mode"].upper())
st.subheader(record["topic"])
if "ranking" in record:
    with st.expander("Speaker order by cosine similarity"):
        st.table(record["ranking"])
for source in record["sources"]:
    st.link_button(source["title"], source["url"])
for i, turn in enumerate(record["turns"]):
    if i % 3 == 0:
        st.divider()
        st.caption(f"ROUND {turn['round']:02}")
    with st.chat_message("assistant", avatar=["🟣", "🟢", "🟠"][i % 3]):
        st.write("**" + turn["speaker"] + "**")
        st.text(turn["text"])
left, right = st.columns(2)
if left.button("Save locally"):
    archive(record)
    st.rerun()
right.download_button("Download JSON", json.dumps(record, indent=2),
                      "debate.json", "application/json")
