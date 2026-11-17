"""Video 10 - Quantum Simulation. One entry per beat (= one audio clip = one `with self.beat():` block).
Written for the ear: "C-NOT", numbers in words. Every number is checked in checks.py."""

BEATS = {
    # ------------------------------------------------------------------ Part 1: why quantum simulation
    "part1": [
        "In nineteen eighty-two, Richard Feynman asked a simple question. Can physics be simulated by a "
        "universal computer?",

        "For the quantum world, his answer was striking. Not efficiently, if the computer is classical.",

        "Here is why. To describe one qubit, we need two complex amplitudes. Two qubits need four. "
        "Every qubit we add doubles the list.",

        "Thirty qubits already need about a billion amplitudes: seventeen gigabytes of memory, "
        "just to store the state.",

        "Forty qubits need about eighteen terabytes. Fifty qubits, about eighteen petabytes. "
        "Each new qubit doubles the memory again.",

        "And that is only a pure state. A general mixed state of n qubits needs four to the n, "
        "minus one, real numbers.",

        "Physicists felt this wall even before Feynman. In nineteen seventy-five, Poplavskii estimated "
        "that a brute-force quantum calculation for a single methane molecule would need ten to the "
        "forty-two grid points.",

        "Sometimes clever approximations shrink the problem enough for a classical computer. But for many "
        "physically important systems, no such approximation is known.",

        "And these systems matter. The Hubbard model of interacting electrons is used to study "
        "superconductivity and magnetism. Spin models like the Ising model describe magnetic materials. "
        "And quantum field theories, such as quantum chromodynamics, can be used to compute constants like "
        "the mass of the proton.",

        "Feynman's way out was to use quantum systems to simulate quantum systems. A quantum computer "
        "holds those two to the n amplitudes in just n qubits.",

        "Today we will see how that works: the quantum simulation algorithm, following Nielsen and "
        "Chuang, section four point seven.",
    ],

    # ------------------------------------------------------------------ Part 2: the task
    "part2": [
        "Simulation means solving differential equations. Given the state of a system now, "
        "find its state later.",

        "For a quantum system, the equation is Schrödinger's: i times the time derivative of psi "
        "equals H psi. We absorb Planck's constant into H.",

        "For a time-independent Hamiltonian, the solution is simple to write: psi of t equals e to the "
        "minus i H t, times psi of zero. The whole task is to build that one unitary.",

        "The catch is its size. For n qubits, H is a two-to-the-n by two-to-the-n matrix. "
        "Exponentiating it directly is exactly the exponential work we want to avoid.",

        "Classical solvers often start with a first-order step: the state a moment later is the state now, "
        "plus its rate of change times delta t. The quantum version would be psi plus delta t equals, "
        "one minus i H delta t, times psi.",

        "But that operator is not unitary. Applied over and over, it slowly breaks the normalization of the "
        "state. Nielsen and Chuang note that such first-order solutions are generally not very satisfactory. "
        "We need something better.",

        "Fortunately, nature is local. Most Hamiltonians are a sum of small pieces, H equals the sum "
        "of H k, where each piece touches only a few particles.",

        "Take a chain of spins: the transverse-field Ising model. Neighbouring spins interact through "
        "Z times Z, and every spin feels a field along x. No term acts on more than two qubits.",

        "Because each term touches only a few particles, the number of terms grows only polynomially with "
        "the number of particles. For our chain of six spins, there are just eleven terms.",

        "Each small piece is easy to exponentiate with a few gates. So why not exponentiate the pieces "
        "one at a time?",
    ],

    # ------------------------------------------------------------------ Part 3: the obstacle
    "part3": [
        "Because the pieces usually do not commute.",

        "If they did, e to the minus i H t would simply be the product of the separate exponentials. "
        "But in the Ising chain, a Z Z term and an X term on the same spin do not commute.",

        "You know commuting operations from everyday life. Two rotations about the same axis can be done "
        "in either order. But rotations about different axes cannot: try it with a book.",

        "The smallest example is a single qubit, with A equal to X and B equal to Z. Their commutator, "
        "X Z minus Z X, is minus two i Y. Not zero.",

        "On the Bloch sphere, the true evolution under X plus Z is one smooth rotation, about a tilted "
        "axis halfway between x and z.",

        "Now try the shortcut. Rotate the full amount about x, then the full amount about z. "
        "We end up somewhere else entirely.",

        "For a time of one, the error is zero point eight, on a scale where two is the largest "
        "possible. The order of operations really matters.",

        "The Baker Campbell Hausdorff formula makes the mismatch precise. Multiplying two exponentials gives "
        "the exponential of the sum, plus one half of the commutator, plus smaller terms. The commutator "
        "is the error.",
    ],

    # ------------------------------------------------------------------ Part 4: the Trotter formula
    "part4": [
        "The answer is to take tiny steps, and to alternate them. Split the time t into n small slices.",

        "In each slice, rotate a little about x, then a little about z. Then repeat, n times.",

        "The Trotter formula guarantees that as n grows, this product approaches the true evolution "
        "exactly, even though A and B do not commute. This is Theorem four point three in Nielsen and "
        "Chuang.",

        "The proof fits in one line of reasoning. For a tiny slice, each exponential is the identity plus "
        "a small term, plus something of order one over n squared. Multiply n such slices, and the "
        "binomial expansion rebuilds the exponential of A plus B, while the leftover terms vanish as n "
        "grows.",

        "Watch the path on the Bloch sphere. With three steps, the zig-zag is crude.",

        "With ten steps, it hugs the true arc. With fifty, you can hardly tell them apart.",

        "Why does it work? For one short step, splitting the exponential costs an error of order "
        "delta t squared, and that error comes from the commutator.",

        "After n steps, these small errors add up to order t squared over n. Double the number of "
        "steps, and the error halves.",

        "We can do better with a symmetric step: half a step of A, a full step of B, then another "
        "half step of A. Now the error per step is of order delta t cubed.",

        "On a logarithmic scale, the difference is clear. The simple formula falls with slope minus one. "
        "The symmetric formula falls with slope minus two.",

        "With sixty-four steps, the error drops from about one percent to below one part in ten thousand.",

        "This changes the budget. To reach an accuracy epsilon, the simple formula needs a number of steps "
        "that grows like one over epsilon. The symmetric formula needs only about one over the square root "
        "of epsilon.",

        "This is the quantum simulation algorithm. The inputs are a sum of local terms, an initial state, "
        "a target time, and an accuracy. Choose a step size for that accuracy, build a circuit for one step, "
        "and repeat it until the final time.",

        "The output is a state whose fidelity with the true one is at least one minus delta, using a number "
        "of operations that grows only polynomially in one over delta.",
    ],

    # ------------------------------------------------------------------ Part 5: circuits and the Ising chain
    "part5": [
        "What does one step look like as a circuit? Let's start with the hardest-looking term in the book: "
        "Z one, Z two, Z three, an interaction that involves all three qubits at once.",

        "The trick is that this term only cares about parity. Its phase is e to the minus i delta t when "
        "the three bits have even parity, and e to the plus i delta t when the parity is odd.",

        "So we compute the parity into an extra qubit with three C-NOTs, rotate that qubit about z, "
        "and then uncompute the parity. The extra qubit returns to zero.",

        "The same circuit works for any number of qubits. X and Y factors are handled by a change of basis: "
        "a Hadamard turns X into Z, and an S dagger followed by a Hadamard turns Y into Z.",

        "So the book's exercise, X one, Y two, Z three, is the same circuit wrapped in these basis changes. "
        "And because nothing here needs the term to be local, even Hamiltonians that couple every qubit at "
        "once can be simulated, as long as each term has this product structure.",

        "For two qubits, the parity trick needs no extra qubit at all. A C-NOT writes the parity onto the "
        "second qubit, a z rotation applies the phase, and a second C-NOT restores it.",

        "For the Ising chain, every Z Z term needs two C-NOTs and one z rotation, and every field term is "
        "a single x rotation. One Trotter step for six spins costs ten C-NOTs and eleven single-qubit "
        "rotations.",

        "Now let's run it. Six spins start pointing up, and we follow their average magnetization in time.",

        "The exact answer, computed here with the full sixty-four by sixty-four matrix, falls to zero "
        "within about two time units. Then, near t equals seven, the magnetization swings back, but "
        "pointing down: a revival caused by the finite length of the chain.",

        "With a coarse step of zero point five, the Trotter circuit gets the timing wrong: its revival "
        "arrives about one time unit late. With zero point two five, it follows the exact curve closely.",

        "With a step of zero point one, the error stays below zero point zero three, after eighty steps "
        "and eight hundred C-NOTs.",

        "In Qiskit, this construction is one line: a Pauli evolution gate with a Lie Trotter synthesis. "
        "Its circuit is exactly the step we built by hand.",
    ],

    # ------------------------------------------------------------------ Part 6: a particle on a line
    "part6": [
        "Quantum simulation is not limited to spins. Nielsen and Chuang also show how to simulate a "
        "particle moving in one dimension.",

        "Put the wavefunction on a grid. With n qubits, we can store two to the n grid points. "
        "Nine qubits give five hundred and twelve.",

        "The Hamiltonian has two parts: kinetic energy, p squared over two m, and potential energy, "
        "V of x. They do not commute, so once again, we Trotterize.",

        "The potential is easy in the position basis: each grid point simply picks up a phase. "
        "The kinetic energy is easy in the momentum basis. And we switch between the two with a quantum "
        "Fourier transform.",

        "One symmetric step reads: half a step of potential phase, a Fourier transform, a full step of "
        "kinetic phase, the inverse transform, and another half step of potential. The same Trotter "
        "recipe, in a new costume.",

        "Here is the result. A wave packet runs into a barrier slightly higher than its average energy. "
        "Part of it tunnels through, and part of it reflects.",

        "About sixty percent ends up on the far side. Every frame was computed with this split-operator "
        "method, and it agrees with the exact solution to about one part in a thousand.",
    ],

    # ------------------------------------------------------------------ Part 7: limits and outlook
    "part7": [
        "Quantum simulation is powerful, but it has honest limits.",

        "First, the final state lives inside the quantum computer. We cannot read out all two to the n "
        "amplitudes. We must choose the measurement cleverly, and repeat the simulation to gather statistics.",

        "Second, not every Hamiltonian can be simulated efficiently. As we saw in the last video, most "
        "unitaries need exponentially many gates. Nature's local Hamiltonians are the structured exception.",

        "Third, some questions are still open. Whether a quantum computer can prepare thermal equilibrium "
        "states efficiently in general is not known. And identical particles, bosons and fermions, need "
        "extra care with symmetry.",

        "Still, the core idea is beautifully simple. Break the evolution into small local steps, and let a "
        "controllable quantum system imitate nature, one step at a time.",

        "Let's recap. Classical simulation of quantum systems costs exponential memory. Local Hamiltonians "
        "split into small pieces. The Trotter formula stitches their evolutions together with controlled "
        "error. And each piece becomes a short circuit of C-NOTs and rotations.",

        "And did you notice the quantum Fourier transform in the particle simulation? It is one of the most "
        "important tools in quantum computing, and it is the subject of the next video.",
    ],
}
