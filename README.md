# Architect

Compare architecture options and document system boundaries, trade-offs, migration and recovery decisions. English and Persian agent skill.

## Quick start

Place the repository in a directory named `architect` under the skills directory supported by your agent. For a project using the `.agents/skills` layout, run from its root.

```sh
git clone https://github.com/soheiltaherpoor/architect.git .agents/skills/architect
```

Select the skill in your host or use its explicit invocation syntax.

```text
$architect Choose a deployment design for a small booking service with seasonal peaks.
```

Ask in English or Persian. For a Persian response with English deliverables, specify those choices in the request. Keep repository documentation in English. The skill works without a hosted service or other skills. Agent features and tool permissions depend on your host.

## Expected deliverables

| Step | Focus | Output |
| --- | --- | --- |
| 1 | Drivers | Quality attribute scenarios with units and sources |
| 2 | Boundaries | C4-style diagrams and an explicit transaction boundary |
| 3 | Alternatives | Option matrix with assumptions, rejection reasons and sensitivity to scale |
| 4 | Contracts | Sequence diagram covering normal and interrupted requests |
| 5 | Decision | ADR recording owner, date, confidence and revisit threshold |

### Example decision

A shared relational transaction can keep a booking and its reservation consistent. A queue for optional email is justified only if retries or latency warrant it.

**Acceptance check** — A delayed notification must not create a second reservation. Revisit the design if measured write contention breaks the latency objective.

Reject components without an operational owner, measurable need or exit condition.

## Offline utility

Compare two or more deployment options in the same currency and time window. Filter on cost and measured latency, then discuss trade-offs outside these thresholds.

Run from this repository with Python 3.10 or newer. Only the standard library is required. The helper reads one local file and prints JSON. It never invokes an agent, deploys changes or sends data over the network.

```sh
python3 -I scripts/check.py --self-test
python3 -I scripts/test_check.py
python3 -I scripts/check.py --example
python3 -I scripts/check.py --input /path/to/input.json
```

Each option requires a unique non-empty ID, cost and latency_ms. Both measurements must be finite, non-negative numbers, including for options that exceed the budget. Invalid input exits with status 2.

Sample input

```json
{
  "options": [
    {
      "id": "modular",
      "cost": 350,
      "latency_ms": 100
    },
    {
      "id": "services",
      "cost": 750,
      "latency_ms": 60
    }
  ],
  "budget": 500,
  "max_ms": 120
}
```

Expected result

```json
{
  "feasible": [
    "modular"
  ]
}
```

Use synthetic or redacted records. Keep input under 2 MB. Record collections support up to 2,000 entries. A successful exit means the utility computed a result. Inspect the result for gaps before making a decision.

## Verification and integration

1. Run the self-test and reproduce the example result.
2. Repeat the sample request in Persian. Check that the explanation follows the user's language, identifiers stay stable and unverified items are visible.
3. Remove a required evidence source. The agent should describe the limitation and continue independent work without inventing an outcome.

[Skill instructions](SKILL.md) · [Local utility](scripts/check.py)

Optional handoffs to [`$productmind`](https://github.com/soheiltaherpoor/productmind) · [`$dataarchitect`](https://github.com/soheiltaherpoor/dataarchitect) · [`$apistudio`](https://github.com/soheiltaherpoor/apistudio) · [`$infrapilot`](https://github.com/soheiltaherpoor/infrapilot). Integrations depend on the capabilities available in your host.

## Changelog

**1.0.0** — Initial release with bilingual agent instructions, domain workflow, worked example and offline checks.
