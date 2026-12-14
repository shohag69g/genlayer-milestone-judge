# MilestoneJudge — AI-judged grant milestone reviews on GenLayer

Grant programs usually review milestones in private chats. The builder
says "done", a reviewer skims a link, and nobody else can see why the
milestone passed or failed.

**MilestoneJudge** moves that review on-chain. A sponsor deploys one
Intelligent Contract per milestone with plain-language criteria. Builders
submit an evidence link and a short summary of what they shipped. Anyone
can then trigger the review: GenLayer validators independently ask an LLM
whether the evidence meets the criteria, and they only agree when the
verdict matches and their scores are close. The final verdict, score and
reason are stored in contract state for anyone to read.

## Live demo (Studionet)

- **Frontend:** https://shohag69g.github.io/genlayer-milestone-judge/
  (reads the contract live via genlayer-js; connect a Studionet wallet
  to submit evidence)

Deployed and exercised end-to-end on GenLayer Studionet:

- Contract: `0x0950898E439629360550def44959769D700A4aa1`
- Deploy tx: `0x62eeace17bc73ee4f51f0070d9ebedadf0f17a778ee2f64e30d506707cc17cd2`
- Milestone: "Ship a public GenLayer demo" (pass threshold 70/100)
- Submission #0 was reviewed by validators and **approved with score
  100/100**: the summary confirmed a public repo with README, a working
  Intelligent Contract, tests, and a usage guide.

Explorer: https://explorer-studio.genlayer.com

## How it works

1. **Deploy** with `title`, `criteria`, `pass_threshold` (0–100).
2. **Builder** calls `submit_evidence(evidence_url, summary)`.
   The URL must be `https://` and the summary must actually describe the
   work (minimum length enforced).
3. **Anyone** calls `review_submission(id)`. The leader validator asks an
   LLM to score the summary against the criteria. Every other validator
   independently re-judges the same evidence — verdicts must match
   exactly and scores must be within 15 points, otherwise consensus
   rotates to a new leader instead of locking in a bad result.
4. **Read** the outcome any time with `get_submission(id)` and
   `get_milestone()`. A submission can only be reviewed once.

The builder's summary is wrapped as data in the prompt, never as
instructions, and the verdict is derived from the score and threshold in
code — an inconsistent LLM verdict field cannot flip the outcome.

## Contract methods

| Method | Type | Description |
| --- | --- | --- |
| `get_milestone()` | view | Title, criteria, threshold, submission count |
| `submit_evidence(url, summary)` | write | Add a pending submission, returns its id |
| `get_submission(id)` | view | Submitter, evidence, status, score, reason |
| `review_submission(id)` | write | AI review under validator consensus |

Source: [`contracts/milestone_judge.py`](contracts/milestone_judge.py)

## Run it yourself

```bash
npm install

# local logic tests (no Studio needed)
npm test

# deploy to Studionet with a testnet wallet
PRIVATE_KEY=0x... npm run deploy

# submit evidence + trigger AI review on your deployment
PRIVATE_KEY=0x... CONTRACT=0x... node scripts/demo.mjs
```

You can also paste `contracts/milestone_judge.py` into
[GenLayer Studio](https://studio.genlayer.com) and deploy from there.

## Tests

`tests/test_milestone_judge.py` covers submission storage, evidence
validation, approval/rejection verdicts, score-derived verdicts, and
double-review protection using a minimal local `genlayer` stub, so the
deterministic logic can be verified without a network.

## Why GenLayer

Milestone review is a subjective judgment — exactly what normal smart
contracts cannot do. GenLayer's Equivalence Principle lets validators
reach consensus on that judgment: each validator re-runs the review
independently and compares the decision fields, so no single node (and
no single LLM answer) decides whether a builder gets approved.

## Limitations

- The judge scores the builder's summary at face value; it does not fetch
  the evidence URL yet. Fetching and checking the linked repo/page inside
  the nondet block is the natural next step.
- One contract per milestone keeps criteria immutable and auditable, at
  the cost of deploying per milestone.

## License

MIT
