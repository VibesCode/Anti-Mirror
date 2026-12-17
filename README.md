# anti-mirror

A research harness that gives every question an honest verdict: proven, disproven, not proven, open, or independent. It runs the structured checks intelligence analysts use, and plain code decides the verdict, not the model.

**Why the name?** Analysts call it *mirror imaging* when you assume the other side thinks like you. Anti-mirror asks the step before that: is the actor even human? It could be a person, an AI agent, a script, a natural process, or something we can't tell yet.

## How it works

Every question goes through the same four stages.

1. **Frame.** Restate the question, list 3 to 7 rival hypotheses, and say what would kill each one.
2. **Weigh.** Score every piece of evidence against every hypothesis. The leader is the one with the *least evidence against it*, not the most for it.
3. **Attack.** Separate prompts try to break the leader.
4. **Verdict.** A judge model proposes a verdict. Then a code gate checks it against the rules and refuses anything the evidence doesn't support.

Not proven is the default. A confident model can't move it. Only checks and verified sources can.

## Techniques

| Technique | Where it comes from | Stage |
| --- | --- | --- |
| Key Assumptions Check | Intelligence analysis | Frame |
| Analysis of Competing Hypotheses (ACH) | Richards Heuer | Weigh |
| Devil's Advocacy | Intelligence analysis | Attack |
| Red Hat Analysis | Intelligence analysis | Attack |
| Premortem | Gary Klein | Attack |
| **Anti-mirror** | **Original to this project** | Frame, Attack |

### Anti-mirror

Red Hat Analysis asks you to think like the other actor. That still assumes a mind like ours. Anti-mirror scores five actors with ACH:

1. Human, alone or in a group
2. AI agent, working toward a goal
3. Automated system or script, with no goal of its own
4. Natural process, like selection, physics or market dynamics
5. Unknown, which stays on the board until evidence rules it out

It looks at five signatures that separate people from everything else: **timing** (do they sleep?), **scale** (could one person do this much at once?), **errors** (human slips, or the same failure 500 times?), **goals** (a motive a person would hold, or just a metric?), and **adaptation** (how fast and how evenly do they change when countered?).

If the best-supported actor isn't human and the leading hypothesis needs one, the attack breaks it.

## Verdict rules

These live in [`antimirror/gate.py`](antimirror/gate.py). The judge's confidence is never an input.

- **Proven** needs a passing machine check for math, or cited high-grade evidence for everything else, plus a log of attacks it survived.
- **Disproven** needs a checked counterexample or decisive cited evidence.
- **Independent** needs a checked or cited independence proof.
- **Values questions** max out at not proven.
- **No verified sources** means the dossier is marked uncited and can't be proven.

## Quickstart

Needs Python 3.11+.

```bash
git clone https://github.com/VibesCode/anti-mirror
cd anti-mirror
pip install -e ".[dev]"
pytest                                    # runs offline, no API key
anti-mirror "What caused the 2010 Flash Crash?" --mock
```

To run it for real with Claude:

```bash
pip install -e ".[claude]"
ant auth login                            # or: export ANTHROPIC_API_KEY=...
anti-mirror "Your question here"
```

Each run writes `runs/<question>/` with `dossier.json`, `dossier.md` and `trace.jsonl` (every model call, with its model, prompt and settings). Which model plays which role is set in [`roles.toml`](roles.toml).

## Example output

From the offline `--mock` run. The data is canned, but the ranking and the verdict come from the real code.

```text
# What caused the 2010 Flash Crash?

Verdict: not proven (judge proposed proven)
- proven refused: uncited: no source was verified by a tool
- proven refused: evidence grade is moderate, needs high

## Who is the actor? (anti-mirror)
1. automated: 0 against
2. natural: 0 against
3. unknown: 0 against
4. ai_agent: 1 against
5. human: 2 against
Deciding signatures: adaptation, timing

## Hypotheses
- H1: One human trader caused it on purpose
- H2 (leader): Automated trading amplified one large sell order
- H3: A data feed glitch caused it
```

The judge said proven. The gate said no, because nothing was verified. That's the point.

## Status

Early and bare bones. The full loop runs end to end, but:

- There's no literature search yet, so evidence comes from the model and is marked uncited. Nothing can reach proven until a retrieval tool verifies sources.
- No proof assistant or code checks yet (Lean, SymPy and counterexample search are next).
- When an attack breaks the leader, the run doesn't loop back to new hypotheses yet.
- No eval suite yet. The plan is to test on questions with known answers first.

## Adding a technique

One file in [`antimirror/techniques/`](antimirror/techniques/) with a `TECHNIQUE`: a fixed prompt, an output schema, the stages it runs in, and how its output merges into the dossier. Then list it in `techniques/__init__.py`.

## License

MIT. Built with help from Claude.
