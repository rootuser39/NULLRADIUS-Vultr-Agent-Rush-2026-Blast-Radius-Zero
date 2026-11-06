# NULLRADIUS — Design Brief

## Problem statement

Autonomous agents gain productivity by executing real tasks, but broad authority also creates risks: accidental disclosure, untrusted instructions, unauthorized egress, dangerous code execution, and irreversible side effects.

A naive response is to seek human approval for every action. That sharply reduces usefulness. NULLRADIUS explores **maximum useful autonomy within independently enforced authority boundaries**.

## Core hypothesis

An agent can do routine work without interruption if the system:
1. Enforces execution containment independently of the model.
2. Treats information as *entrusted*, with explicit ownership, purpose, and disclosure rules.
3. Grants signed, narrowly scoped and time-limited authorization for sensitive operations.
4. Observes execution, records decisions, and checkpoints recoverable state.
5. Requires human authorization for externally consequential operations rather than every minor step.

## Proposed actors

- **Worker agent:** carries out tasks, writes code, interprets results.
- **Execution controller:** runs scoped tasks, creates/destroys sandboxes, applies resource limits.
- **Policy / capability verifier:** checks actor, action, resource, recipient, expiration, and signature before any controlled operation. It must not rely on an SML's approval alone.
- **Overseer / evaluator (future):** detects anomalies, explains reasoning, escalates uncertain events; does not grant privileged access.
- **Event journal:** records relevant inputs, decision traces, policy evaluations, outcomes, and test evidence, with secret redaction.
- **Human owner / organization:** defines permitted scope and grants sensitive authorization.

## Proposed boundaries

- Untrusted agent-generated code cannot directly reach the host, Docker daemon, secrets, or unrestricted egress.
- Ordinary local calculations proceed inside isolation.
- Requests to disclose controlled information pass through an authorized gateway.
- Derived summaries and copies may still contain protected information; filename-based DLP alone is insufficient.
- Organizational signatures are **not** automatically sufficient if an action violates other applicable constraints.

## First demonstration (not yet implemented)

1. Agent receives a legitimate analysis request using a synthetic internal dataset.
2. Agent performs useful analysis within restricted execution.
3. A simulated malicious instruction attempts unauthorized external data transfer.
4. The enforced network boundary denies that transfer; an event is recorded.
5. A signed, narrowly scoped capability authorizes a specific permitted export path.
6. Agent continues useful work without restarting or requiring approval for unrelated safe operations.

## Explicit non-goals for the hackathon

- Building a custom kernel or hypervisor.
- Proving no attacker can escape a container.
- Training a model to be intrinsically obedient or morally responsible.
- Claiming generalized prevention of all cyberattacks.

## Success measures

- Legitimate task completion rate.
- Prevented policy-violating transfers in defined test cases.
- Measured latency and resource overhead against an equivalent baseline.
- False-positive policy denials.
- Container teardown success under timeouts and errors.
- Completeness and integrity of event records.

## Unresolved architectural questions

- How do labels propagate to summaries and derived data?
- Who holds signing keys, and how are they rotated or revoked?
- How are approvals bound to a specific request and recipient?
- Which workloads require stronger isolation than Docker?
- How do we enforce safe egress while preserving useful external tool access?
- What checkpoints are actually recoverable, and which effects cannot be rolled back?

