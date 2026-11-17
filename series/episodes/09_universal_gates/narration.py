"""Narration for Video 9, split into beats.

One beat = one audio clip = one block of animation in the scene.
Edit text here, then rerun `python tts.py <key>`; only changed beats are regenerated.
Spelling is for the voice: "C-NOT", "R z of beta", numbers written out.
"""

BEATS = {
    # ------------------------------------------------------------------ Part 1
    "part1": [
        "In the last video, we built quantum circuits from gates: single-qubit rotations, "
        "the C-NOT, and the circuit that creates a Bell state.",

        "Today we ask a deeper question. How can a small collection of quantum gates "
        "implement an arbitrary quantum computation?",

        "A quantum computation on n qubits is a unitary operation: a two-to-the-n by "
        "two-to-the-n matrix that preserves the length of every state.",

        "Even for three qubits, that is an eight by eight matrix, with sixty-four complex entries.",

        "Real hardware offers only a handful of elementary gates. So we need a guarantee "
        "that every unitary can be built from that handful.",

        "Here is the definition. A set of gates is universal if any unitary operation can be "
        "approximated to arbitrary accuracy, by a circuit that uses only gates from the set.",

        "Notice the word, approximated. There are two kinds of construction.",

        "In an exact construction, the circuit equals the target unitary. This is possible when "
        "the gate set is continuous: for example, every single-qubit rotation, together with C-NOT.",

        "In an approximate construction, the circuit comes within any error we choose of the target. "
        "That is the best a finite gate set can do.",

        "A finite set of gates produces only countably many circuits. But the unitaries form a continuum.",

        "To make approximation precise, we compare the target, U, with the operation we actually "
        "implement, V.",

        "The error is the largest distance between U acting on a state, and V acting on the same state, "
        "taken over all normalised states.",

        "If this error is small, every measurement gives almost the same statistics. "
        "Outcome probabilities can differ by at most twice the error.",

        "We will follow three steps, from Nielsen and Chuang.",

        "First, any unitary splits exactly into simple pieces.",

        "Second, single-qubit gates and C-NOT build those pieces exactly.",

        "Third, a finite toolbox approximates the single-qubit gates, as closely as we like.",
    ],

    # ------------------------------------------------------------------ Part 2
    "part2": [
        "Start with one qubit. On the Bloch sphere, every single-qubit unitary acts as a rotation, "
        "up to a global phase.",

        "A global phase is an overall factor, e to the i alpha, that changes no measurement outcome. "
        "We can ignore it physically, but we keep track of it in the algebra.",

        "The rotation gates, R x, R y and R z, turn the sphere about the x, y and z axes, "
        "by a chosen angle.",

        "Two of these axes are already enough. Any single-qubit unitary can be written as a phase "
        "factor, times R z of beta, times R y of gamma, times R z of delta.",

        "That is four real numbers: one phase, and three angles. Nielsen and Chuang call this "
        "the Z Y decomposition.",

        "Let's work it out for the Hadamard gate. Multiplying out the three rotations gives "
        "a general two by two matrix.",

        "The cosine of gamma over two sets the size of the diagonal entries, and the sine sets the "
        "size of the off-diagonal entries. Every entry of the Hadamard has size one over root two. "
        "So the cosine of gamma over two is one over root two, and gamma is pi over two.",

        "Next, the phases. The two diagonal entries of the Hadamard are plus and minus one over "
        "root two. Their ratio is minus one, and in the general matrix, that ratio is e to the i, "
        "times beta plus delta. So beta plus delta equals pi.",

        "The two off-diagonal entries are both plus one over root two. Comparing them fixes beta "
        "minus delta to be minus pi. Solving these two equations gives beta equals zero, "
        "and delta equals pi.",

        "Finally, the top-left entry fixes the global phase: alpha is pi over two. "
        "So the Hadamard is i, times R y of pi over two, times R z of pi.",

        "You can check this in Qiskit. Its Z Y Z decomposer returns exactly these numbers: beta zero, "
        "gamma pi over two, delta pi, and a global phase of pi over two.",

        "Read the product from right to left, because that is the order in time. First, rotate by "
        "pi about the z axis. The x axis flips to minus x, and y flips to minus y.",

        "Then rotate by a quarter turn about y. The north pole moves to plus x, and minus x moves "
        "up to the north pole.",

        "The net effect is that x and z swap places, and y reverses direction. That is exactly what "
        "the Hadamard does. The factor i is invisible on the sphere.",

        "The decomposition is not unique, and z and y are not special. Nielsen and Chuang show the "
        "same works with rotations about any two non-parallel axes. We will need that fact later, "
        "when the axes are tilted.",
    ],

    # ------------------------------------------------------------------ Part 3
    "part3": [
        "Now take two qubits. Suppose we may apply any single-qubit gates we like, to each qubit "
        "separately. Is that enough?",

        "No. Gates on separate qubits act as a tensor product, U one tensor U two. A product state "
        "stays a product state. Starting from zero zero, no sequence of local gates will ever reach "
        "a Bell state.",

        "Counting parameters makes the gap concrete. Ignoring the global phase, a general n-qubit "
        "unitary needs four to the n, minus one, real parameters. Local gates provide only three per "
        "qubit: three n in total.",

        "For two qubits, that is fifteen against six. For ten qubits, it is more than a million, "
        "against thirty.",

        "Add one entangling gate, and the situation changes completely. A Hadamard on the first qubit, "
        "followed by a C-NOT, turns zero zero into the Bell state, as we saw in the previous video.",

        "Remarkably, nothing more is needed. Arbitrary single-qubit gates, together with C-NOT, are "
        "universal, and this construction is exact. Nielsen and Chuang prove it in two moves.",

        "Move one uses two-level unitaries. A two-level unitary mixes just two basis states, and "
        "leaves every other basis state alone.",

        "Any unitary matrix of size d can be written as a product of at most d times d minus one, "
        "over two, of them. Each step clears one entry below the diagonal. Column by column, the "
        "matrix is reduced to the identity. For n qubits, d is two to the n.",

        "Move two builds each two-level piece from C-NOTs and single-qubit gates, using a Gray code. "
        "A Gray code is a path between two binary strings that changes one bit at a time.",

        "Take the book's example: a two-level gate that mixes zero zero zero with one one one. "
        "The Gray code runs: zero zero zero, zero zero one, zero one one, one one one.",

        "Two controlled flips move zero zero zero into the place of zero one one. Now the two states "
        "we want to mix, zero one one and one one one, differ only in the first qubit.",

        "So we apply the two by two block to the first qubit, controlled on the other two qubits "
        "being one one. Then we undo the two flips.",

        "Gates with several controls break down into C-NOTs and single-qubit gates, as shown in "
        "section four point three of the book.",

        "Put the two moves together. Every n-qubit unitary can be built exactly from single-qubit "
        "gates and C-NOT, using of order n squared, times four to the n, gates. Remember that number. "
        "We will come back to it.",
    ],

    # ------------------------------------------------------------------ Part 4
    "part4": [
        "Exact constructions need gates with continuous angles, such as R z of any real number. "
        "No device can carry out a continuum of gates perfectly, and quantum error correction works "
        "with a discrete set.",

        "So we now restrict ourselves to a finite toolbox: the Hadamard, the T gate, and C-NOT. "
        "You may also see the phase gate S listed with them. S is just T applied twice, so it adds "
        "nothing to universality.",

        "The T gate is a rotation about the z axis by pi over four, up to a global phase. Placing it "
        "between two Hadamards swaps the roles of x and z, so H T H is the same rotation about the "
        "x axis.",

        "Now combine them: apply H T H, then T. Two rotations about different axes compose into a "
        "single rotation, about a new, tilted axis: n hat.",

        "Its angle, theta, satisfies: cos of theta over two equals cos squared of pi over eight. "
        "That makes theta about one point zero nine six radians, or sixty-two point eight degrees.",

        "Here is the key fact. Theta is an irrational multiple of two pi. This can be proved, "
        "although the proof is beyond this video. It means that repeating the rotation never brings "
        "us back exactly to where we started.",

        "Watch the angle after one, two and three repetitions: sixty-two point eight degrees, "
        "one hundred twenty-five point six, one hundred eighty-eight point four, and on around the "
        "circle. The angles never repeat.",

        "By the pigeonhole principle, they eventually come within any distance we choose of every "
        "angle on the circle.",

        "Let's test it. The target is a quarter turn about n hat. One block of four gates gives an "
        "error of zero point two four. Thirteen blocks, fifty-two gates, give zero point zero five six.",

        "Two hundred and twenty-five blocks, nine hundred gates, bring the error down to zero point "
        "zero zero one. It works, but slowly. Roughly, the number of gates grows like one over the error.",

        "One more step makes this universal for a single qubit. Conjugating by Hadamard turns "
        "rotations about n hat into rotations about a second axis, m hat.",

        "As we saw in Part 2, two non-parallel axes are enough to write any single-qubit unitary as "
        "three rotations. So H and T alone can approximate every single-qubit gate.",

        "Repetition is a proof strategy, not an efficient recipe. A better approach is to search all "
        "short sequences of H and T for the one closest to the target.",

        "For the same quarter turn, the best ten-gate circuit already reaches an error of zero point "
        "zero three seven. The best thirty-five-gate circuit reaches zero point zero one eight: a level "
        "that repetition needs more than two hundred gates to match.",

        "Now pick a gate with no special relation to the toolbox: a rotation by one radian about the "
        "y axis. Watch the best circuit at each length.",

        "Five gates: an error of zero point two eight. Eight gates: zero point one one. "
        "Nineteen gates: zero point zero seven.",

        "Thirty-two gates: zero point zero two. Thirty-eight gates: zero point zero zero eight six.",

        "With at most thirty-eight gates, we can already build about half a million distinct "
        "operations, and they spread ever more finely through the space of single-qubit gates.",

        "The Solovay Kitaev theorem makes this precise. Any single-qubit gate can be approximated to "
        "accuracy epsilon, with a number of gates that grows only like a power of the logarithm of "
        "one over epsilon. The power is a small constant, about two.",

        "One last property ties it together: errors add at most linearly. If a circuit has m gates, "
        "and each is approximated to within epsilon over m, the whole circuit is within epsilon.",

        "So H, T and C-NOT can approximate any quantum circuit we like.",
    ],

    # ------------------------------------------------------------------ Part 5
    "part5": [
        "Universality tells us that every unitary can be built. It says nothing about how many gates "
        "that takes.",

        "Our exact construction uses of order n squared, times four to the n, gates. For ten qubits, "
        "the first move alone uses up to five hundred and twenty-three thousand two-level pieces, "
        "and each piece costs many gates.",

        "Could a cleverer construction do much better? For most unitaries, no.",

        "Nielsen and Chuang give a counting argument. Suppose the hardware offers g kinds of gate, "
        "each acting on at most f qubits.",

        "In a circuit on n qubits, each gate can be chosen and placed in at most of order n to the f, "
        "times g, ways. So a circuit of m gates has at most that number, raised to the power m, "
        "possible forms. That grows exponentially in m.",

        "Now count what we need to reach. The pure states of n qubits form a sphere, in two to the n "
        "plus one real dimensions.",

        "To approximate every state within epsilon, we must cover that sphere with small patches of "
        "radius epsilon. The number of patches grows like one over epsilon, raised to a power that "
        "is itself exponential in n.",

        "Compare the two counts. The number of gates m must be at least of order two to the n, times "
        "the log of one over epsilon, divided by the log of n. That is exponential in the number of "
        "qubits.",

        "So some states cannot be approximated by any polynomial-size circuit, and the same holds "
        "for unitaries. In fact, most of them are like this.",

        "In the worst case, the universality construction is already as good as possible, up to "
        "polynomial factors.",

        "This changes how we should read universality. It guarantees what is possible, not what is "
        "fast. The real work of quantum algorithms is to find the special, structured transformations "
        "that do have short circuits.",
    ],

    # ------------------------------------------------------------------ Part 6
    "part6": [
        "Let's put the whole construction together. Any unitary on n qubits breaks exactly into "
        "two-level pieces.",

        "Each piece is built from C-NOTs and single-qubit gates, using a Gray code. Each single-qubit "
        "gate is approximated, as closely as we like, by short sequences of H and T.",

        "Errors add at most linearly, so the whole circuit stays within any tolerance we choose. "
        "Three gates, H, T and C-NOT, are enough for any quantum computation.",

        "This completes the quantum circuit model. We prepare qubits in a computational basis state, "
        "apply gates from a universal set, and measure in the computational basis, with a classical "
        "computer helping along the way.",

        "Universality also left us with a warning: most unitaries need exponentially many gates. "
        "The useful ones are structured.",

        "Here is a small example. This four by four matrix is the two-qubit quantum Fourier transform. "
        "The general two-level method could need six pieces, but four gates do the job: a Hadamard, "
        "a controlled phase, another Hadamard, and a swap.",

        "So which structured transformations matter most? One answer goes back to Richard Feynman: "
        "the time evolution of physical systems.",

        "For many physical systems, a quantum computer can simulate this evolution efficiently, while "
        "the best known classical methods need resources that grow exponentially. "
        "That is the subject of the next video: quantum simulation.",
    ],

    # ------------------------------------------------------------------ Reel (vertical, ~100 s)
    "reel": [
        "Can just three quantum gates build any quantum computation? Let's see why the answer is yes.",

        "Every quantum program is one giant unitary matrix. For only three qubits, that is sixty-four "
        "complex numbers.",

        "Step one: a single qubit. Every single-qubit gate is a rotation of the Bloch sphere, and rotations "
        "about just two axes can build any of them.",

        "The Hadamard, for example, is a half turn about z, followed by a quarter turn about y.",

        "Step two: add one entangling gate, the C-NOT. Together with single-qubit gates, it builds any "
        "multi-qubit operation exactly.",

        "Step three: a finite toolbox. Real hardware cannot tune angles perfectly, so we keep only "
        "the Hadamard and the T gate, and search for the best short sequence.",

        "The target: a one-radian turn about y. Five gates get within zero point two eight. Nineteen "
        "gates: zero point zero seven. Thirty-eight gates: within zero point zero zero nine.",

        "So H, T and C-NOT can approximate any quantum computation, as closely as we like.",

        "But universal is not the same as efficient. Most operations need exponentially many gates. "
        "Finding the ones with short circuits is what quantum algorithms are about.",

        "The full explanation is in Qubit Ink, video nine, on YouTube. Follow Qubit Ink for more.",
    ],
}
