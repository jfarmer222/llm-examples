---
name: spec-brief
description: "Write the vendor-facing document that comes out of an assortment decision — a spec brief for what to build, a rejection rationale for what was turned down, or a counter-spec for a resubmission. Use when someone says 'write this up for the vendor', 'tell them why we passed', 'draft the spec', 'what do we need them to change', 'send this back', or after a ladder audit produces FAILs that need communicating. Trigger on: spec brief, vendor brief, rejection rationale, counter-spec, resubmission, send it back, why we passed, vendor feedback, spec change request, product brief."
metadata:
  author: james-farmer
  version: '1.0'
  category: assortment, merchandise, vendor
---

# Spec Brief

Converts audit findings into a document the vendor can act on. The audit says
what is wrong; this says what to build instead.

## Before writing

Run `gbb-ladder-audit` and use its findings. Every FLAG and FAIL already carries
a corrective action — the brief assembles those into vendor language, it does
not re-derive them.

## The one rule

**Specify attributes, never brand names.** "8-gauge sinuous wire minimum,
2.2 lb HR foam" is a spec. "Make it like the Ashley one" is not — it invites the
vendor to guess, and you own the guess.

## Spec brief format

```
SPEC BRIEF — [Vendor] [Style #]
Date: [date]        Category: [category]        Target tier: [tier]

TARGET
Retail:            $___
Landed cost cap:   $___   (at __% target margin, incl. $__ freight)
Cover count:       __

REQUIRED SPEC
Frame:        [attribute + threshold]
Suspension:   [attribute + threshold]
Seat cushion: [attribute + threshold]
Cover:        [rub count, fiber, performance claim]
Details:      [welt, nailhead, leg material]

WHAT WE ARE BUYING AND WHY
[One paragraph: the role this SKU plays in the ladder and what the consumer
is supposed to feel when they sit on it.]

NON-NEGOTIABLE
- [Any spec that, if missed, kills the buy]

TIMING
Sample due: [date]        Decision: [date]
```

## Rejection rationale format

```
RE: [Vendor] [Style #] — Not proceeding

DECISION: Pass

WHY
[Two or three sentences. Lead with the commercial reason, not the spec detail.
"At $520 landed we cannot price it inside the Better band without dropping
under our margin floor" beats "the foam density is wrong."]

WHAT WOULD CHANGE THE ANSWER
[The specific spec or cost change that makes it a yes. If there isn't one, say
that plainly rather than leaving the door open.]

REPLACEMENT SPEC WE ARE LOOKING FOR
[Attributes, thresholds, target landed cost. This is what makes the rejection
useful to them instead of just a no.]
```

## Tone

Direct, merchant-side, spec-driven. No retail fluff, no apology. The vendor is a
partner being given actionable information, not a supplicant being let down
gently. A rejection that does not tell them what to build next is a wasted
conversation.

## When the answer is "we don't know yet"

If the audit flagged a missing cost or spec, the brief is a **spec request**,
not a rejection. Ask for the specific missing field and say what decision it
unblocks.
