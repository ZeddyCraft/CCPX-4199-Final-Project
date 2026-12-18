import os
import random
import matplotlib
matplotlib.use('Agg')  # Prevents GUI backend conflicts with PsychoPy
import matplotlib.pyplot as plt
from psychopy import core, data, event, gui, visual
from psychopy.gui import DlgFromDict
from psychopy.visual import Window

# EXPERIMENT SETUP & PARTICIPANT DIALOG
exp_info = {
    'Participant ID': '001',
    'Condition Order': ['Mixed', 'Low_First', 'High_First']
}
dlg = gui.DlgFromDict(dictionary=exp_info, title="Resource Allocation Study")
if not dlg.OK:
    core.quit()

if not os.path.exists('data'):
    os.makedirs('data')

filename = f"data/sub-{exp_info['Participant ID']}_{data.getDateStr()}"

# WINDOW & STIMULI SETUP
win = visual.Window(size=(1024, 768), color=[-0.8, -0.8, -0.8], units='norm')

header_text = visual.TextStim(win, pos=(0, 0.78), height=0.06, color='white', bold=True)
main_text = visual.TextStim(win, pos=(0, 0.15), height=0.065, color='white', wrapWidth=1.6)
prompt_text = visual.TextStim(win, pos=(0, -0.55), height=0.055, color='cyan', wrapWidth=1.6)
score_text = visual.TextStim(win, pos=(0, -0.85), height=0.05, color='lightgray')

clock = core.Clock()

# PARAMETERS & PAYOFF MATRIX FOR GAME
N_TRIALS = 20        # Switch to 20 for the full trial
NOISE_RATE = 0.20   # 20% probability of unprovoked partner defection after Round 1
PAYOFFS = {
    ('C', 'C'): (3, 3),  # Both share = Mutual benefit
    ('C', 'D'): (0, 5),  # You share, partner hoards = Your partner exploits you
    ('D', 'C'): (5, 0),  # You hoard, partner shares = You exploit your partner
    ('D', 'D'): (1, 1)   # Both hoard = Scarcity
}

# SETTING UP COGNTIIVE LOAD CONDITIONS FOR ANY N_TRIALS
half_trials = N_TRIALS // 2 # Divides the total number of trials in half to assign cognitive load equally
load_conditions = ['Low'] * half_trials + ['High'] * (N_TRIALS - half_trials) # Low assigned to half trials while High is assigned the difference in total trials and half trials

if exp_info['Condition Order'] == 'Mixed': # If Mixed is selected, takes the load condition and shuffles it
    random.shuffle(load_conditions)
elif exp_info['Condition Order'] == 'High_First': # If High is selected, reverses the default order so that it's High to Low. 
    load_conditions.reverse()

thisExp = data.ExperimentHandler( # Establishes the Experiment Handler
    name='MoralPD_CogLoad_Noise',
    extraInfo=exp_info,
    dataFileName=filename
)

# HELPER FUNCTIONS
def show_instructions(): # Setup and Display Instructions
    instructions = (
        "CRISIS RESOURCE ALLOCATION TASK\n\n"
        "You and your partner are managing emergency medical supplies over several rounds.\n"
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
    if not keys or 'escape' in keys:
        core.quit()

# Generate the security code to memorize
def generate_digit_string(load_level): 
    length = 2 if load_level == 'Low' else 6 # If cognitive load assignment is "Low", generate 2 numbers of code, else 6 numbers
    return ''.join([str(random.randint(0, 9)) for _ in range(length)]) # Code can range between 0 - 9

# Tit-for-Tat Partner's Function
def get_opponent_move(trial_num, player_last_move, noise_rate): # Takes in inputs from the trial loop
    """Tit-for-Tat opponent logic."""
    if trial_num == 1 or player_last_move is None: # For round 1, opponent chooses to Cooperate (C)
        return 'C', 0

    base_move = player_last_move # Round 2 and onwards, opponent mirrors player's move
    is_noise = 0

    if base_move == 'C' and random.random() < noise_rate: # When noise rate is greater, opponent will then deflect (D)
        opponent_choice = 'D'
        is_noise = 1
    else:
        opponent_choice = base_move

    return opponent_choice, is_noise # Returns the values to the trial to be displayed

def get_typed_response(prompt_str): # Receives input for the memorized code
    """Captures typed digits until ENTER is pressed."""
    typed = ""
    event.clearEvents()
    while True: # keeps the display loop active while it's receiving input, until the return key is pressed
        main_text.setText(f"{prompt_str}\n\n> {typed}_")
        prompt_text.setText("Type the digits and press ENTER")
        main_text.draw()
        prompt_text.draw()
        win.flip()

        keys = event.waitKeys()
        if not keys:
            continue
        for key in keys: # functions for different keys pressed in the display loop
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

def generate_cooperation_plot(records, base_filename, participant_id): # setting for plot generating after experiment
    """
    Computes Cooperation Rate (% 'C') for Low vs. High cognitive load,
    saves a high-res PNG chart, and returns the image path.
    """
    low_choices = [r['player_choice'] for r in records if r['cognitive_load'] == 'Low'] # record player's choices and filtering them into the cognitive load assigned
    high_choices = [r['player_choice'] for r in records if r['cognitive_load'] == 'High']

    low_rate = (low_choices.count('C') / len(low_choices) * 100) if low_choices else 0.0 # calculate ratings into percentages
    high_rate = (high_choices.count('C') / len(high_choices) * 100) if high_choices else 0.0

    conditions = ['Low Load\n(2 Digits)', 'High Load\n(6 Digits)'] # set up labels for the x-axis, and assigning colors
    rates = [low_rate, high_rate]
    colors = ['#4C9F70', '#E07A5F']

    fig, ax = plt.subplots(figsize=(6, 4.2), dpi=150) # Creating the figure & bars
    bars = ax.bar(conditions, rates, color=colors, width=0.5, edgecolor='black', linewidth=1)

    ax.set_ylim(0, 110) # Formatting axes and grid
    ax.set_ylabel('Cooperation Rate (% Share)', fontsize=11, fontweight='bold')
    ax.set_title(f'Cooperation Rate by Cognitive Load (Sub-{participant_id})', fontsize=12, fontweight='bold', pad=12)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='y', linestyle='--', alpha=0.4)

    for bar, rate in zip(bars, rates): # Labeling percentage above bar
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 3,
            f'{rate:.1f}%',
            ha='center',
            va='bottom',
            fontsize=11,
            fontweight='bold'
        )

    plt.tight_layout() 
    chart_path = f"{base_filename}_coop_by_load.png"
    plt.savefig(chart_path)
    plt.close(fig)
    return chart_path

# MAIN EXPERIMENT LOOP
show_instructions()

# Default scores and record
player_score = 10
opponent_score = 10
player_last_move = None
trial_records = []

for trial_num in range(1, N_TRIALS + 1):
    current_load = load_conditions[trial_num - 1]
    target_digits = generate_digit_string(current_load)

    # COGNITIVE LOAD ENCODING
    header_text.setText(f"Round {trial_num} of {N_TRIALS} | Memory Phase")
    main_text.setText(f"Memorize this code:\n\n{target_digits}")
    score_text.setText(f"Your Points: {player_score}  |  Partner Points: {opponent_score}")
    
    header_text.draw()
    main_text.draw()
    score_text.draw()
    win.flip()
    core.wait(2.0)

    # STOCHASTIC TIT-FOR-TAT OPPONENT LOGIC
    opponent_choice, is_noise_trial = get_opponent_move( # Computes and stores partner's move
        trial_num, player_last_move, NOISE_RATE
    )

    # MORAL DILEMMA DECISION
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

    event.clearEvents()
    clock.reset()
    keys = event.waitKeys(keyList=['c', 'd', 'escape'])
    decision_rt = clock.getTime()

    if not keys or 'escape' in keys:
        core.quit()
    player_choice = keys[0].upper()

    # Add a brief delay to simulate partner's deliberation
    header_text.setText(f"Round {trial_num} of {N_TRIALS} | Waiting")
    main_text.setText("Waiting for partner's decision...")
    header_text.draw()
    main_text.draw()
    score_text.draw()
    win.flip()
    core.wait(random.uniform(0.8, 1.8))

    # Calculate base payoffs
    p_gain, o_gain = PAYOFFS[(player_choice, opponent_choice)]
    player_score += p_gain
    opponent_score += o_gain

    # OUTCOME & ALTRUISTIC PUNISHMENT
    p_label = "SHARED" if player_choice == 'C' else "HOARDED"
    o_label = "SHARED" if opponent_choice == 'C' else "HOARDED"
    punished = 0 ## Sets safe default values for every round, gets logged into the csv
    punish_rt = None

    outcome_msg = (
        f"You {p_label} (+{p_gain} pts)\n"
        f"Your Partner {o_label} (+{o_gain} pts)"
    )

    header_text.setText(f"Round {trial_num} of {N_TRIALS} | Outcome")
    main_text.setText(outcome_msg)
    score_text.setText(f"Your Points: {player_score}  |  Partner Points: {opponent_score}")

    if opponent_choice == 'D' and player_score >= 1: ## Unlocks the punishment screen ONLY when the partner hoarded AND the participant can afford the 1-point cost.
        prompt_text.setText(
            "Your partner hoarded supplies!\n"
            "Press [P] to PUNISH (Pay 1 pt to deduct 3 from partner) or [SPACE] to continue"
        )
        header_text.draw()
        main_text.draw()
        prompt_text.draw()
        score_text.draw()
        win.flip()

        event.clearEvents()
        clock.reset()
        p_keys = event.waitKeys(keyList=['p', 'space', 'escape'])
        punish_rt = clock.getTime()

        if not p_keys or 'escape' in p_keys:
            core.quit()
        if 'p' in p_keys:
            punished = 1
            player_score -= 1 
            opponent_score = max(0, opponent_score - 3) ## Subtracts 3 points from your partner while preventing their score from dropping below 0
    else:
        prompt_text.setText("Press [SPACE] to continue")
        header_text.draw()
        main_text.draw()
        prompt_text.draw()
        score_text.draw()
        win.flip()

        event.clearEvents()
        keys = event.waitKeys(keyList=['space', 'escape'])
        if not keys or 'escape' in keys:
            core.quit()

    # COGNITIVE LOAD RECALL
    header_text.setText(f"Round {trial_num} of {N_TRIALS} | Security Check") 
    recalled_digits = get_typed_response("Enter the security code from the start of this round:")
    memory_correct = 1 if recalled_digits == target_digits else 0

    # LOG THE TRIAL DATA (Experiment Handler)
    thisExp.addData('trial', trial_num)
    thisExp.addData('cognitive_load', current_load)
    thisExp.addData('target_digits', target_digits)
    thisExp.addData('recalled_digits', recalled_digits)
    thisExp.addData('memory_correct', memory_correct)
    thisExp.addData('player_choice', player_choice)
    thisExp.addData('opponent_choice', opponent_choice)
    thisExp.addData('is_noise_trial', is_noise_trial)
    thisExp.addData('decision_rt', round(decision_rt, 4))
    thisExp.addData('punished', punished)
    thisExp.addData('punish_rt', round(punish_rt, 4) if punish_rt else 'NA')
    thisExp.addData('player_score', player_score)
    thisExp.addData('opponent_score', opponent_score)
    thisExp.nextEntry()

    trial_records.append({ ## Appends all trial data into csv file
        'cognitive_load': current_load,
        'player_choice': player_choice
    })
    player_last_move = player_choice

# SAVE DATA, GENERATE VISUALIZATION #1, & END EXPERIMENT
thisExp.saveAsWideText(filename + '.csv') # Exports all trials into a spreadsheet
chart_file = generate_cooperation_plot(trial_records, filename, exp_info['Participant ID']) # builds a bar chart PNG

result_chart = visual.ImageStim(win, image=chart_file, pos=(0, -0.02), size=(1.15, 0.85)) # Generates the PNG chart

header_text.setText("Experiment Complete — Summary Results")
main_text.setPos((0, 0.58))
main_text.setHeight(0.05)
main_text.setText(f"Final Score — You: {player_score} pts  |  Partner: {opponent_score} pts")

prompt_text.setPos((0, -0.62))
prompt_text.setText("Data & chart saved to data/\nPress SPACE to exit.")

# Loads/Draws the texts and chart at the end
header_text.draw()
main_text.draw()
result_chart.draw()
prompt_text.draw()
win.flip()

event.waitKeys(keyList=['space', 'escape']) # Waits for 'Space' or 'Escape' to be pressed before closing

win.close()
core.quit()
