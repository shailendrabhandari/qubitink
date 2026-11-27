# Video 11 — The Quantum Fourier Transform and its Applications

Full narration, generated from `narration.py` (edit there, not here). Each numbered line is one beat = one audio clip.
Every number is recomputed in `checks.py`.

**Total: 2557 words ≈ 19–20 min of video** (including pauses, animations, title and outro).

## Part 1 — Why the Fourier transform?
*7 beats · 221 words*

1. Well, in the last video, we used a quantum Fourier transform almost in passing, to switch a particle between position and momentum. In this video, we give it the attention it deserves.
2. The ordinary Fourier transform is one of the most useful ideas in all of science. It takes a signal, and asks a simple question: which frequencies is it made of?
3. Here is a signal. It looks complicated, but it is really just three pure waves added together. The Fourier transform pulls them apart, and reports how strong each frequency is.
4. Fourier ideas appear in audio and image compression, in signal processing, and in solving differential equations.
5. Its quantum version, the quantum Fourier transform, is the engine behind some of the most striking quantum algorithms, including an efficient algorithm for factoring large numbers.
6. Here's a question to keep in mind. Why should a quantum computer care about frequencies at all? By the end of this video, we'll see the answer: frequencies are how a quantum computer detects hidden periods, and hidden periods are the key to factoring.
7. Here is the plan. First, the discrete Fourier transform. Then its quantum version, and the surprisingly short circuit that implements it. Then phase estimation, a way to measure an unknown phase. And finally, order finding and factoring, where all the pieces come together.

## Part 2 — The discrete Fourier transform
*8 beats · 294 words*

1. So, let's start with the discrete Fourier transform. It takes a list of N complex numbers, x zero up to x N minus one, and produces a new list of N numbers, y zero up to y N minus one.
2. Each output is a weighted sum of all the inputs: y k equals one over root N, times the sum over j of x j, times e to the two pi i j k over N.
3. Those weights are the N-th roots of unity: points evenly spaced around the unit circle in the complex plane. For N equal to eight, there are eight of them, one eighth of a turn apart.
4. Now write the weights as a matrix, and a pattern appears. As we move along row k, the weight turns around the circle k times. Each row is a pure frequency.
5. For N equal to four, the whole matrix contains only four different numbers: one, i, minus one, and minus i. The inverse transform has exactly the same form, with a minus sign in the exponent.
6. Now here is the key property. Suppose the input repeats with period four. In a list of sixteen numbers, only positions one, five, nine and thirteen are non-zero.
7. Its Fourier transform is non-zero only at multiples of sixteen divided by four: at zero, four, eight and twelve. A period in the input becomes a regular comb of peaks in the output. Keep this picture in mind. It is exactly what the factoring algorithm will exploit.
8. On a classical computer, the fast Fourier transform computes all N outputs with about N log N operations. For N equal to two to the n, that is about n times two to the n: still exponential in the number of bits.

## Part 3 — The quantum Fourier transform
*10 beats · 348 words*

1. Now, the quantum version. The quantum Fourier transform is the same map, applied to the amplitudes of a quantum state. A basis state j becomes an equal superposition of all basis states k, with phases e to the two pi i j k over N.
2. On a general state, it transforms the list of amplitudes exactly as the discrete Fourier transform transforms a list of numbers. And because this matrix is unitary, it is a valid quantum operation.
3. One remark on conventions. Some fields put a minus sign in the exponent instead. That only swaps the roles of the transform and its inverse, and nothing in this video depends on the choice.
4. The simplest case is a single qubit. With N equal to two, the quantum Fourier transform is just the Hadamard gate.
5. For more qubits, we need a closer look. Write j in binary, with bits j one, j two, up to j n. We'll also need binary fractions: zero point j one j two means j one over two, plus j two over four, and so on.
6. With this notation, a little algebra gives a remarkable result. The quantum Fourier transform of a basis state is not entangled at all. It is a product of n single-qubit states.
7. Each qubit ends up in an equal superposition of zero and one, with a relative phase. The first qubit's phase depends only on the last bit of j. The second depends on the last two bits. And the last qubit's phase depends on all of them.
8. Here is a way to picture it. Think of each phase as the hand of a clock. As j counts up by one, the first hand turns half a turn, the second a quarter turn, and the third an eighth of a turn.
9. It is just like counting in binary, but with angles instead of bits. The number j is spread across the phases of the qubits.
10. And this product form tells us how to build a circuit. We only need to give each qubit its phase, one qubit at a time.

## Part 4 — Building the QFT circuit
*10 beats · 384 words*

1. Here are the ingredients. The Hadamard gate, and a family of phase rotations. R k leaves zero alone, and multiplies one by e to the two pi i over two to the k. R two is the S gate, and R three is the T gate.
2. Start with the first qubit, which holds j one. A Hadamard gives zero, plus e to the two pi i times zero point j one, times one. If j one is one, that phase is minus one. If j one is zero, it is plus one.
3. Next, a controlled R two, controlled by the second qubit. When j two is one, it adds a quarter turn. The phase becomes zero point j one j two.
4. Then a controlled R three, controlled by the third qubit, adds an eighth of a turn. Continuing down the register, the first qubit collects the full phase, zero point j one j two, up to j n.
5. Then we repeat for the second qubit: a Hadamard, followed by controlled rotations from the qubits below it. And so on, until the last qubit, which needs only a Hadamard.
6. The phases come out in the reverse order of the product formula, so a few swap gates at the end put the qubits back in order.
7. Here is the complete circuit for three qubits: three Hadamards, three controlled rotations, and one swap. Multiplying out its gates reproduces the full eight by eight Fourier matrix. In Qiskit, the same transform is a single library gate, and its matrix agrees with ours.
8. Now count the gates for n qubits. There are n Hadamards, and n times n minus one over two controlled rotations: n times n plus one over two gates in total, plus at most n over two swaps. The cost grows only like n squared.
9. Compare that with the fast Fourier transform, which needs about n times two to the n operations. For thirty qubits, that is about thirty billion operations, against four hundred and sixty-five gates.
10. But there is an important catch. The Fourier coefficients live in the amplitudes, and a measurement cannot read them all out. So the quantum Fourier transform does not speed up ordinary signal processing. Its power appears only inside algorithms designed to use it. Let's look at the first one.

## Part 5 — Phase estimation
*11 beats · 400 words*

1. Here is the problem. A unitary U has an eigenvector u, with eigenvalue e to the two pi i phi. We can prepare u, and we can apply controlled versions of U. The task is to estimate the phase phi.
2. The procedure uses two registers. The first, with t qubits, starts in zero, and will hold our estimate. The second holds u.
3. First, a Hadamard on every qubit of the first register. Then, one qubit at a time, a controlled U raised to the powers one, two, four, and so on, up to two to the t minus one.
4. The trick that makes this work is called phase kickback. Because u is an eigenvector, applying U to it changes nothing except an overall phase. But when U is controlled, that phase is no longer global. It lands on the control qubit.
5. A control qubit in zero plus one becomes zero, plus e to the two pi i phi, times one. The second register is unchanged. The information has moved to the control.
6. With a controlled U to the power two to the k, the control qubit picks up two to the k times that phase. So the first register ends in a product of single-qubit states, one for each power.
7. Look closely: this is exactly the product form of a quantum Fourier transform. If phi can be written with exactly t bits, the first register now holds the Fourier transform of the state phi one, phi two, up to phi t.
8. So we apply the inverse quantum Fourier transform, which is simply our circuit run backwards, with every rotation reversed. Then we measure. For phi equal to five eighths, which is zero point one zero one in binary, three qubits return one, zero, one, with certainty.
9. But what if phi does not fit into t bits? Take phi equal to zero point three, with five qubits. The outcomes cluster around the true value. The most likely result is ten out of thirty-two, the closest five-bit fraction, with probability about fifty-seven percent.
10. In general, the closest estimate appears with probability at least four over pi squared, about forty percent. And by adding a few extra qubits, we can make the probability of an accurate estimate as close to one as we like.
11. Phase estimation is the key subroutine. Now, let's put it to work on a problem that matters for cryptography.

## Part 6 — Order finding and factoring
*17 beats · 680 words*

1. Well, here is a question from number theory. Take two positive integers, x and N, with no common factors. The order of x modulo N is the smallest positive r, such that x to the r leaves remainder one when divided by N.
2. Let's try x equal to seven, and N equal to fifteen. The powers of seven, modulo fifteen, are one, seven, four, thirteen, and then one again. The sequence repeats with period four, so the order is four.
3. For small numbers, this is easy. But for numbers with hundreds of digits, no efficient classical algorithm for finding the order is known.
4. A quantum computer turns order finding into phase estimation. Define the unitary U that multiplies by x, modulo N. For seven and fifteen, it moves one to seven, seven to four, four to thirteen, and thirteen back to one. A cycle.
5. Its eigenstates are Fourier transforms around this cycle, and their eigenvalues are e to the two pi i s over r, for s from zero to r minus one. The order is hidden in the phase.
6. There is one problem: preparing an eigenstate would require knowing r. But the equal superposition of all the eigenstates is simply the state one. So we start from one, and phase estimation returns s over r, for a random s.
7. The controlled powers of U come from modular exponentiation, built with repeated squaring. Its cost grows like the cube of the number of bits, L.
8. For fifteen, with eight counting qubits, the outcomes are zero, sixty-four, one hundred twenty-eight, and one hundred ninety-two, each with probability one quarter. These are s over four, times two hundred fifty-six.
9. Usually, r does not divide the number of outcomes so neatly. For x equal to two and N equal to twenty-one, the order is six. With eleven counting qubits, twice the number of bits plus one, the outcomes cluster near multiples of two thousand and forty-eight, divided by six.
10. To recover r, we use continued fractions. The outcome three hundred forty-one, divided by two thousand and forty-eight, has the convergent one sixth. And six is the order: two to the sixth is sixty-four, which is one, modulo twenty-one.
11. Sometimes s and r share a common factor, and we only get a divisor of r. Checking the candidate, and repeating a few times, fixes this.
12. And here is why order finding matters. If r is even, then x to the r, minus one, is divisible by N, and it factors into x to the r over two minus one, times x to the r over two plus one. Unless x to the r over two equals minus one modulo N, each factor shares a non-trivial factor with N.
13. For seven and fifteen, r is four, and seven squared is forty-nine, which is four, modulo fifteen. The greatest common divisor of three and fifteen is three, and of five and fifteen, it is five. Fifteen is three times five.
14. For a random choice of x, this succeeds with probability at least one half, whenever N is odd and has at least two distinct prime factors. For fifteen, six of the eight possible choices work.
15. So here is the whole recipe. If N is even, two is a factor. If N is a power of a single prime, a classical check finds it. Otherwise, pick a random x. If x already shares a factor with N, we are done. If not, find the order r with the quantum computer, and if r is even and x to the r over two is not minus one, compute the two greatest common divisors.
16. This is the quantum factoring algorithm, known as Shor's algorithm. It needs a number of operations that grows like the cube of L. The best known classical method, the number field sieve, grows faster than any polynomial in L.
17. The security of RSA encryption relies on factoring being hard, so this result drew enormous attention. Running it on numbers of practical size, though, requires a large, error-corrected quantum computer, which has not been built yet.

## Part 7 — Hidden subgroups, recap and what's next
*6 beats · 230 words*

1. Well, let's step back. Order finding is one example of a more general pattern: period finding. Given a function that repeats with an unknown period, the quantum Fourier transform reveals the period.
2. The same idea solves the discrete logarithm problem, which underlies other widely used public-key cryptosystems, including elliptic-curve cryptography.
3. All of these are instances of one framework: the hidden subgroup problem. A function takes the same value on each coset of an unknown subgroup, and different values on different cosets. The task is to find the subgroup. For finite abelian groups, the quantum Fourier transform solves it efficiently.
4. For non-abelian groups, the picture is far less complete. Graph isomorphism, for example, can be phrased as a hidden subgroup problem, but no efficient quantum algorithm for it is known.
5. Let's recap. The discrete Fourier transform turns periodic structure into sharp peaks. The quantum Fourier transform does this on the amplitudes of n qubits, with only about n squared gates. Phase estimation uses it to read out an eigenvalue's phase. And order finding, through phase estimation and continued fractions, gives an efficient quantum algorithm for factoring.
6. Here, the quantum Fourier transform gave an exponential speed-up for problems with hidden periodic structure. In the next video, we turn to a different kind of problem, searching without any structure at all, and a quantum algorithm with a more modest, but remarkably general, speed-up.

## Numbers on screen and where they come from

| Claim | Value | Check |
|---|---|---|
| Period-4 input, N = 16 | DFT non-zero only at k = 0, 4, 8, 12 | `checks.py` Part 2 |
| FFT cost n·2ⁿ | n = 10: 1.0×10⁴; 20: 2.1×10⁷; 30: 3.2×10¹⁰ | `checks.py` Part 2 |
| QFT on one qubit | equals H | `checks.py` Part 2 |
| Product formula, n = 3 | holds for all 8 basis states; phases j/2, j/4, j/8 (mod 1) | `checks.py` Part 3 |
| Circuit (H, controlled-R_k, swaps) | equals the Fourier matrix for n = 1…5; n(n+1)/2 gates, ⌊n/2⌋ swaps | `checks.py` Part 4 |
| R₂ = S, R₃ = T | exact | `checks.py` Part 4 |
| Qiskit `QFTGate(3)` | equals our 8×8 matrix | `checks.py` Part 4 |
| Phase estimation, φ = 5/8, t = 3 | P(101) = 1 | `checks.py` Part 5 |
| Phase estimation, φ = 0.3, t = 5 | P(m = 10) = 0.573; worst case over φ of nearest estimate 0.412 ≥ 4/π² = 0.405 | `checks.py` Part 5 |
| Accuracy formula t = n + ⌈log₂(2 + 1/2ε)⌉ | n = 3, ε = 0.1 → t = 6; worst-case success 0.976 ≥ 0.9 | `checks.py` Part 5 |
| Phase kickback | C-U(|+⟩|u⟩) = (|0⟩ + e^{2πiφ}|1⟩)|u⟩/√2 | `checks.py` Part 5 |
| 7ᵏ mod 15 | 1, 7, 4, 13, 1, … ; r = 4 | `checks.py` Part 6 |
| Eigenstates of U|y⟩ = |7y mod 15⟩ | eigenvalues e^{2πis/4}; Σ|u_s⟩/√r = |1⟩ | `checks.py` Part 6 |
| N = 15, t = 8 | outcomes 0, 64, 128, 192, each 1/4 | `checks.py` Part 6 |
| N = 21, x = 2, t = 2L+1 = 11 | r = 6; 341/2048 → convergent 1/6; 2⁶ = 64 ≡ 1 (mod 21) | `checks.py` Part 6 |
| Factoring 15 | 7² ≡ 4; gcd(3,15) = 3, gcd(5,15) = 5 | `checks.py` Part 6b |
| Success over random x, N = 15 | 6 of 8 coprime x work (bound ≥ 1/2) | `checks.py` Part 6b |
| 2048-bit number | 617 decimal digits (⌊2047·log₁₀2⌋ + 1) | arithmetic |

Standard results quoted without a numeric check: the classical FFT costs Θ(N log N); modular exponentiation costs O(L³) gates; the number field sieve runs in exp(Θ(L^{1/3}(log L)^{2/3})); the hidden subgroup problem is efficiently solvable for finite abelian groups; no efficient quantum algorithm is known for graph isomorphism.
