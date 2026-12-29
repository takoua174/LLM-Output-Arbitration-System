# LLM Output Arbitration System

Several critic models independently evaluate an LLM response. An adjudicator will later combine their critiques into one verdict.

## Progress

| Phase | Content | Status |
|---|---|---|
| 1 | Critic agents | Implemented; live calls not yet verified |
| 2 | LangGraph orchestration | Not started |
| 3 | Adjudicator | Not started |
| 4 | Verdict explorer UI | Not started |
| 5 | API, analytics, Docker | Not started |
| 6 | Portfolio polish | Not started |

## What exists now

Three critics (accuracy, logic, completeness), each run on its own. Design: [docs/phases/phase_1.md](docs/phases/phase_1.md).

### Critic metrics

Each critic evaluates one dimension independently:

| Metric | What it evaluates |
|---|---|
| **Accuracy** | Whether factual claims are correct and consistent. It does not evaluate whether conclusions follow from premises. |
| **Logic** | Whether conclusions follow from the stated premises and the reasoning is internally consistent. It does not fact-check the premises. |
| **Completeness** | Whether the response addresses every part of the original prompt. This critic requires the prompt and does not fact-check the response. |

Each critique includes a score from **1 to 5**, where **5 means no meaningful problems**, along with cited issues and the critic's confidence.

```
src/arbiter/
  models.py     data contract
  quotes.py     rejects invented quotes
  roles.py      the three system prompts
  config.py     reads config.toml
  providers.py  OpenAI, Anthropic, Ollama clients
  critic.py     generic Critic class
  __main__.py   command line
```

## Setup

Requires Python 3.11+.

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1       # Windows
pip install -e ".[dev]"
cp .env.example .env             # add your API keys
```

Models are assigned in `config.toml`.

## Run one critic

```bash
echo "All birds fly. A penguin is a bird. So penguins fly." > response.txt
python -m arbiter accuracy response.txt

echo "Can penguins fly? Explain why." > prompt.txt
python -m arbiter completeness response.txt --prompt-file prompt.txt
```

Or from Python:

```python
from dotenv import load_dotenv
from arbiter import ArbitrationInput, Dimension, build_critic, load_config

load_dotenv()
critic = build_critic(Dimension.LOGIC, load_config())
print(critic.review(ArbitrationInput(response="...")))
```

## Test

```bash
pytest              # offline, free
pytest -m live -rs  # real models; API calls cost money; -rs shows skips
```