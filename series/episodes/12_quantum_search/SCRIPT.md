# Video 12 — Quantum Search

Full narration, generated from `narration.py` (edit there, not here). Each numbered line is one beat = one audio clip.
Every number is recomputed in `checks.py`.

**Total: 2529 words, about 20 minutes of video** (with pauses, title and outro).

## part1: Searching without structure

1. Well, in the last video, we saw how a quantum computer can find hidden periods. That worked because the problem had structure. In this video, we take the structure away, and ask what is left.
2. Imagine a phone book with a million entries, sorted by name. If you have a name, finding the number is easy. You open the book in the middle, throw away one half, and repeat. About twenty steps are enough.
3. But now suppose you only have a phone number, and you want to know whose it is. The order of the names no longer helps you. All you can do is check one entry after another.
4. On average, you will need about half a million checks. If you are unlucky, nearly a million. For a classical computer, there is no better way. No structure means no shortcut.
5. Now, here is the surprising part. A quantum computer can solve a search problem of this size with only about seven hundred and eighty-five steps. Not half a million. Seven hundred and eighty-five.
6. You may have heard that a quantum computer simply tries all the answers at the same time. That is not how it works, and by the end of this video, you will see why. The real story is about interference, and about a slow, steady rotation.
7. So, here is the plan. First, we say precisely what searching means. Then we build the algorithm, and watch it work. Then we look at the beautiful geometry behind it, and turn it into a real circuit. And at the end, we ask what it can do, and just as important, what it can not do.

## part2: The oracle: recognizing a solution

1. Let's start by stating the problem carefully. We have N items, and we label them from zero to N minus one. We choose N equal to two to the n, so that every label fits into exactly n bits.
2. Some of these items are solutions. We describe them with a function, f. It returns one if x is a solution, and zero if it is not. We write M for the number of solutions.
3. We think of this function as a black box, and we call it the oracle. We can hand it an item, and it answers yes or no. The cost of a search is the number of times we have to ask.
4. Now, you might object here. If the oracle recognizes the answer, does it not already know the answer? Well, no. Knowing a solution, and recognizing a solution, are two very different things.
5. Here is a small example. Three switches, a, b and c, each on or off, and three rules. First, a or b must be on. Second, b must be off. And third, if a is on, then c must be on too.
6. Checking one guess against these rules is quick, and you can build the checker without having any idea what the answer is. But to find the answer, you have to search.
7. With three switches, there are eight combinations. Let's test them all. Only one of them passes every rule: a on, b off, c on. In binary, one, zero, one. We'll keep this as our running example.
8. A quantum computer can ask the oracle about a superposition of all items in a single query. We arrange it so that the oracle answers with a sign. If x is a solution, its amplitude is multiplied by minus one. If not, nothing happens. This is the phase kickback we met in the last video.
9. But there is a catch. A measurement only sees the square of an amplitude, and squaring removes the sign. If we measured now, we would learn nothing at all. The solution is marked, but the mark is invisible. So we need a second idea, one that turns a hidden sign into a visible probability.

## part3: The Grover iteration

1. That second idea is the heart of the algorithm. Let's watch it with our eight items. We begin with every qubit in zero, and apply a Hadamard gate to each one.
2. Now all eight amplitudes are equal: one over the square root of eight, or about zero point three five. If we measured here, we would get a random item. The chance of finding the right one is one in eight. No better than guessing.
3. Step one. We call the oracle, and it flips the sign of the solution. Its bar now points down.
4. Look at the average of all the amplitudes, the dashed line. Because one bar has turned negative, the average has dropped a little.
5. Step two. We reflect every amplitude about that average. The seven ordinary bars were slightly above the line, so they land slightly below it. But the marked bar was far below the line. So it is thrown far above it.
6. In a single round, the marked amplitude has grown from zero point three five to zero point eight eight. And the probability of finding the solution has jumped from twelve and a half percent to about seventy-eight percent.
7. These two steps together, flip and reflect, are called one Grover iteration. Let's do it again. Flip the sign. Find the new average. Reflect. And now the probability is about ninety-four and a half percent, after only two calls to the oracle.
8. This is interference at work. The amplitudes of the wrong answers mostly cancel, and the amplitude of the right answer builds up. Nothing was tried one by one, and nothing was read out along the way.
9. Reflecting about the average may sound exotic, but it is an ordinary quantum operation. Apply the Hadamards, flip the sign of every state except zero, and apply the Hadamards again.

## part3b: 64 items: the probability city (3D)

1. Here is a larger search. Sixty-four items, one solution, and every tower shows the amplitude of one item. With each iteration, the solution rises, and the rest of the city sinks into the ground. After six iterations, the probability of success is ninety-nine point seven percent.

## part4: Why it works: two reflections make a rotation

1. Now, why does this work so well? There is a beautiful picture behind it. And although the state may live in a space with millions of dimensions, the picture needs only two.
2. Put all the wrong answers together, in one equal superposition. We call this state alpha. And put all the solutions together in another one. We call that state beta. These two are perpendicular, so we can use them as the axes of a plane.
3. Our starting state, psi, lies in this plane. Most items are wrong answers, so it points almost along alpha. It leans toward beta by only a small angle, which we call theta over two. The sine of that angle is the square root of M over N.
4. Now watch the oracle. It changes the sign of the beta part, and leaves the alpha part alone. In our picture, that is a reflection. The state is mirrored across the alpha axis.
5. The second step is also a reflection, but across a different line: the original state, psi. So the state jumps back up, and lands higher than where it began.
6. And here is the key fact. Two reflections, one after the other, make a rotation. Every Grover iteration turns the state by the same angle, theta, toward the solutions.
7. So the whole algorithm is one steady rotation. After k iterations, the angle from alpha is two k plus one, times theta over two. And the probability of success is the square of its sine.
8. This also tells us how long the search takes. We want to turn by about ninety degrees, to reach beta. For a large search, each step turns by about two times the square root of M over N. Divide one by the other, and we need about pi over four, times the square root of N over M iterations.
9. That is where the square root comes from. Here is another way to see it. In a classical search, every check adds a fixed amount to your probability of success. In a quantum search, every step first adds a nearly fixed amount to the amplitude. And the probability is the amplitude squared.

## part5: When to stop

1. So, what happens if we just keep going? Let's follow the probability of success for sixty-four items with one solution. On the left, the rotating state. On the right, its probability.
2. The curve climbs, slowly at first, and then quickly. After six iterations, we are almost exactly at beta, with ninety-nine point seven percent.
3. But if we continue, the state rotates past beta, and the probability falls again. After twelve iterations, it is almost zero. We have worked twice as hard, and lost the answer.
4. This is very different from a classical search, where more work never hurts. A quantum search is more like baking. You need to know when to open the oven.
5. There is one especially pretty case. With four items and one solution, the starting angle is exactly thirty degrees. One iteration triples it to ninety. So a single query finds the solution with certainty. A classical search needs two and a quarter checks on average.
6. And for our million entries, the best moment to stop is after seven hundred and eighty-five iterations. The chance of failure is then below one in a million.
7. If there are several solutions, the search is even faster. With four solutions among the sixty-four items, three iterations are enough, and we find one of the four with a probability of ninety-six percent.

## part6: Building the circuit

1. Let's now turn this into a real circuit, for our puzzle with the three switches. Three qubits hold the eight combinations, and the solution is one, zero, one.
2. First, three Hadamards create the equal superposition.
3. Next comes the oracle. A doubly controlled Z gate flips the sign of the state one, one, one. We want to flip one, zero, one instead. So we put an X gate on the middle qubit, before and after.
4. Now, to be honest, we used the answer to draw this small circuit. A real oracle does not need it. It computes the rules of the puzzle on extra qubits, flips the sign if all of them hold, and then uncomputes. For our puzzle, both versions act on the three qubits in exactly the same way.
5. Then the reflection about the average. Hadamards, X gates, a doubly controlled Z, X gates, and Hadamards. This gives the reflection up to an overall minus sign, which no measurement can detect.
6. We repeat this block twice, because for eight items, two iterations are optimal. And then we measure.
7. Here is the result from Qiskit. The outcome one, zero, one appears with a probability of ninety-four and a half percent. Each of the other seven has less than one percent.
8. And if we are unlucky and get a wrong answer, it does no harm. One more question to the oracle tells us that it is wrong, and we simply run the search again.

## part7: Quantum counting

1. There is one gap left to close. To know when to stop, we need to know M, the number of solutions. What if nobody tells us?
2. Here, the last video comes back to help us. We have just seen that the Grover iteration is a rotation by the angle theta. And a rotation has two eigenvalues, e to the i theta, and e to the minus i theta. So the number of solutions is hidden in a phase.
3. And we already know how to read out a phase: with phase estimation. We apply controlled Grover iterations, one, two, four, eight, and so on, and finish with an inverse quantum Fourier transform. This is called quantum counting.
4. Let's try it with sixteen items, three of them solutions, and six counting qubits. The outcomes gather around two values, nine and fifty-five. These are the two signs of the same angle.
5. Put either of them into the formula, N times the sine squared of theta over two, and we get an estimate of about two point nine. Round it, and the answer is three. We have counted the solutions without finding a single one.
6. And counting is fast, too. The number of queries grows like the square root of N, and the typical error grows only like the square root of M. It can even tell us whether a solution exists at all.

## part8: Limits, uses and recap

1. Now for the honest part. Can we do even better than a square root? For a search without structure, the answer is no. It has been proven that every quantum algorithm needs a number of queries that grows at least like the square root of N.
2. The idea behind the proof is simple. Each query can push the state only a little toward one answer or another. After k queries, the total push, summed over all possible answers, is at most four k squared. But to tell N answers apart, it must be at least proportional to N. So k must grow like the square root of N.
3. This has an important consequence. The speed-up is quadratic, not exponential. Take a hard logic puzzle with forty switches. That is about a trillion combinations. Quantum search needs fewer than a million iterations. Impressive. But every two extra switches still double the work.
4. So quantum search alone does not make the famous hard problems, the N P complete problems, easy. Whether any quantum algorithm can solve them efficiently is not known, and most experts believe that the answer is no.
5. It does matter for cryptography. Searching for a one hundred and twenty-eight bit key would take, in principle, about two to the sixty-four iterations, instead of up to two to the one hundred and twenty-eight. The remedy is simple: use a longer key.
6. And what about our phone book? Well, it was a good picture, but not the best application. Before we can search a list in superposition, a quantum computer must be able to load it in superposition, and that is expensive. Quantum search is a better fit when the answers can be computed and checked, not just looked up.
7. There is a practical point as well. Quantum operations are slow, and they need error correction. A quadratic speed-up must first pay for all of that. So any real advantage will need very large problems, and much better machines than we have today.
8. But the idea reaches far beyond searching. Suppose any quantum algorithm succeeds with a small probability, p. Instead of repeating it about one over p times, we can rotate toward success in about one over the square root of p rounds. This is called amplitude amplification, and it is a building block of many other quantum algorithms.
9. Let's recap. An oracle marks the solutions with a sign. A reflection about the average turns that sign into a larger amplitude. Together, they form a rotation, and after about the square root of N steps, the state points at the solution. Stop there, and measure. It is provably the best possible, and phase estimation can even count the solutions for us.
10. So far in this series, we have treated qubits and gates as ideal objects. In the next video, we ask a very different question. What does it take to actually build a quantum computer?

## Numbers on screen and where they come from

| Claim | Value | Check |
|---|---|---|
| Sorted search, 10⁶ entries | 20 halvings | Part 1 |
| Unsorted, classical average | (N+1)/2 ≈ 500,000 | Part 1 |
| Quantum, N = 10⁶ | 785 iterations, failure 4 × 10⁻⁸ | Parts 1, 5 |
| Puzzle (a or b), (not b), (a → c) | unique solution 101 | Part 2 |
| N = 8, amplitudes | 0.354 → 0.884 after one iteration | Part 3 |
| N = 8, success | 12.5% → 78.1% → 94.5% | Part 3 |
| N = 64, 6 iterations | 99.7%; after 12: 0.007% | Parts 3, 5 |
| G is a rotation by θ in the (α, β) plane | sin(θ/2) = √(M/N) | Part 4 |
| N = 4 | one query, 100%; classical average 2.25 | Part 5 |
| N = 64, M = 4 | best at 3 iterations, 96% | Part 5 |
| Circuit for 101, two iterations (Qiskit) | 94.5%, others 0.78% each | Part 6 |
| Oracle built from the rules (compute, flip, uncompute) | same phase oracle | Part 6 |
| Counting, N = 16, M = 3, 6 counting qubits | outcomes 9 and 55 (48% each), estimate 2.92 | Part 7 |
| 40 variables | 1.1 × 10¹² combinations, 8.2 × 10⁵ iterations | Part 8 |
| 128-bit key | (π/4)·2⁶⁴ ≈ 2⁶³·⁷ iterations | Part 8 |

Standard results quoted without a numeric check: the Ω(√N) lower bound and its D_k ≤ 4k² argument; counting to error O(√M) with O(√N) queries; amplitude amplification with O(1/√p) rounds; no efficient quantum algorithm is known for NP-complete problems.
The crossover chart in Part 8 is schematic and labelled so on screen.
