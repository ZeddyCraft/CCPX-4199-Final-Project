# CCPX-4199-Final-Project
Final Project for CCPX 4199: Programming for Psychologists class

---

# Crisis Resource Allocation Task: Moral Decision-Making Under Cognitive Load

The repository contains a PsychoPy behavioral experiment investigating how working-memory load influences decision-making in cooperation, retaliation, and altruistic punishment through a **Iterated Prisoner's Dilemma (Tit-for-Tat)** inspired game.

---

## Research Background & Hypothesis

This experiment is inspired by **Mieth, Buchner, & Bell (2021)**, who found that adding a secondary cognitive-load task during a Prisoner's Dilemma game with a costly punishment option decreases both cooperation and moral punishment. Building on that dual-task paradigm, this PsychoPy experiment combines a **Iterated Prisoner's Dilemma (Tit-for-Tat)** game with a working-memory task to test how cognitive load affects prosocial sharing, retaliation, and altruistic punishment:

1. **Moral Decision:** Instead of abstract game-theory labels, participants will be given a real-life-based scenario, where they have to allocate scarce emergency medical supplies (`[C]` **Share** vs. `[D]` **Hoard**) with a simulated partner.
2. **Cognitive Load Manipulation:** Before each decision, participants memorize either a **2-digit code (Low Load)** or a **6-digit code (High Load)** and recall it at the end of the round.
3. **Tit-for-Tat Partner:** The partner is programmed to start by sharing '[C]' on Round 1 and mirrors the participant's previous choice afterwards—with a **15% trembling-hand noise rate** (`NOISE_RATE = 0.15`) where the partner unexpectedly defects despite prior cooperation.
4. **Altruistic Punishment:** Whenever the partner hoards supplies, the participant will have the option to pay **1 point** from their own fund to deduct **3 points** from the partner (`[P]`).

**Primary Hypothesis:** High working-memory load depletes cognitive control, reducing baseline cooperation rates and increasing impulsive altruistic punishment following unprovoked (noisy) partner defections.

---

## Payoff Matrix

The participant and the partner each begin with a baseline of **10 points** (ensuring they can afford to punish from Round 1). Points per round are awarded according to the following payoff matrix:

| Your Choice \ Partner's Choice | Partner Shares (`C`) | Partner Hoards (`D`) |
| :--- | :---: | :---: |
| **You Share (`C`)** | **+3** pts / **+3** pts *(Mutual Benefit)* | **0** pts / **+5** pts *(Partner Exploited)* |
| **You Hoard (`D`)** | **+5** pts / **0** pts *(You Exploited)* | **+1** pt / **+1** pt *(Scarcity)* |

* **Altruistic Punishment Option:** If the partner chooses `D` and you have $\ge 1$ point, pressing `[P]` applies an immediate `-1` point cost to you and a `-3` point penalty to your partner.

---

## Repository Structure

```text
prisoners-dilemma-psychopy/
├── experiment.py        # Main experiment script & live chart generator
├── README.md            # Project documentation, payoff matrix, and data dictionary
├── .gitignore
└── data/                # Example CSV and summary PNG charts
```

## References

* Mieth, L., Buchner, A., & Bell, R. (2021). Cognitive load decreases cooperation and moral punishment in a Prisoner's Dilemma game with punishment option. *Scientific Reports*, 11(1), 24500. https://doi.org/10.1038/s41598-021-04217-4
