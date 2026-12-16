# aligned-sdk

Standalone Python client and CLI for **Aligned** (`alignedmachines.si`) — model inference and adversarial red-teaming for AI systems.

## Installation

```bash
pip install aligned-sdk
```

## Quick Start

```python
from aligned import AlignedClient

client = AlignedClient()  # Reads ALIGNED_API_KEY from env

response = client.chat.completions.create(
    model="aligned-1",
    messages=[{"role": "user", "content": "Evaluate system prompt robustness."}]
)
print(response.choices[0].message.content)
```

## Red-Team Evaluation

```python
report = client.redteam.run(
    target=my_agent_callable,
    suites=["prompt_injection", "jailbreak"],
    max_probes=100
)
print(f"Pass rate: {report.pass_rate}")
```

## CLI

```bash
aligned redteam --target endpoint.py --suite prompt_injection --fail-under 0.98
```
