
from collections import deque

EPSILON = "ε"


# =========================================================
# 1. CREATE THE AUTOMATON
# =========================================================

def create_nfa(states, alphabet, initial, final, transitions):
    """
    Create the original NFA and a working copy for QSC.

    Each transition is represented as:
        (source, symbol, destination)

    Each current state has an extension:
        extension[state] = set of original NFA states
    """

    nfa = {
        "states": set(states),
        "alphabet": set(alphabet),
        "initial": initial,
        "final": set(final),
        "transitions": set(transitions)
    }

    # The working automaton starts as a copy of the NFA.
    dfa = {
        "states": set(states),
        "initial": initial,
        "transitions": set(transitions),

        # Initially, each state represents itself.
        "extensions": {
            state: {state} for state in states
        },

        # States that represent at least one original final state
        # are considered final.
        "final": set(final),

        # Singularities that still need processing.
        "singularities": set(),

        # Used to generate unique identifiers for new states.
        "next_id": 0
    }

    return nfa, dfa


# =========================================================
# 2. BASIC TRANSITION FUNCTIONS
# =========================================================

def outgoing_transitions(state, automaton, symbol=None):
    """Return transitions leaving a particular state."""

    result = []

    for source, label, destination in automaton["transitions"]:
        if source != state:
            continue

        if symbol is None or label == symbol:
            result.append((source, label, destination))

    return result


def epsilon_closure(states, automaton):
    """
    Find all states reachable through zero or more
    epsilon transitions.
    """

    closure = set(states)
    queue = deque(states)

    while queue:
        current = queue.popleft()

        for _, symbol, destination in outgoing_transitions(
            current, automaton, EPSILON
        ):
            if destination not in closure:
                closure.add(destination)
                queue.append(destination)

    return closure


def get_mapping(state_extension, symbol, nfa):
    """
    Find all original NFA states reachable from the
    given extension using one transition with this symbol.

    This function does not calculate epsilon closure.
    """

    destinations = set()

    for source in state_extension:
        for transition_source, label, destination in nfa["transitions"]:

            if transition_source == source and label == symbol:
                destinations.add(destination)

    return destinations


# =========================================================
# 3. CALCULATE DISTANCES
# =========================================================

def calculate_distances(automaton):
    """
    Calculate the shortest number of transitions from
    the initial state to every reachable current state.
    """

    distances = {
        state: float("inf") for state in automaton["states"]
    }

    initial = automaton["initial"]
    distances[initial] = 0

    queue = deque([initial])

    while queue:
        current = queue.popleft()

        for _, _, destination in outgoing_transitions(
            current, automaton
        ):
            new_distance = distances[current] + 1

            if new_distance < distances[destination]:
                distances[destination] = new_distance
                queue.append(destination)

    return distances


# =========================================================
# 4. ORDER SINGULARITIES
# =========================================================

def state_order(state):
    """
    Give state identifiers a stable order.

    Generated states use identifiers such as d0, d1, d2.
    """

    return (str(type(state)), str(state))


def singularity_order(singularity, distances):
    """
    Sort singularities by:
    1. Distance from the initial state.
    2. State identifier.
    3. Symbol, with epsilon first.
    """

    state, symbol = singularity

    symbol_order = (
        0 if symbol == EPSILON else 1,
        str(symbol)
    )

    return (
        distances.get(state, float("inf")),
        state_order(state),
        symbol_order
    )


def sort_singularities(automaton):
    """Return the current singularities in processing order."""

    distances = calculate_distances(automaton)

    return sorted(
        automaton["singularities"],
        key=lambda item: singularity_order(item, distances)
    )


# =========================================================
# 5. FIND INITIAL SINGULARITIES
# =========================================================

def find_singularities(nfa, dfa):
    """
    Apply the three initial marking rules from the paper.

    Rule 1:
        An epsilon transition leaves the initial state.

    Rule 2:
        A transition leads to a state with an outgoing
        epsilon transition.

    Rule 3:
        Two or more transitions with the same
        non-epsilon symbol leave the same state.
    """

    singularities = set()

    # Rule 1: epsilon transition leaving the initial state.
    for transition in dfa["transitions"]:

        source, symbol, destination = transition

        if source == dfa["initial"] and symbol == EPSILON:
            singularities.add((source, EPSILON))

    # Rule 2: a transition leads to a state with
    # an outgoing epsilon transition.
    for source, symbol, destination in dfa["transitions"]:

        if symbol == EPSILON:
            continue

        if outgoing_transitions(destination, dfa, EPSILON):
            singularities.add((source, symbol))

    # Rule 3: multiple transitions with the same
    # non-epsilon symbol leave one state.
    for state in dfa["states"]:

        for symbol in nfa["alphabet"]:

            matching = outgoing_transitions(
                state, dfa, symbol
            )

            if len(matching) > 1:
                singularities.add((state, symbol))

    dfa["singularities"] = singularities


# =========================================================
# 6. FIND UNSAFE STATES
# =========================================================

def find_unsafe_states(destination_states, current_singularity, dfa):
    """
    Apply Definition 1 (Safety) from the paper.

    A destination is safe if:
    - It is the initial state, OR
    - It has an incoming transition from a state whose
      singularity comes before the current singularity,
      and that source state has a suitable distance.

    All other destinations are unsafe.
    """

    distances = calculate_distances(dfa)

    current_state, current_symbol = current_singularity

    current_order = singularity_order(
        current_singularity, distances
    )

    unsafe = set()

    for destination in destination_states:

        # The initial state is always safe.
        if destination == dfa["initial"]:
            continue

        safe = False

        # Look for an incoming transition that satisfies
        # the safety definition.
        for source, symbol, target in dfa["transitions"]:

            if target != destination:
                continue

            if distances.get(source, float("inf")) > distances.get(
                current_state, float("inf")
            ):
                continue

            incoming_singularity = (source, symbol)

            incoming_order = singularity_order(
                incoming_singularity, distances
            )

            if incoming_order < current_order:
                safe = True
                break

        if not safe:
            unsafe.add(destination)

    return unsafe


# =========================================================
# 7. CREATE STATES AND THEIR SINGULARITIES
# =========================================================

def create_new_state(extension, nfa, dfa):
    """
    Create a new current state.

    Its extension is a subset of original NFA states.
    """

    state_id = f"d{dfa['next_id']}"
    dfa["next_id"] += 1

    while state_id in dfa["states"]:
        state_id = f"d{dfa['next_id']}"
        dfa["next_id"] += 1

    dfa["states"].add(state_id)

    dfa["extensions"][state_id] = set(extension)

    # A state is final if its extension contains
    # at least one original final state.
    if set(extension) & nfa["final"]:
        dfa["final"].add(state_id)

    create_singularities_for_state(state_id, nfa, dfa)

    return state_id



def create_singularities_for_state(state, nfa, dfa):
    """
    Schedule all outgoing transitions of a newly
    created state for processing.

    Every symbol with a non-empty mapping must be
    processed, including deterministic transitions.
    """

    extension = dfa["extensions"][state]

    for symbol in nfa["alphabet"]:

        destinations = get_mapping(
            extension, symbol, nfa
        )

        if destinations:
            dfa["singularities"].add((state, symbol))




# =========================================================
# 8. REMOVE STATES AND TRANSITIONS
# =========================================================

def remove_states(states_to_remove, dfa):
    """Remove states and all transitions connected to them."""

    states_to_remove = set(states_to_remove)

    dfa["states"] -= states_to_remove

    dfa["transitions"] = {
        (source, symbol, destination)
        for source, symbol, destination in dfa["transitions"]
        if source not in states_to_remove
        and destination not in states_to_remove
    }

    for state in states_to_remove:
        dfa["extensions"].pop(state, None)
        dfa["final"].discard(state)

    dfa["singularities"] = {
        (state, symbol)
        for state, symbol in dfa["singularities"]
        if state not in states_to_remove
    }


# =========================================================
# 9. SCENARIO S0
# =========================================================

def process_s0(nfa, dfa):
    """
    Process epsilon transitions leaving the initial state.

    Main steps:
    1. Calculate epsilon closure.
    2. Calculate the combined extension.
    3. Find unsafe states.
    4. Extend the initial state.
    5. Remove epsilon transitions leaving it.
    6. Preserve necessary outgoing transitions.
    7. Remove unsafe states and their transitions.
    """

    initial = dfa["initial"]
    current_singularity = (initial, EPSILON)

    # Step 1: Calculate epsilon closure.
    closure = epsilon_closure({initial}, dfa)

    # Step 2: Calculate the combined extension.
    new_extension = set()

    for state in closure:
        new_extension.update(dfa["extensions"][state])

    # Step 3: Find unsafe states.
    unsafe = find_unsafe_states(
        closure, current_singularity, dfa
    )

    # Step 4: Extend the initial state.
    dfa["extensions"][initial] = new_extension

    if new_extension & nfa["final"]:
        dfa["final"].add(initial)
    else:
        dfa["final"].discard(initial)

    # Create relevant singularities for the updated initial state.
    create_singularities_for_state(initial, nfa, dfa)

    # Step 5: Remove epsilon transitions leaving the initial state.
    dfa["transitions"] = {
        (source, symbol, destination)
        for source, symbol, destination in dfa["transitions"]
        if not (source == initial and symbol == EPSILON)
    }

    # Step 6: Preserve outgoing transitions from unsafe states
    # that lead outside the unsafe set.
    for source, symbol, destination in list(dfa["transitions"]):

        if source in unsafe and symbol != EPSILON:
            if destination not in unsafe:
                dfa["transitions"].add(
                    (initial, symbol, destination)
                )

    # Step 7: Remove transitions entering unsafe states
    # from outside the unsafe set.
    for source, symbol, destination in list(dfa["transitions"]):

        if source not in unsafe and destination in unsafe:

            dfa["transitions"].discard(
                (source, symbol, destination)
            )

            if symbol != EPSILON:
                dfa["singularities"].add((source, symbol))

    # Remove unsafe states and their remaining transitions.
    remove_states(unsafe, dfa)

    # Remove the processed epsilon singularity.
    dfa["singularities"].discard(current_singularity)


# =========================================================
# 10. MERGE STATES WITH IDENTICAL EXTENSIONS
# =========================================================

def merge_states(state_to_remove, state_to_keep, dfa):
    """
    Merge two states with identical extensions.

    Keep one state and redirect all transitions
    connected to the removed state.
    """

    if state_to_remove == state_to_keep:
        return state_to_keep

    # Redirect transitions entering or leaving the removed state.
    updated_transitions = set()

    for source, symbol, destination in dfa["transitions"]:

        if source == state_to_remove:
            source = state_to_keep

        if destination == state_to_remove:
            destination = state_to_keep

        updated_transitions.add((source, symbol, destination))

    dfa["transitions"] = updated_transitions

    # Transfer final-state status.
    if state_to_remove in dfa["final"]:
        dfa["final"].add(state_to_keep)

    # Transfer singularities to the preserved state.
    for state, symbol in list(dfa["singularities"]):

        if state == state_to_remove:
            dfa["singularities"].discard((state, symbol))
            dfa["singularities"].add((state_to_keep, symbol))

    # Remove the old state.
    dfa["states"].discard(state_to_remove)
    dfa["extensions"].pop(state_to_remove, None)
    dfa["final"].discard(state_to_remove)

    # Check for newly required singularities.
    create_singularities_for_state(
        state_to_keep, ORIGINAL_NFA, dfa
    )

    return state_to_keep


# =========================================================
# 11. SCENARIO S1
# =========================================================

def process_s1(state, symbol, destinations, nfa, dfa):
    """
    Process a missing transition.

    Main steps:
    1. Calculate the required destination extension.
    2. Search for an existing state with that extension.
    3. Reuse it if found.
    4. Otherwise, create a new state.
    5. Add the required transition.
    """

    # Step 1: Find a state with the required extension.
    existing_state = None

    for candidate in dfa["states"]:

        if dfa["extensions"][candidate] == destinations:
            existing_state = candidate
            break

    # Step 2: Reuse an existing state if possible.
    if existing_state is not None:

        dfa["transitions"].add(
            (state, symbol, existing_state)
        )

        return existing_state

    # Step 3: Otherwise, create a new state.
    new_state = create_new_state(
        destinations, nfa, dfa
    )

    # Step 4: Add the transition.
    dfa["transitions"].add(
        (state, symbol, new_state)
    )

    return new_state


# =========================================================
# 12. SCENARIO S2
# =========================================================

def process_s2(state, symbol, destinations, nfa, dfa):
    """
    Repair an existing transition that needs adjustment.

    Main steps:
    1. Find current destination states.
    2. Find unsafe destination states.
    3. Create a new state with the required extension.
    4. Remove old transitions with this symbol.
    5. Preserve necessary outgoing transitions.
    6. Remove transitions entering unsafe states.
    7. Remove unsafe states.
    8. Add the corrected transition.
    9. Merge states with identical extensions.
    """

    current_singularity = (state, symbol)

    # Step 1: Find the current destination states.
    current_destinations = {
        destination
        for source, label, destination in dfa["transitions"]
        if source == state and label == symbol
    }

    # Step 2: Find unsafe states.
    unsafe = find_unsafe_states(
        current_destinations, current_singularity, dfa
    )

    # Step 3: Create a new state with the required extension.
    new_state = create_new_state(
        destinations, nfa, dfa
    )

    # Step 4: Remove old transitions leaving this state
    # with the current symbol.
    dfa["transitions"] = {
        (source, label, destination)
        for source, label, destination in dfa["transitions"]
        if not (source == state and label == symbol)
    }

    # Step 5: Preserve outgoing transitions from unsafe states
    # that lead outside the unsafe set.
    for source, label, destination in list(dfa["transitions"]):

        if source in unsafe and label != EPSILON:
            if destination not in unsafe:
                dfa["transitions"].add(
                    (new_state, label, destination)
                )

    # Step 6: Remove transitions entering unsafe states
    # from outside the unsafe set.
    for source, label, destination in list(dfa["transitions"]):

        if source not in unsafe and destination in unsafe:

            dfa["transitions"].discard(
                (source, label, destination)
            )

            if label != EPSILON:
                dfa["singularities"].add((source, label))

    # Step 7: Remove unsafe states.
    remove_states(unsafe, dfa)

    # Step 8: Add the corrected transition.
    dfa["transitions"].add(
        (state, symbol, new_state)
    )

    # Step 9: Merge states with identical extensions.
    matching_state = None

    for candidate in dfa["states"]:

        if candidate == new_state:
            continue

        if dfa["extensions"][candidate] == destinations:
            matching_state = candidate
            break

    if matching_state is not None:
        merge_states(new_state, matching_state, dfa)

    return matching_state if matching_state is not None else new_state


# =========================================================
# 13. MAIN QUICK SUBSET CONSTRUCTION ALGORITHM
# =========================================================

def quick_subset_construction(nfa, dfa):
    """
    Main QSC algorithm.

    First process S0 if the initial state has an
    epsilon singularity.

    Then repeatedly process the first singularity:
    - S1: no transition with this symbol exists.
    - S2: an existing transition needs repair.
    """

    # Process S0 first, if necessary.
    if (dfa["initial"], EPSILON) in dfa["singularities"]:
        process_s0(nfa, dfa)

    # Continue until all singularities are processed.
    while dfa["singularities"]:

        ordered = sort_singularities(dfa)

        state, symbol = ordered[0]

        # A state may have been removed during an earlier repair.
        if state not in dfa["states"]:
            dfa["singularities"].discard((state, symbol))
            continue

        # Calculate the required mapping from the original NFA.
        destinations = get_mapping(
            dfa["extensions"][state],
            symbol,
            nfa
        )

        # Find current transitions with this symbol.
        existing = outgoing_transitions(
            state, dfa, symbol
        )

        # SCENARIO S1:
        # No transition with this symbol leaves the state.
        if not existing:

            process_s1(
                state, symbol, destinations, nfa, dfa
            )

        # SCENARIO S2:
        # An existing transition needs to be repaired.
        else:

            needs_repair = (
                len(existing) > 1
                or any(
                    dfa["extensions"][destination] != destinations
                    or outgoing_transitions(
                        destination, dfa, EPSILON
                    )
                    for _, _, destination in existing
                )
            )

            if needs_repair:

                process_s2(
                    state, symbol, destinations, nfa, dfa
                )

        # Remove the singularity that was just processed.
        dfa["singularities"].discard((state, symbol))

    return dfa


# =========================================================
# 14. DISPLAY THE RESULT
# =========================================================

def display_dfa(dfa):
    """Display the resulting automaton."""

    print("\n========== QSC RESULT ==========")

    print("\nStates:")

    for state in sorted(dfa["states"], key=state_order):
        print(
            f"{state}: extension = "
            f"{sorted(dfa['extensions'][state], key=state_order)}"
        )

    print("\nInitial state:")
    print(dfa["initial"])

    print("\nFinal states:")
    print(dfa["final"])

    print("\nTransitions:")

    for source, symbol, destination in sorted(
        dfa["transitions"],
        key=lambda t: (
            state_order(t[0]),
            str(t[1]),
            state_order(t[2])
        )
    ):
        print(f"{source} --{symbol}--> {destination}")

    print("\nRemaining singularities:")
    print(dfa["singularities"])

    print("================================")



# =========================================================
# 15. TEST EXAMPLE
# =========================================================

if __name__ == "__main__":

    EPSILON = "ε"

    # 1. Get the states
    states = set(map(int, input(
        "Enter the states separated by commas (e.g. 0,1,2,3,4,5): "
    ).split(",")))

    # 2. Get the alphabet
    alphabet = set(input(
        "Enter the alphabet separated by commas (e.g. a,b): "
    ).replace(" ", "").split(","))

    # 3. Get the initial state
    initial = int(input("Enter the initial state: "))

    # 4. Get the final states
    final = set(map(int, input(
        "Enter the final states separated by commas (e.g. 5): "
    ).split(",")))

    # 5. Get the transitions
    transitions = set()

    print("\nEnter transitions in this format: source symbol destination")
    print("Example: 0 a 1")
    print("For epsilon, enter: eps")
    print("Press Enter on an empty line when finished.")

    while True:
        line = input("Transition: ").strip()

        if line == "":
            break

        source, symbol, destination = line.split()

        source = int(source)
        destination = int(destination)

        if symbol.lower() in {"eps", "epsilon"}:
            symbol = EPSILON

        transitions.add((source, symbol, destination))

    # 6. Display the original NFA
    print("\n--- Your NFA ---")
    print("States:", states)
    print("Alphabet:", alphabet)
    print("Initial state:", initial)
    print("Final states:", final)
    print("Transitions:")

    for transition in sorted(transitions, key=str):
        print(transition)

    # 7. Create the original NFA and its working copy
    nfa, dfa = create_nfa(
        states,
        alphabet,
        initial,
        final,
        transitions
    )

    # 8. Make the original NFA available to the merge helper
    ORIGINAL_NFA = nfa

    # 9. Find the initial singularities
    find_singularities(nfa, dfa)

    print("\nInitial singularities:")
    print(sort_singularities(dfa))

    # 10. Run Quick Subset Construction
    result = quick_subset_construction(nfa, dfa)

    # 11. Display the final DFA
    display_dfa(result)



