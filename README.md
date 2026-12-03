# AI Multi-Agent Social Debate System

[**Open the public demo ↗**](https://ankush48-social-debate.vercel.app) · Preview live FAISS rankings and Wikipedia links, save the latest 20 transcripts in this browser and download JSON. Live debates require a server-side Groq key. The starting transcript is a scripted example.

**Debate Studio** lets a technologist, a privacy advocate and an investor debate one motion over one to three rounds. Each speaker sees the previous response and up to two earlier arguments ranked by word overlap with the motion and latest reply.

### Try the example

> **Technologist** · Yes, if juniors explain every suggestion. A quick example can unblock a learner.
>
> **Privacy advocate** · Explaining a suggestion does not protect private code. Start with public exercises.
>
> **Investor** · Public exercises are a start, but measure the review time they save before buying seats.

This excerpt comes from the scripted replay. Run it and the offline tests with Python 3.12, without installing packages.

```sh
python debate.py
python -m unittest -v test_debate
```

### Start the local app

```sh
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# On macOS/Linux use source .venv/bin/activate instead
python -m pip install -r requirements-studio.txt
python -m streamlit run studio.py --server.address localhost
```

The app opens with the scripted example. For live generation set GROQ_API_KEY in your environment. Optionally set GROQ_MODEL to a Groq model supporting tool calls. The first live run downloads all-MiniLM-L6-v2. Enter a motion, select rounds and click **Run live debate**. Optional Wikipedia keywords such as "pair programming" return article links and titles only. A failed search stops the run. Leave keywords blank to skip it.

### How a live run works

1. The original FAISS router orders all three speakers by cosine similarity. Even a low-scoring persona gets a turn to preserve opposing views.
2. LangGraph loops through the speakers for exactly three turns per round. One Groq model plays all roles. Pydantic checks reply length and the engine assigns speaker identity.
3. The UI shows speaker order and rounds. Download JSON or save locally to SQLite. History shows the latest 20 saved debates. Older records remain in the database.

### Limits and privacy

Use locally with one user. Saved transcripts share a database in the user's home directory. Live runs send the motion, selected context and search leads to Groq. Search keywords go to Wikipedia. Avoid sensitive content. Model responses are opinions and can be inaccurate. Prompt instructions cannot guarantee resistance to manipulation. Memory retrieval operates within one run only.

The original phase1_router.py, phase2_langgraph.py and phase3_rag.py remain standalone experiments. Studio reuses phase one's router and replaces the mock research and single-reply demos with a new debate loop.

### Verification

After installing the studio requirements, run `python -m unittest -v test_debate test_studio` for the offline suite. Run `python smoke.py` to check Wikipedia and FAISS. With GROQ_API_KEY configured, `python smoke.py --groq` additionally generates three live replies using your quota.

### Hosting the web edition

Deploy the demo directory as the Vercel project root with the Other framework preset. Set GROQ_API_KEY as a sensitive Production environment variable and redeploy. The Python function uses quantized MiniLM with ONNX Runtime, FAISS and LangGraph. The first request downloads pinned model weights. Preview research works without Groq. Each live round uses three model calls, excluding retries.

History is stored in browser local storage, visible to anyone using the same browser profile. Use Clear saved history on shared devices. The server keeps no transcript database. The in-memory limit of 12 units per IP per ten minutes (one per preview, three per round) applies per running instance and resets on cold starts. Set provider spending limits before broad promotion.
