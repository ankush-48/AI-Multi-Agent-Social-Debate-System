[![Debate Studio · AI Multi-Agent Social Debate System](docs/debate-studio.svg)](https://ankush48-social-debate.vercel.app)

<div align="center">

**[Start a live debate ↗](https://ankush48-social-debate.vercel.app)** &nbsp; · &nbsp; [How it works](#how-it-works) &nbsp; · &nbsp; [Run locally](#run-locally) &nbsp; · &nbsp; [Production source](demo/)

</div>

## Should junior developers use AI coding assistants?

A technologist wants to unblock learners. A privacy advocate asks where the code goes. An investor wants to know whether the team saves enough review time to justify buying seats.

**Debate Studio** lets you change the question and watch the speakers challenge each other over one to three rounds. The [public app](https://ankush48-social-debate.vercel.app) runs in your browser with a Python backend. Visitors need no installation or API key.

[![Public app with a motion, optional Wikipedia keywords, two rounds selected and the scripted opening example](docs/public-app.png)](https://ankush48-social-debate.vercel.app)

### Try it in a minute

1. Enter a motion such as **Should cities ban cars from downtown areas?** Add `car-free city` as optional Wikipedia keywords.
2. Choose **Preview research** to see the speaker ranking and up to three Wikipedia links before generating replies.
3. Select **2 rounds** and click **Start live debate**. The scripted example gives way to six newly generated arguments.
4. Choose **Save on this device** to revisit the transcript or **Download JSON** to take a copy with you.

## How it works

```mermaid
flowchart TD
    M["Debate motion"] --> E["MiniLM embeddings"]
    E --> F["FAISS ranks the three speakers"]
    K["Optional search keywords"] --> W["Wikipedia titles and links"]
    F --> L["LangGraph selects the next speaker"]
    W --> L
    L --> G["Groq generates a reply in character"]
    G --> V["Pydantic validates the reply"]
    V --> D{"All rounds complete?"}
    D -->|No| C["Select recent and relevant arguments"]
    C --> L
    D -->|Yes| T["Transcript"]
    T --> H["Browser history"]
    T --> J["JSON export"]
```

| Component | Design decision |
| --- | --- |
| **Speaker order** | MiniLM embeds the motion and three personas. FAISS uses normalized inner products to rank them by cosine similarity. All three get a turn, even when their scores are low. |
| **Debate loop** | LangGraph rotates through the ranked speakers once per round. One Groq model plays all three roles using distinct prompts. The default model is `openai/gpt-oss-20b`. |
| **Conversation memory** | Each speaker receives the last reply plus up to two older arguments selected by word overlap with the motion and the latest reply. |
| **Search** | Wikipedia supplies titles and links. The system does not read full articles or verify the speakers’ claims. |
| **Output** | The engine assigns the speaker and round, validates reply length and returns the transcript with rankings and search results. |

### What runs where?

| | [Public web app](demo/) | [Local Streamlit app](studio.py) |
| --- | --- | --- |
| Embeddings | Quantized MiniLM via ONNX Runtime | MiniLM via Sentence Transformers |
| Debate engine | Python, FAISS, LangGraph and Groq | Same debate logic |
| Search | Standalone preview or live debate | During live debates |
| Saved history | Latest 20 saves in this browser profile | SQLite on this computer, latest 20 shown |
| Export | JSON | JSON |

**Verified on the public app** · A two-round run produced six Groq replies and three Wikipedia links. After a browser reload, the saved transcript exported to JSON matched the API response.

## Run locally

Use Python 3.12. Start with the scripted replay and six core tests, which need no external packages or API key.

```sh
git clone https://github.com/ankush-48/AI-Multi-Agent-Social-Debate-System.git
cd AI-Multi-Agent-Social-Debate-System
python debate.py
python -m unittest -v test_debate
```

<details>
<summary><strong>Run the full app and integration tests</strong></summary>

Create a virtual environment with `python -m venv .venv`. Activate it with `.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` on macOS and Linux.

```sh
python -m pip install -r requirements-studio.txt
python -m unittest -v test_debate test_studio
python -m streamlit run studio.py --server.address localhost
```

For live generation, set `GROQ_API_KEY` in your environment before starting Streamlit. Get a key from the [Groq console](https://console.groq.com/keys). Keep credentials out of version control. The first live run downloads the embedding model.

| Check | What it exercises |
| --- | --- |
| `python -m unittest -v test_debate test_studio` | Eight offline tests, including the Streamlit replay and a nine-turn graph with simulated provider responses |
| `python smoke.py` | Real Wikipedia search and local FAISS ranking |
| `python smoke.py --groq` | The same checks plus one live round using your Groq quota |

</details>

<details>
<summary><strong>Deploy the web edition on Vercel</strong></summary>

Use [demo/](demo/) as the project root and select the **Other** framework preset. Set `GROQ_API_KEY` as a Production secret and redeploy. The [Python API](demo/api/debate_api.py) serves the [web interface](demo/index.html). The [hosted router](demo/phase1_router.py) downloads pinned MiniLM weights on cold start.

The API allows 12 units per IP and 90 total per running instance over ten minutes. A preview costs one unit and a live round costs three. Counters reset on cold starts and are independent across instances. Set provider spending limits before promoting a public deployment.

</details>

## Privacy and limits

- Groq receives the motion and selected debate context. Wikipedia receives the optional search keywords. Avoid confidential information.
- Anyone using the same browser profile can see its saved debates. Use **Clear saved history** to remove them. Export a copy before clearing browser data.
- Model replies can be inaccurate. Treat them as arguments to examine, especially when they mention statistics or sources.

The original [routing](phase1_router.py), [LangGraph](phase2_langgraph.py) and [conversation](phase3_rag.py) experiments remain available alongside the [integrated engine](debate.py).
