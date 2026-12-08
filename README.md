# AI Job Alert Agent

A personal AI agent that searches the web for internships and jobs every 3 hours, checks that each posting is real, scores it against my interests with an LLM, and sends the best matches to my Telegram with the link and details. It runs automatically on GitHub Actions, so it works while I sleep and costs nothing.

I built this to learn how AI agents work end to end: search, memory, reasoning, action, scheduling and testing.

## How it works

```
GitHub Actions (cron, every 3 hours)
        |
        v
1. SEARCH   DuckDuckGo web search + Remotive jobs API
2. DEDUPE   skip jobs already seen (stored in data/seen_jobs.json)
3. VERIFY   link must be alive; scam keywords are filtered out
4. REASON   Groq LLM (via LangChain) scores each job 0-100 against my interests
5. ACT      strong matches are sent to Telegram
```

| Agent concept | Where it lives |
|---|---|
| Tools (sensing the world) | `search.py` |
| Memory | `storage.py` |
| Guardrails | `verify.py` |
| Brain (structured LLM output) | `matcher.py` |
| Action | `notifier.py` |
| The loop | `main.py` |

## Tech stack

- Python 3.12
- LangChain + Groq (free-tier LLM)
- Pydantic (structured LLM output)
- httpx, BeautifulSoup, ddgs (search and page fetching)
- Telegram Bot API (notifications)
- GitHub Actions (free scheduling)
- pytest (tests)

## Project structure

```
job-agent/
├── job_agent/
│   ├── __init__.py
│   ├── config.py       settings, search queries, thresholds
│   ├── models.py       Job data class
│   ├── search.py       web search + Remotive API
│   ├── verify.py       link check + scam filter
│   ├── matcher.py      LLM scoring with structured output
│   ├── storage.py      remembers seen jobs
│   ├── notifier.py     Telegram sender
│   └── main.py         the agent loop
├── data/
│   ├── interests.txt   what roles I want, in plain English
│   └── seen_jobs.json  auto-generated memory
├── tests/
│   └── test_basics.py
├── .github/workflows/
│   └── job-agent.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### 1. Clone and install

```bash
git clone https://github.com/<your-username>/job-agent.git
cd job-agent
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Get the free keys

- **Groq API key:** console.groq.com, then API Keys
- **Telegram bot token:** message @BotFather, send `/newbot`
- **Telegram chat ID:** send any message to your bot, then open
  `https://api.telegram.org/bot<TOKEN>/getUpdates` and copy `chat.id`

### 3. Configure

```bash
cp .env.example .env     # then fill in your values
```

```text
GROQ_API_KEY=your_groq_key
GROQ_MODEL=llama-3.3-70b-versatile
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
MIN_SCORE=70
MAX_JOBS_PER_RUN=15
```

Groq retires models from time to time. If you get a model error, check the current free models and update `GROQ_MODEL`.

### 4. Describe what you want

Edit `data/interests.txt` in plain English:

```text
Roles I want: AI engineer, LLM/agent developer, Python backend developer.
Skills I have: Python, LangChain, FastAPI, SQL, Redis.
Experience level: fresher / internship.
Location: Chennai, Bangalore, or remote (India-friendly).
Avoid: sales, BPO, unpaid roles, anything asking for a fee.
```

Also edit `WEB_QUERIES` and `REMOTE_KEYWORDS` in `job_agent/config.py` to match the roles you want. These drive the search.

## Run it locally

```bash
python -m pytest -q                    # run tests
python -m job_agent.main --dry-run     # print matches, do not send
python -m job_agent.main               # real run, sends to Telegram
```

A healthy run looks like this:

```text
Found 54 raw results
31 new jobs to check
   85 | True | Python Developer Intern @ Acme
Done. Sent 1 job(s).
```

## Deploy for free with GitHub Actions

1. Push the repo to GitHub (keep it **private**).
2. Go to **Settings, Secrets and variables, Actions** and add:
   `GROQ_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`
3. Open the **Actions** tab, select **job-agent**, and click **Run workflow** to test.

The schedule lives in `.github/workflows/job-agent.yml`:

```yaml
schedule:
  - cron: "0 */3 * * *"   # every 3 hours (UTC); change the 3 to change the interval
```

Each run starts on a clean machine, so the workflow commits `data/seen_jobs.json` back to the repo to remember which jobs were already sent.

## Design decisions

- **Structured output:** the LLM must return a Pydantic object (is it a real posting, score, reason), which makes it reliable enough to build logic on.
- **Cheap checks before expensive ones:** link and scam checks run before any LLM call, which saves rate-limited free-tier requests.
- **Free-tier safety:** per-run job cap, short pauses between LLM calls, and DuckDuckGo fallback searches.
- **Failure visibility:** the script exits with a non-zero code on a failed search or Telegram send, so GitHub Actions shows a red run and emails me.

## Troubleshooting

| Problem | Fix |
|---|---|
| Telegram `404` | Bot token is wrong or empty. Test with `/getMe` in the browser. |
| Telegram `chat not found` | Send your bot a message first, then re-check the chat ID. |
| `Found 0 raw results` | DuckDuckGo rate limit. Wait 15 minutes, run `pip install -U ddgs`, use broader queries. |
| LLM `model not found` | Update `GROQ_MODEL` in `.env`. |
| LLM `429` | Lower `MAX_JOBS_PER_RUN` or increase the pause in `main.py`. |
| No alerts but run is green | Nothing matched. Try `MIN_SCORE=50` and check `--dry-run` scores. |

## Roadmap

- [ ] Let the LLM plan its own search queries from my interests
- [ ] Update interests by sending a command to the Telegram bot
- [ ] Add more job sources
- [ ] Thumbs up / thumbs down buttons on alerts to learn from feedback
- [ ] Rebuild the loop as a tool-calling agent with LangChain
- [ ] Docker image and Kubernetes CronJob
- [ ] Move memory from JSON to SQLite

## Privacy

This is a personal project for a single user. Secrets are stored only in `.env` (git-ignored) and GitHub Actions secrets. Never commit `.env`.

## License

MIT
