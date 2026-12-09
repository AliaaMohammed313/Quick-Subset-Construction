# Quick Subset Construction (QSC)

## Project Overview

This project is an educational Python implementation of **Quick Subset Construction (QSC)**. It takes a Non-deterministic Finite Automaton (NFA) entered by the user and processes it to produce a deterministic automaton (DFA).

The program displays the original NFA, the initial singularities found by the implementation, and the resulting automaton. The result includes its states, the original NFA states represented by each state (extensions), initial state, final states, transitions, and remaining singularities.

## Main QSC Scenarios

- **S0 — Epsilon processing:** Processes epsilon transitions and updates the represented states.
- **S1 — Missing transition:** Handles a symbol for which the current state has no existing transition.
- **S2 — Transition repair:** Repairs an existing transition when its destination does not represent the required set of original NFA states.

The code also contains helper functions for epsilon closure, transition mapping, distance calculation, singularity ordering, unsafe-state detection, state creation, state merging, and displaying the result.

## Requirements

- Python 3.8 or later.
- No external Python packages are required. The program imports `deque` from Python's built-in `collections` module only.

**A `requirements.txt` file is not needed for this version**, because there are no third-party dependencies to install.

## How to Run

### Option 1: Run from Visual Studio

1. Extract the project ZIP file.
2. Open `QSC.sln` in Visual Studio.
3. Open the `QSC.py` source file in the project.
4. Run the Python project using Visual Studio's start/run command.
5. Enter the NFA information in the terminal when prompted.

### Option 2: Run from a terminal

1. Open a terminal in the folder containing `QSC.py`.
2. Run:

```bash
python QSC.py
```

If your system uses `python3`, run:

```bash
python3 QSC.py
```

## How to Enter the NFA

The program asks for the following information:

1. **States:** Enter integer state identifiers separated by commas, for example `0,1,2,3`.
2. **Alphabet:** Enter symbols separated by commas, for example `a,b`.
3. **Initial state:** Enter one integer state identifier.
4. **Final states:** Enter integer state identifiers separated by commas.
5. **Transitions:** Enter one transition per line using this format:

```text
source symbol destination
```

For example:

```text
0 a 1
1 b 2
```

For an epsilon transition, enter `eps` or `epsilon`. The program converts either spelling to the internal epsilon symbol `ε`. After entering all transitions, press **Enter on an empty transition line** to finish the input.

## Program Output

After the input is complete, the program displays:

- The original NFA states, alphabet, initial state, final states, and transitions.
- The initial singularities.
- The resulting QSC states and each state's extension.
- The resulting initial and final states.
- The resulting transitions.
- Any remaining singularities.

## Test Cases and Actual Console Outputs

The four test cases below were run using the submitted `QSC.py` source file. Each code block shows the interactive console session, including the prompts, the values entered, and the program's output. The final `Transition:` line with no value represents pressing Enter on an empty line to finish entering transitions.

### Test Case 1 — Epsilon transition and nondeterminism

**Purpose:** Checks epsilon processing from the initial state and two transitions with the same symbol leaving one state.

**Actual console session:**

```text
Enter the states separated by commas (e.g. 0,1,2,3,4,5): 0,1,2,3,4
Enter the alphabet separated by commas (e.g. a,b): a,b
Enter the initial state: 0
Enter the final states separated by commas (e.g. 5): 4

Enter transitions in this format: source symbol destination
Example: 0 a 1
For epsilon, enter: eps
Press Enter on an empty line when finished.
Transition: 0 eps 1
Transition: 1 a 2
Transition: 1 a 3
Transition: 2 b 4
Transition: 3 b 4
Transition: 

--- Your NFA ---
States: {0, 1, 2, 3, 4}
Alphabet: {'a', 'b'}
Initial state: 0
Final states: {4}
Transitions:
(0, 'ε', 1)
(1, 'a', 2)
(1, 'a', 3)
(2, 'b', 4)
(3, 'b', 4)

Initial singularities:
[(0, 'ε'), (1, 'a')]

========== QSC RESULT ==========

States:
0: extension = [0, 1]
4: extension = [4]
d0: extension = [2, 3]

Initial state:
0

Final states:
{4}

Transitions:
0 --a--> d0
d0 --b--> 4

Remaining singularities:
set()
================================

```

### Test Case 2 — Deterministic NFA without epsilon transitions

**Purpose:** Checks an input automaton that has no epsilon transitions or duplicate transitions for the same state and symbol.

**Actual console session:**

```text
Enter the states separated by commas (e.g. 0,1,2,3,4,5): 0,1,2
Enter the alphabet separated by commas (e.g. a,b): a,b
Enter the initial state: 0
Enter the final states separated by commas (e.g. 5): 2

Enter transitions in this format: source symbol destination
Example: 0 a 1
For epsilon, enter: eps
Press Enter on an empty line when finished.
Transition: 0 a 1
Transition: 1 b 2
Transition: 

--- Your NFA ---
States: {0, 1, 2}
Alphabet: {'a', 'b'}
Initial state: 0
Final states: {2}
Transitions:
(0, 'a', 1)
(1, 'b', 2)

Initial singularities:
[]

========== QSC RESULT ==========

States:
0: extension = [0]
1: extension = [1]
2: extension = [2]

Initial state:
0

Final states:
{2}

Transitions:
0 --a--> 1
1 --b--> 2

Remaining singularities:
set()
================================

```

### Test Case 3 — Nondeterministic transitions

**Purpose:** Checks whether two destinations reached from the same state using the same input symbol are represented by one generated DFA state.

**Actual console session:**

```text
Enter the states separated by commas (e.g. 0,1,2,3,4,5): 0,1,2,3
Enter the alphabet separated by commas (e.g. a,b): a,b
Enter the initial state: 0
Enter the final states separated by commas (e.g. 5): 3

Enter transitions in this format: source symbol destination
Example: 0 a 1
For epsilon, enter: eps
Press Enter on an empty line when finished.
Transition: 0 a 1
Transition: 0 a 2
Transition: 1 b 3
Transition: 2 b 3
Transition: 

--- Your NFA ---
States: {0, 1, 2, 3}
Alphabet: {'a', 'b'}
Initial state: 0
Final states: {3}
Transitions:
(0, 'a', 1)
(0, 'a', 2)
(1, 'b', 3)
(2, 'b', 3)

Initial singularities:
[(0, 'a')]

========== QSC RESULT ==========

States:
0: extension = [0]
3: extension = [3]
d0: extension = [1, 2]

Initial state:
0

Final states:
{3}

Transitions:
0 --a--> d0
d0 --b--> 3

Remaining singularities:
set()
================================

```

### Test Case 4 — Consecutive epsilon transitions

**Purpose:** Checks the epsilon closure when more than one epsilon transition occurs consecutively.

**Actual console session:**

```text
Enter the states separated by commas (e.g. 0,1,2,3,4,5): 0,1,2,3,4
Enter the alphabet separated by commas (e.g. a,b): a,b
Enter the initial state: 0
Enter the final states separated by commas (e.g. 5): 4

Enter transitions in this format: source symbol destination
Example: 0 a 1
For epsilon, enter: eps
Press Enter on an empty line when finished.
Transition: 0 eps 1
Transition: 1 eps 2
Transition: 2 a 3
Transition: 3 b 4
Transition: 

--- Your NFA ---
States: {0, 1, 2, 3, 4}
Alphabet: {'a', 'b'}
Initial state: 0
Final states: {4}
Transitions:
(0, 'ε', 1)
(1, 'ε', 2)
(2, 'a', 3)
(3, 'b', 4)

Initial singularities:
[(0, 'ε')]

========== QSC RESULT ==========

States:
0: extension = [0, 1, 2]
3: extension = [3]
4: extension = [4]

Initial state:
0

Final states:
{4}

Transitions:
0 --a--> 3
3 --b--> 4

Remaining singularities:
set()
================================

```

## Implementation Notes

- A transition is stored as a tuple: `(source, symbol, destination)`.
- Each current state has an extension containing the original NFA state or states it represents.
- Generated states use identifiers such as `d0`, `d1`, and so on.
- The input code expects state identifiers to be integers and alphabet symbols to be individual tokens.
- Each transition must contain exactly three values: source, symbol, and destination.

**Output ordering note:** The implementation prints some Python sets directly (for example, the `States`, `Alphabet`, `Final states`, and `Remaining singularities` lines). Python does not guarantee a fixed display order for set elements. Therefore, the order inside a displayed set may differ between runs or Python environments, even when the set contains the same values. The transcripts above are actual captured runs; compare the contents as well as the transitions if your display order differs.

### Handling Missing Transitions

This implementation follows the transition-processing approach described in the Quick Subset Construction paper. It does not automatically add a dead state for every missing state-symbol pair.

Therefore, the resulting automaton is not necessarily a complete DFA under the strict definition of a complete DFA. Adding a dead state would be a separate completion step, which is not included in the current implementation.

## Original Research Paper

Dusi, M., & Lamperti, G. (2021). **Fixing Nondeterminism in Large Discrete-Event Knowledge.** *Procedia Computer Science, 192*, 407–416.

- **DOI:** [10.1016/j.procs.2021.08.042](https://doi.org/10.1016/j.procs.2021.08.042)
- **Publication page:** [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1877050921015295)
- **Open-access PDF:** [Read the paper](https://iris.uniroma1.it/retrieve/7b9371d9-27a5-4c32-84a1-1499de564c54/Dusi_Fixing-Nondeterminism_2021.pdf)

## Academic Context

This project was developed as an educational implementation of Quick Subset Construction for a Theory of Computation project. The implementation should be evaluated against the assigned research paper and the specific requirements provided for the course.
