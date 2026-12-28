---
title: Memento pattern
tags: [prior-work, patterns, gof, behavioural]
source: "ICS530 Builder and Memento deck, Joseph Etse (5 Nov 2026); Gamma et al., Design Patterns (1994)"
---

# Memento pattern

A **behavioural** GoF pattern: save an object's state so you can restore it later, without exposing its internals (keeping *encapsulation*).

**Three roles.**
- **Originator:** the object with state. `save()` packs its own state into a Memento; `restore(m)` unpacks it.
- **Memento:** the frozen snapshot. Only the Originator reads inside it.
- **Caretaker:** stores Mementos and hands them back, but never opens them.

Flow: Caretaker asks Originator to save → Originator makes a Memento → Caretaker stores it → later Caretaker returns it and the Originator restores itself.

**Example: ML training checkpoints.** A 72-hour run with a checkpoint every 9-hour epoch: a power cut at hour 60 loses 6 hours instead of 60. `TrainingJob` (Originator) saves epoch, model and optimiser state; `CheckpointManager` (Caretaker) writes to disk and keeps the last 3. TensorFlow ships this caretaker as `tf.train.CheckpointManager`.

**Where real code bends it.** A PyTorch `state_dict` is readable, and "keep the best" peeks at the validation score, but the intent holds.

**Watch out for** storage cost and how often you save.

## Use it in the capstone

Fits NFR02 from Prosit 1: cart and checkout survive an app close, crash or lost network and resume at the last step. Save a cart Memento after each committed step.

## Related

- [Builder pattern](builder-pattern.md)
- [Payments need an idempotency key](../learnings/payments-need-an-idempotency-key.md)

