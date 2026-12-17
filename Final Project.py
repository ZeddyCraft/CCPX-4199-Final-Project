import os
import random
from psychopy import core, data, event, gui, visual

# 1. EXPERIMENT SETUP & PARTICIPANT DIALOG
exp_info = {
    'Participant ID': '001',
    'Condition Order': ['Mixed', 'Low_First', 'High_First']
}

dlg = gui.DlgFromDict(dictionary=exp_info, title="Resource Allocation Study")
if not dlg.OK:
    core.quit()

# Ensure data directory exists for clean GitHub repo organization
if not os.path.exists('data'):
    os.makedirs('data')

filename = f"data/sub-{exp_info['Participant ID']}_{data.getDateStr()}"

# 2. WINDOW & STIMULI INITIALIZATION
win = visual.Window(size=(1024, 768), color=[-0.8, -0.8, -0.8], units='norm')
header_text = visual.TextStim(win, pos=(0, 0.75), height=0.06, color='white', bold=True)
main_text = visual.TextStim(win, pos=(0, 0.15), height=0.065, color='white', wrapWidth=1.6)
prompt_text = visual.TextStim(win, pos=(0, -0.55), height=0.055, color='cyan', wrapWidth=1.6)
score_text = visual.TextStim(win, pos=(0, -0.85), height=0.05, color='lightgray')
clock = core.Clock()

# 3. GAME PARAMETERS & PAYOFF MATRIX
N_TRIALS = 5  # Adjust to 20-30 for your final version

# Payoff matrix: (Player Choice, Opponent Choice) -> (Player Points, Opponent Points)
# 'C' = Share (Cooperate), 'D' = Hoard (Defect)
PAYOFFS = {
    ('C', 'C'): (3, 3),  # Both share: Mutual benefit
    ('C', 'D'): (0, 5),  # You share, partner hoards: You suffer
    ('D', 'C'): (5, 0),  # You hoard, partner shares: You exploit partner
    ('D', 'D'): (1, 1)   # Both hoard: Scarcity
}

# Create balanced list of Cognitive Load conditions ('Low' = 2 digits, 'High' = 6 digits)
load_conditions = ['Low'] * (N_TRIALS // 2) + ['High'] * (N_TRIALS // 2)
if exp_info['Condition Order'] == 'Mixed':
    random.shuffle(load_conditions)
elif exp_info['Condition Order'] == 'High_First':
    load_conditions.reverse()

# Initialize ExperimentHandler for clean CSV export
thisExp = data.ExperimentHandler(
    name='MoralPD_CogLoad',
    extraInfo=exp_info,
    dataFileName=filename
)

# 4. HELPER FUNCTIONS
def show_instructions():
    instructions = (
        "CRISIS RESOURCE ALLOCATION TASK\n\n"
        "You and a partner are managing emergency medical supplies over several rounds.\n"
        "In each round, you must hold a secret security code in memory while deciding:\n\n"
        "  [C] SHARE supplies with your partner\n"
        "  [D] HOARD supplies for yourself\n\n"
        "If your partner hoards supplies, you will have the option to\n"
        "PUNISH them (pay 1 of your points to deduct 3 of theirs).\n\n"
        "Press SPACE to begin."
    )
    main_text.setText(instructions)
    main_text.draw()
    win.flip()
    keys = event.waitKeys(keyList=['space', 'escape'])
    if 'escape' in keys:
        core.quit()

def generate_digit_string(load_level):
    length = 2 if load_level == 'Low' else 6
    return ''.join([str(random.randint(0, 9)) for _ in range(length)])

def get_typed_response(prompt_str):
    """Captures typed digits until ENTER is pressed."""
    typed = ""
    while True:
        main_text.setText(f"{prompt_str}\n\n> {typed}_")
        prompt_text.setText("Type the digits and press ENTER")
        main_text.draw()
        prompt_text.draw()
        win.flip()

        keys = event.waitKeys()
        for key in keys:
            if key == 'escape':
                core.quit()
            elif key in ['return', 'num_enter'] and len(typed) > 0:
                return typed
            elif key == 'backspace':
                typed = typed[:-1]
            elif key in ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']:
                typed += key
            elif key.startswith('num_') and key[-1].isdigit():
                typed += key[-1]

# 5. MAIN EXPERIMENT LOOP
show_instructions()

player_score = 10     # Start with a small endowment so punishment is always possible
opponent_score = 10
player_last_move = None  # Tracks previous move for Tit-for-Tat

for trial_num in range(1, N_TRIALS + 1):
    current_load = load_conditions[trial_num - 1]
    target_digits = generate_digit_string(current_load)

    # --- STEP A: COGNITIVE LOAD ENCODING ---
    header_text.setText(f"Round {trial_num} of {N_TRIALS} | Memory Phase")
    main_text.setText(f"Memorize this code:\n\n{target_digits}")
    score_text.setText(f"Your Points: {player_score}  |  Partner Points: {opponent_score}")
    
    header_text.draw()
    main_text.draw()
    score_text.draw()
    win.flip()
    core.wait(2.0)

    # --- STEP B: TIT-FOR-TAT OPPONENT LOGIC ---
    # Cooperates on Round 1; afterwards, mirrors player's previous move
    if trial_num == 1:
        opponent_choice = 'C'
    else:
        opponent_choice = player_last_move

    # --- STEP C: MORAL DILEMMA DECISION ---
    header_text.setText(f"Round {trial_num} of {N_TRIALS} | Moral Decision")
    main_text.setText(
        "Supplies are limited. Your partner is counting on fair distribution.\n"
        "What will you do?"
    )
    prompt_text.setText("Press [C] to SHARE   |   Press [D] to HOARD")
    
    header_text.draw()
    main_text.draw()
    prompt_text.draw()
    score_text.draw()
    win.flip()

    clock.reset()
    keys = event.waitKeys(keyList=['c', 'd', 'escape'])
    decision_rt = clock.getTime()

    if 'escape' in keys:
        core.quit()
    player_choice = keys[0].upper()

    # Calculate base payoffs
    p_gain, o_gain = PAYOFFS[(player_choice, opponent_choice)]
    player_score += p_gain
    opponent_score += o_gain

    # --- STEP D: OUTCOME & ALTRUISTIC PUNISHMENT ---
    p_label = "SHARED" if player_choice == 'C' else "HOARDED"
    o_label = "SHARED" if opponent_choice == 'C' else "HOARDED"
    punished = 0
    punish_rt = None

    outcome_msg = (
        f"You {p_label} (+{p_gain} pts)\n"
        f"Your Partner {o_label} (+{o_gain} pts)"
    )

    header_text.setText(f"Round {trial_num} of {N_TRIALS} | Outcome")
    main_text.setText(outcome_msg)
    score_text.setText(f"Your Points: {player_score}  |  Partner Points: {opponent_score}")

    # Offer punishment ONLY if opponent hoarded and player has at least 1 point
    if opponent_choice == 'D' and player_score >= 1:
        prompt_text.setText(
            "Your partner hoarded supplies!\n"
            "Press [P] to PUNISH (Pay 1 pt to deduct 3 from partner) or [SPACE] to continue"
        )
        header_text.draw()
        main_text.draw()
        prompt_text.draw()
        score_text.draw()
        win.flip()

        clock.reset()
        p_keys = event.waitKeys(keyList=['p', 'space', 'escape'])
        punish_rt = clock.getTime()

        if 'escape' in p_keys:
            core.quit()
        if 'p' in p_keys:
            punished = 1
            player_score -= 1
            opponent_score = max(0, opponent_score - 3)
    else:
        prompt_text.setText("Press [SPACE] to continue")
        header_text.draw()
        main_text.draw()
        prompt_text.draw()
        score_text.draw()
        win.flip()
        keys = event.waitKeys(keyList=['space', 'escape'])
        if 'escape' in keys:
            core.quit()

    # --- STEP E: COGNITIVE LOAD RECALL ---
    header_text.setText(f"Round {trial_num} of {N_TRIALS} | Security Check")
    recalled_digits = get_typed_response("Enter the security code from the start of this round:")
    memory_correct = 1 if recalled_digits == target_digits else 0

    # --- STEP F: LOG TRIAL DATA ---
    thisExp.addData('trial', trial_num)
    thisExp.addData('cognitive_load', current_load)
    thisExp.addData('target_digits', target_digits)
    thisExp.addData('recalled_digits', recalled_digits)
    thisExp.addData('memory_correct', memory_correct)
    thisExp.addData('player_choice', player_choice)
    thisExp.addData('opponent_choice', opponent_choice)
    thisExp.addData('decision_rt', round(decision_rt, 4))
    thisExp.addData('punished', punished)
    thisExp.addData('punish_rt', round(punish_rt, 4) if punish_rt else 'NA')
    thisExp.addData('player_score', player_score)
    thisExp.addData('opponent_score', opponent_score)
    thisExp.nextEntry()

    # Update state for next round's Tit-for-Tat
    player_last_move = player_choice

# ==============================================================================
# 6. END OF EXPERIMENT
# ==============================================================================
header_text.setText("Experiment Complete")
main_text.setText(
    f"Final Score:\nYou: {player_score} pts  |  Partner: {opponent_score} pts\n\n"
    "Thank you for participating! Your data has been saved.\n"
    "Press SPACE to exit."
)
header_text.draw()
main_text.draw()
win.flip()
event.waitKeys(keyList=['space', 'escape'])

thisExp.saveAsWideText(filename + '.csv')
win.close()
core.quit()