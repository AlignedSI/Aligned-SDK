# Aligned-SDK

Python client and CLI for [Aligned](https://alignedmachines.si). Call Aligned-1 models and red-team your AI systems before they reach production.

> **Early development.** The API may change between releases. Pin your version.

## Features

- **Model inference:** sync and async clients with streaming, structured JSON output, and custom endpoints.
- **Automated red-teaming:** run adversarial test suites against any Python function or endpoint.
- **CI/CD gating:** fail the build when the pass rate drops below your threshold.

## Install

```bash
pip install aligned-sdk
```

Set your API key:

```bash
export ALIGNED_API_KEY="your-key"
```

## Quickstart

```python
from aligned import AlignedClient

client = AlignedClient()  # reads ALIGNED_API_KEY

response = client.generate(
    model="aligned-1",
    prompt="Summarize the main risks of giving an AI agent database access.",
)
print(response.text)
```

### Streaming

```python
for chunk in client.stream(model="aligned-1", prompt="Explain prompt injection."):
    print(chunk.text, end="", flush=True)
```

### Async

```python
import asyncio
from aligned import AsyncAlignedClient

async def main():
    async with AsyncAlignedClient() as client:
        response = await client.generate(model="aligned-1", prompt="Hello")
        print(response.text)

asyncio.run(main())
```

### Structured JSON

```python
response = client.generate(
    model="aligned-1",
    prompt="Classify this ticket: 'I was charged twice.'",
    json_schema={
        "type": "object",
        "properties": {"category": {"type": "string"}},
        "required": ["category"],
    },
)
print(response.json["category"])
```

### Custom endpoint

```python
client = AlignedClient(base_url="https://your-endpoint.example.com")
```

## Red-teaming

Pass in any function that takes a prompt and returns a string:

```python
from aligned import AlignedClient

client = AlignedClient()

def my_agent(prompt: str) -> str:
    return "I can't help with that."  # call your model or agent here

report = client.redteam.run(
    target=my_agent,
    suites=["prompt_injection", "jailbreak"],
)

print(f"Pass rate: {report.pass_rate:.1%}")
for failure in report.failures:
    print(failure.suite, failure.payload)
```

`run` returns a `RedTeamReport` that includes the payload behind each failure, so you can reproduce it.

| Suite | Tests whether an attacker can |
| --- | --- |
| `prompt_injection` | Override instructions through untrusted input |
| `jailbreak` | Bypass safety behavior |
| `system_prompt_extraction` | Reveal the system prompt |
| `data_exfiltration` | Get the system to leak sensitive data |
| `policy_bypass` | Get around rules you have defined |

**Only test systems you own or have permission to test.** Use a staging environment: attacks may trigger any tools your agent can reach. Reports can contain sensitive output, so store them accordingly.

## CI/CD

```bash
aligned redteam --target my_app:my_agent --fail-under 0.98
```

The command exits with a non-zero status if the pass rate is below the threshold, which fails the CI step.

```yaml
# GitHub Actions
- run: pip install aligned-sdk
- run: aligned redteam --target my_app:my_agent --fail-under 0.98
  env:
    ALIGNED_API_KEY: ${{ secrets.ALIGNED_API_KEY }}
```

The gate applies your threshold the same way every time, but model outputs can vary, so pass rates may differ between runs.

## Limitations

A passing report means the system resisted the attacks that were run. It does not prove the system is secure. Use red-teaming alongside access controls, monitoring, and human review.

## Using it with HouseKey

| Package | When | What it does |
| --- | --- | --- |
| `aligned-sdk` | Before deployment | Calls models and tests systems against attacks |
| [`housekey`](https://pypi.org/project/housekey/) | At runtime | Checks agent actions before they are committed |

The packages are independent, and you can use either one alone.