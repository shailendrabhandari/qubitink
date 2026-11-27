"""Video 11 - The Quantum Fourier Transform and its Applications.
One entry per beat (= one audio clip = one `with self.beat():` block).
Written for the ear: "C-NOT", numbers in words. Every number is checked in checks.py."""

BEATS = {
    # ------------------------------------------------------------------ Part 1: introduction
    "part1": [
        "Well, in the last video, we used a quantum Fourier transform almost in passing, to switch a "
        "particle between position and momentum. In this video, we give it the attention it deserves.",

        "The ordinary Fourier transform is one of the most useful ideas in all of science. It takes a "
        "signal, and asks a simple question: which frequencies is it made of?",

        "Here is a signal. It looks complicated, but it is really just three pure waves added together. "
        "The Fourier transform pulls them apart, and reports how strong each frequency is.",

        "Fourier ideas appear in audio and image compression, in signal processing, and in solving "
        "differential equations.",

        "Its quantum version, the quantum Fourier transform, is the engine behind some of the most "
        "striking quantum algorithms, including an efficient algorithm for factoring large numbers.",

        "Here's a question to keep in mind. Why should a quantum computer care about frequencies at all? "
        "By the end of this video, we'll see the answer: frequencies are how a quantum computer detects "
        "hidden periods, and hidden periods are the key to factoring.",

        "Here is the plan. First, the discrete Fourier transform. Then its quantum version, and the "
        "surprisingly short circuit that implements it. Then phase estimation, a way to measure an unknown "
        "phase. And finally, order finding and factoring, where all the pieces come together.",
    ],

    # ------------------------------------------------------------------ Part 2: the discrete Fourier transform
    "part2": [
        "So, let's start with the discrete Fourier transform. It takes a list of N complex numbers, x zero "
        "up to x N minus one, and produces a new list of N numbers, y zero up to y N minus one.",

        "Each output is a weighted sum of all the inputs: y k equals one over root N, times the sum over j "
        "of x j, times e to the two pi i j k over N.",

        "Those weights are the N-th roots of unity: points evenly spaced around the unit circle in the "
        "complex plane. For N equal to eight, there are eight of them, one eighth of a turn apart.",

        "Now write the weights as a matrix, and a pattern appears. As we move along row k, the weight turns "
        "around the circle k times. Each row is a pure frequency.",

        "For N equal to four, the whole matrix contains only four different numbers: one, i, minus one, "
        "and minus i. The inverse transform has exactly the same form, with a minus sign in the exponent.",

        "Now here is the key property. Suppose the input repeats with period four. In a list of sixteen "
        "numbers, only positions one, five, nine and thirteen are non-zero.",

        "Its Fourier transform is non-zero only at multiples of sixteen divided by four: at zero, four, "
        "eight and twelve. A period in the input becomes a regular comb of peaks in the output. Keep this "
        "picture in mind. It is exactly what the factoring algorithm will exploit.",

        "On a classical computer, the fast Fourier transform computes all N outputs with about N log N "
        "operations. For N equal to two to the n, that is about n times two to the n: still exponential "
        "in the number of bits.",
    ],

    # ------------------------------------------------------------------ Part 3: the quantum Fourier transform
    "part3": [
        "Now, the quantum version. The quantum Fourier transform is the same map, applied to the amplitudes "
        "of a quantum state. A basis state j becomes an equal superposition of all basis states k, with "
        "phases e to the two pi i j k over N.",

        "On a general state, it transforms the list of amplitudes exactly as the discrete Fourier transform "
        "transforms a list of numbers. And because this matrix is unitary, it is a valid quantum operation.",

        "One remark on conventions. Some fields put a minus sign in the exponent instead. That only swaps "
        "the roles of the transform and its inverse, and nothing in this video depends on the choice.",

        "The simplest case is a single qubit. With N equal to two, the quantum Fourier transform is just "
        "the Hadamard gate.",

        "For more qubits, we need a closer look. Write j in binary, with bits j one, j two, up to j n. "
        "We'll also need binary fractions: zero point j one j two means j one over two, plus j two over four, "
        "and so on.",

        "With this notation, a little algebra gives a remarkable result. The quantum Fourier transform of a "
        "basis state is not entangled at all. It is a product of n single-qubit states.",

        "Each qubit ends up in an equal superposition of zero and one, with a relative phase. The first "
        "qubit's phase depends only on the last bit of j. The second depends on the last two bits. And the "
        "last qubit's phase depends on all of them.",

        "Here is a way to picture it. Think of each phase as the hand of a clock. As j counts up by one, "
        "the first hand turns half a turn, the second a quarter turn, and the third an eighth of a turn.",

        "It is just like counting in binary, but with angles instead of bits. The number j is spread across "
        "the phases of the qubits.",

        "And this product form tells us how to build a circuit. We only need to give each qubit its phase, "
        "one qubit at a time.",
    ],

    # ------------------------------------------------------------------ Part 4: the circuit
    "part4": [
        "Here are the ingredients. The Hadamard gate, and a family of phase rotations. R k leaves zero alone, "
        "and multiplies one by e to the two pi i over two to the k. R two is the S gate, and R three is the "
        "T gate.",

        "Start with the first qubit, which holds j one. A Hadamard gives zero, plus e to the two pi i times "
        "zero point j one, times one. If j one is one, that phase is minus one. If j one is zero, it is plus "
        "one.",

        "Next, a controlled R two, controlled by the second qubit. When j two is one, it adds a quarter turn. "
        "The phase becomes zero point j one j two.",

        "Then a controlled R three, controlled by the third qubit, adds an eighth of a turn. Continuing down "
        "the register, the first qubit collects the full phase, zero point j one j two, up to j n.",

        "Then we repeat for the second qubit: a Hadamard, followed by controlled rotations from the qubits "
        "below it. And so on, until the last qubit, which needs only a Hadamard.",

        "The phases come out in the reverse order of the product formula, so a few swap gates at the end "
        "put the qubits back in order.",

        "Here is the complete circuit for three qubits: three Hadamards, three controlled rotations, and one "
        "swap. Multiplying out its gates reproduces the full eight by eight Fourier matrix. In Qiskit, the "
        "same transform is a single library gate, and its matrix agrees with ours.",

        "Now count the gates for n qubits. There are n Hadamards, and n times n minus one over two controlled "
        "rotations: n times n plus one over two gates in total, plus at most n over two swaps. The cost grows "
        "only like n squared.",

        "Compare that with the fast Fourier transform, which needs about n times two to the n operations. "
        "For thirty qubits, that is about thirty billion operations, against four hundred and sixty-five "
        "gates.",

        "But there is an important catch. The Fourier coefficients live in the amplitudes, and a measurement "
        "cannot read them all out. So the quantum Fourier transform does not speed up ordinary signal "
        "processing. Its power appears only inside algorithms designed to use it. Let's look at the first one.",
    ],

    # ------------------------------------------------------------------ Part 5: phase estimation
    "part5": [
        "Here is the problem. A unitary U has an eigenvector u, with eigenvalue e to the two pi i phi. We can "
        "prepare u, and we can apply controlled versions of U. The task is to estimate the phase phi.",

        "The procedure uses two registers. The first, with t qubits, starts in zero, and will hold our "
        "estimate. The second holds u.",

        "First, a Hadamard on every qubit of the first register. Then, one qubit at a time, a controlled U "
        "raised to the powers one, two, four, and so on, up to two to the t minus one.",

        "The trick that makes this work is called phase kickback. Because u is an eigenvector, applying U "
        "to it changes nothing except an overall phase. But when U is controlled, that phase is no longer "
        "global. It lands on the control qubit.",

        "A control qubit in zero plus one becomes zero, plus e to the two pi i phi, times one. The second "
        "register is unchanged. The information has moved to the control.",

        "With a controlled U to the power two to the k, the control qubit picks up two to the k times that "
        "phase. So the first register ends in a product of single-qubit states, one for each power.",

        "Look closely: this is exactly the product form of a quantum Fourier transform. If phi can be "
        "written with exactly t bits, the first register now holds the Fourier transform of the state "
        "phi one, phi two, up to phi t.",

        "So we apply the inverse quantum Fourier transform, which is simply our circuit run backwards, with "
        "every rotation reversed. Then we measure. For phi equal to five eighths, "
        "which is zero point one zero one in binary, three qubits return one, zero, one, with certainty.",

        "But what if phi does not fit into t bits? Take phi equal to zero point three, with five qubits. "
        "The outcomes cluster around the true value. The most likely result is ten out of thirty-two, the "
        "closest five-bit fraction, with probability about fifty-seven percent.",

        "In general, the closest estimate appears with probability at least four over pi squared, about "
        "forty percent. And by adding a few extra qubits, we can make the probability of an accurate "
        "estimate as close to one as we like.",

        "Phase estimation is the key subroutine. Now, let's put it to work on a problem that matters for "
        "cryptography.",
    ],

    # ------------------------------------------------------------------ Part 6: order finding and factoring
    "part6": [
        "Well, here is a question from number theory. Take two positive integers, x and N, with no common "
        "factors. The order of x modulo N is the smallest positive r, such that x to the r leaves remainder "
        "one when divided by N.",

        "Let's try x equal to seven, and N equal to fifteen. The powers of seven, modulo fifteen, are one, "
        "seven, four, thirteen, and then one again. The sequence repeats with period four, so the order is "
        "four.",

        "For small numbers, this is easy. But for numbers with hundreds of digits, no efficient classical "
        "algorithm for finding the order is known.",

        "A quantum computer turns order finding into phase estimation. Define the unitary U that multiplies "
        "by x, modulo N. For seven and fifteen, it moves one to seven, seven to four, four to thirteen, and "
        "thirteen back to one. A cycle.",

        "Its eigenstates are Fourier transforms around this cycle, and their eigenvalues are e to the two pi "
        "i s over r, for s from zero to r minus one. The order is hidden in the phase.",

        "There is one problem: preparing an eigenstate would require knowing r. But the equal superposition "
        "of all the eigenstates is simply the state one. So we start from one, and phase estimation returns "
        "s over r, for a random s.",

        "The controlled powers of U come from modular exponentiation, built with repeated squaring. Its cost "
        "grows like the cube of the number of bits, L.",

        "For fifteen, with eight counting qubits, the outcomes are zero, sixty-four, one hundred twenty-eight, "
        "and one hundred ninety-two, each with probability one quarter. These are s over four, times two "
        "hundred fifty-six.",

        "Usually, r does not divide the number of outcomes so neatly. For x equal to two and N equal to "
        "twenty-one, the order is six. With eleven counting qubits, twice the number of bits plus one, the "
        "outcomes cluster near multiples of two thousand and forty-eight, divided by six.",

        "To recover r, we use continued fractions. The outcome three hundred forty-one, divided by two "
        "thousand and forty-eight, has the convergent one sixth. And six is the order: two to the sixth "
        "is sixty-four, which is one, modulo twenty-one.",

        "Sometimes s and r share a common factor, and we only get a divisor of r. Checking the candidate, "
        "and repeating a few times, fixes this.",

        "And here is why order finding matters. If r is even, then x to the r, minus one, is divisible by N, "
        "and it factors into x to the r over two minus one, times x to the r over two plus one. Unless x to "
        "the r over two equals minus one modulo N, each factor shares a non-trivial factor with N.",

        "For seven and fifteen, r is four, and seven squared is forty-nine, which is four, modulo fifteen. "
        "The greatest common divisor of three and fifteen is three, and of five and fifteen, it is five. "
        "Fifteen is three times five.",

        "For a random choice of x, this succeeds with probability at least one half, whenever N is odd and "
        "has at least two distinct prime factors. For fifteen, six of the eight possible choices work.",

        "So here is the whole recipe. If N is even, two is a factor. If N is a power of a single prime, "
        "a classical check finds it. Otherwise, pick a random x. If x already shares a factor with N, we "
        "are done. If not, find the order r with the quantum computer, and if r is even and x to the r "
        "over two is not minus one, compute the two greatest common divisors.",

        "This is the quantum factoring algorithm, known as Shor's algorithm. It needs a number of operations "
        "that grows like the cube of L. The best known classical method, the number field sieve, grows faster "
        "than any polynomial in L.",

        "The security of RSA encryption relies on factoring being hard, so this result drew enormous "
        "attention. Running it on numbers of practical size, though, requires a large, error-corrected "
        "quantum computer, which has not been built yet.",
    ],

    # ------------------------------------------------------------------ Part 7: the bigger picture
    "part7": [
        "Well, let's step back. Order finding is one example of a more general pattern: period finding. "
        "Given a function that repeats with an unknown period, the quantum Fourier transform reveals the "
        "period.",

        "The same idea solves the discrete logarithm problem, which underlies other widely used public-key "
        "cryptosystems, including elliptic-curve cryptography.",

        "All of these are instances of one framework: the hidden subgroup problem. A function takes the same "
        "value on each coset of an unknown subgroup, and different values on different cosets. The task is "
        "to find the subgroup. For finite abelian groups, the quantum Fourier transform solves it "
        "efficiently.",

        "For non-abelian groups, the picture is far less complete. Graph isomorphism, for example, can be "
        "phrased as a hidden subgroup problem, but no efficient quantum algorithm for it is known.",

        "Let's recap. The discrete Fourier transform turns periodic structure into sharp peaks. The quantum "
        "Fourier transform does this on the amplitudes of n qubits, with only about n squared gates. Phase "
        "estimation uses it to read out an eigenvalue's phase. And order finding, through phase estimation "
        "and continued fractions, gives an efficient quantum algorithm for factoring.",

        "Here, the quantum Fourier transform gave an exponential speed-up for problems with hidden periodic "
        "structure. In the next video, we turn to a different kind of problem, searching without any "
        "structure at all, and a quantum algorithm with a more modest, but remarkably general, speed-up.",
    ],
}
