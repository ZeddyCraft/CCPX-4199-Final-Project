# CCPX-4199-Final-Project
Final Project for CCPX 4199: Programming for Psychologists class

# Crisis Resource Allocation Task: Moral Decision-Making Under Cognitive Load

The repository contains a PsychoPy behavioral experiment investigating how working-memory load influences decision-making in cooperation, retaliation, and altruistic punishment through a **Prisoner's Dilemma (Tit-for-Tat)**-inspired game.

## The Prisoner's Dilemma Task

The **Prisoner's Dilemma** is a classic behavioral economics paradigm that measures the tension between **cooperation** (mutual benefit) and **defection** (betrayal). In this experiment, it is framed as a **Crisis Resource Allocation Task** where you and a partner manage emergency medical supplies over 20 rounds (both starting with **10 points**).

## Cognitive Load Method (Dual-Task Paradigm)

Inspired by **Mieth, Buchner, & Bell (2021)**, this experiment uses a **dual-task working-memory paradigm** to manipulate cognitive resources while the participant makes moral decisions. At the start of every round, participants are asked to memorize a random digit string for **2.0 seconds**, hold it in working memory while making their Prisoner's Dilemma choice and viewing the outcome, and then type it back at the end of the round:

* **Low Cognitive Load (2 digits):** Leaves most working-memory capacity free, allowing for more deliberative decision-making.
* **High Cognitive Load (6 digits):** Taxes working-memory capacity, forcing participants to rely more on fast, intuitive responses.

The digit-recall check at the end of each round verifies that participants actually kept the code in mind (preventing them from ignoring the load manipulation).

## Research Background & Hypothesis

This experiment is inspired by **Mieth, Buchner, & Bell (2021)**, who found that adding a secondary cognitive-load task during a Prisoner's Dilemma game with a costly punishment option decreases both cooperation and moral punishment. Building on that dual-task paradigm, this PsychoPy experiment combines a **Prisoner's Dilemma (Tit-for-Tat)** game with a working-memory task to test how cognitive load affects prosocial sharing, retaliation, and altruistic punishment:

1. **Moral Decision:** Instead of abstract game-theory labels, participants will be given a real-life-based scenario, where they have to allocate scarce emergency medical supplies (`[C]` **Share** vs. `[D]` **Hoard**) with a simulated partner.
2. **Cognitive Load Manipulation:** Before each decision, participants memorize either a **2-digit code (Low Load)** or a **6-digit code (High Load)** and recall it at the end of the round.
3. **Tit-for-Tat Partner:** The partner is programmed to start by sharing '[C]' on Round 1 and mirrors the participant's previous choice afterwards—with a **15% trembling-hand noise rate** (`NOISE_RATE = 0.15`) where the partner unexpectedly defects despite prior cooperation.
4. **Altruistic Punishment:** Whenever the partner hoards supplies, the participant will have the option to pay **1 point** from their own fund to deduct **3 points** from the partner (`[P]`).

**Primary Hypothesis:** High working-memory load depletes cognitive control, reducing baseline cooperation rates and increasing impulsive altruistic punishment following unprovoked (noisy) partner defections.

## Why Condition Order Has Three Options (`Mixed`, `Low_First`, `High_First`)

When the experiment launches, the setup dialog lets you select the **Condition Order**:

* **`Mixed`:** All 10 Low-Load and 10 High-Load trials are shuffled together randomly. This prevents participants from anticipating difficulty from round to round and spreads fatigue evenly across conditions.
* **`Low_First` / `High_First` (Counterbalancing):** Presents all trials of one load condition in a block before switching to the other (randomized within each block). Offering both orders lets you counterbalance across participants, so that if people cooperate less or get slower near the end of the session due to **fatigue or learning effects**, those order effects cancel out rather than allowing bias for one condition over the other.

## Payoff Matrix

The participant and the partner each begin with a baseline of **10 points** (ensuring they can afford to punish from Round 1). Points per round are awarded according to the following payoff matrix:

| Your Choice \ Partner's Choice | Partner Shares (`C`) | Partner Hoards (`D`) |
| :--- | :---: | :---: |
| **You Share (`C`)** | **+3** pts / **+3** pts *(Mutual Benefit)* | **0** pts / **+5** pts *(Partner Exploited)* |
| **You Hoard (`D`)** | **+5** pts / **0** pts *(You Exploited)* | **+1** pt / **+1** pt *(Scarcity)* |

* **Altruistic Punishment Option:** If the partner chooses `D` and you have $\ge 1$ point, pressing `[P]` applies an immediate `-1` point cost to you and a `-3` point penalty to your partner.

## Repository Structure

```text
prisoners-dilemma-psychopy/
├── experiment.py        # Main experiment script & live chart generator
├── README.md            # Project documentation, payoff matrix, and data dictionary
└── data/                # Example CSV and summary PNG charts
```

## How to Run the Experiment in PsychoPy

### 1. Download and Run the Script
1. Download the file `Final Project.py` in the repo. 
2. Launch **PsychoPy** on your computer, and open the **Coder** view.
3. Go to **File → Open...** and select the `Final Project.py`.
4. Click the green **Run** icon (play button) at the top of the window.

*(Alternatively, if you prefer running from a terminal using PsychoPy's Python environment, navigate to the project folder and run `python experiment.py`.)*

### 2. Startup Dialog & Controls
1. In the pop-up dialog, enter an anonymous **Participant ID** (e.g., `001` or `example`) and choose a **Condition Order** (`Mixed`, `Low_First`, or `High_First`), then click **OK**.
2. Follow the on-screen instructions using these keys:
   * **`SPACE`**: Advance through instructions and outcome screens
   * **`C`** / **`D`**: Share / Hoard supplies
   * **`P`**: Punish partner (when available)
   * **Number keys + `ENTER`**: Type and submit the memorized digit code (`Backspace` to edit)
   * **`ESCAPE`**: Exit the experiment at any time
3. Once all rounds finish, your trial-by-trial CSV file and end-of-experiment cooperation bar chart (`_coop_by_load.png`) are automatically saved inside the `data/` folder.

## References

* Mieth, L., Buchner, A., & Bell, R. (2021). Cognitive load decreases cooperation and moral punishment in a Prisoner's Dilemma game with punishment option. *Scientific Reports*, 11(1), 24500. https://doi.org/10.1038/s41598-021-04217-4
