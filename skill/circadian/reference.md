# Circadian in your own agent (Python API)

Any agent loop can use Circadian. Three calls connect it; nothing about the agent's model changes.

```python
from circadian import Mind

mind = Mind.create(".circadian", model="groq:openai/gpt-oss-20b",      # the model sleep rehearses with
                   library={"billing": "src/billing"})                 # optional: code the agent uses

def run_task(task: str) -> str:
    learned = mind.recall(task)                       # 1. before: what applies, verified
    prompt = task if not learned.text else f"{learned.text}\n\n{task}"
    code, ok, feedback, tries = my_agent(prompt)      #    your agent, any framework
    mind.record(task, code, passed=ok, feedback=feedback, attempts=tries)   # 2. after
    return code

for task in todays_tasks:
    run_task(task)
report = mind.sleep()                                 # 3. at the end of the day
print(report.admitted, report.declined)
```

## The calls

| Call | When | What it does |
|---|---|---|
| `Mind.create(home, model=, dreamer=, library=, doc=, subject=, themes=3, dreams=6)` | once | Makes the folder; returns the mind (or opens it if it exists). |
| `Mind(home)` | any process | Opens an existing mind. |
| `mind.recall(task) -> Recall` | before a task | `.text` for the prompt, `.strategies`, `.skills` (API lines), `.skills_path` (`skills.py`). |
| `mind.record(task, tried, passed, feedback="", attempts=1, first_passed=None, first_tried=None)` | after a task | Journals the experience; credits the lessons recall gave for this task. |
| `mind.imagine(intent, n=3)` | before expected work | Rehearses problems like `intent` now; they feed the next night. |
| `mind.sleep(model=None, dreamer=None, llm=None, dreamer_llm=None)` | end of day | One night over today's journal; returns a `NightReport`. |
| `mind.status()` | any time | The store's lessons and helpers, with use counts. |

`llm=` and `dreamer_llm=` accept any object with `generate(prompt, *, system, temperature, max_tokens,
stop) -> str` (see `circadian.llm.LLM`), so an agent can hand sleep its own client.

## Wrapping a framework's agent

Most frameworks expose one call that runs the agent on an input. Wrap that call:

```python
def with_circadian(run_agent, check):
    """run_agent(prompt) -> output; check(output) -> (passed, feedback)."""
    def run(task: str):
        learned = mind.recall(task)
        output = run_agent(f"{learned.text}\n\n{task}" if learned.text else task)
        passed, feedback = check(output)
        mind.record(task, str(output), passed=passed, feedback=feedback)
        return output
    return run
```

`check` is whatever tells you the truth: the test suite, a type checker, the tool's return status,
or the user's verdict. Circadian learns only as well as this signal is honest.

## The folder

| File | Contents |
|---|---|
| `config.json` | settings and the current day |
| `journal.jsonl` | episodes (the only episodic memory; never consulted by recall) |
| `store/` | lessons, helpers, router centroids, critic weights |
| `skills.py` | the verified helpers as one importable module |
| `bank.jsonl` | checked dreams, used to protect old skills from new ones |
| `critic.jsonl` | checked attempts the critic trains on (includes recorded task text and code) |
| `recalls.json` | which lessons recall gave to which task, until it is recorded |
| `nights.jsonl` | one report per night |

Commit `store/` and `skills.py` to share what was learned with a team. `journal.jsonl`,
`critic.jsonl`, `bank.jsonl` and `recalls.json` contain task text and code; keep them private if tasks
are sensitive.

## Safety

Dreams and rehearsals run model-written code in a separate Python process with a time limit and no
environment variables (so no API keys). That process can still use the network and the file system,
and with `library=` it runs your real library. Point `library` at code without side effects (no live
API calls, no writes outside temp folders), or run sleep inside a container.
