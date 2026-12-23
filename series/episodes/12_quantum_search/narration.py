"""Video 12 - Quantum Search.
One entry per beat (= one audio clip = one `with self.beat():` block).
Written for the ear: numbers in words. Every number is checked in checks.py."""

BEATS = {
    # ------------------------------------------------------------------ Part 1: the problem
    "part1": [
        "Well, in the last video, we saw how a quantum computer can find hidden periods. That worked because "
        "the problem had structure. In this video, we take the structure away, and ask what is left.",

        "Imagine a phone book with a million entries, sorted by name. If you have a name, finding the number "
        "is easy. You open the book in the middle, throw away one half, and repeat. About twenty steps are "
        "enough.",

        "But now suppose you only have a phone number, and you want to know whose it is. The order of the "
        "names no longer helps you. All you can do is check one entry after another.",

        "On average, you will need about half a million checks. If you are unlucky, nearly a million. For a "
        "classical computer, there is no better way. No structure means no shortcut.",

        "Now, here is the surprising part. A quantum computer can solve a search problem of this size with "
        "only about seven hundred and eighty-five steps. Not half a million. Seven hundred and eighty-five.",

        "You may have heard that a quantum computer simply tries all the answers at the same time. That is "
        "not how it works, and by the end of this video, you will see why. The real story is about "
        "interference, and about a slow, steady rotation.",

        "So, here is the plan. First, we say precisely what searching means. Then we build the algorithm, and "
        "watch it work. Then we look at the beautiful geometry behind it, and turn it into a real circuit. "
        "And at the end, we ask what it can do, and just as important, what it can not do.",
    ],

    # ------------------------------------------------------------------ Part 2: the oracle
    "part2": [
        "Let's start by stating the problem carefully. We have N items, and we label them from zero to N "
        "minus one. We choose N equal to two to the n, so that every label fits into exactly n bits.",

        "Some of these items are solutions. We describe them with a function, f. It returns one if x is a "
        "solution, and zero if it is not. We write M for the number of solutions.",

        "We think of this function as a black box, and we call it the oracle. We can hand it an item, and it "
        "answers yes or no. The cost of a search is the number of times we have to ask.",

        "Now, you might object here. If the oracle recognizes the answer, does it not already know the "
        "answer? Well, no. Knowing a solution, and recognizing a solution, are two very different things.",

        "Here is a small example. Three switches, a, b and c, each on or off, and three rules. First, a or b "
        "must be on. Second, b must be off. And third, if a is on, then c must be on too.",

        "Checking one guess against these rules is quick, and you can build the checker without having any "
        "idea what the answer is. But to find the answer, you have to search.",

        "With three switches, there are eight combinations. Let's test them all. Only one of them passes "
        "every rule: a on, b off, c on. In binary, one, zero, one. We'll keep this as our running example.",

        "A quantum computer can ask the oracle about a superposition of all items in a single query. We "
        "arrange it so that the oracle answers with a sign. If x is a solution, its amplitude is multiplied "
        "by minus one. If not, nothing happens. This is the phase kickback we met in the last video.",

        "But there is a catch. A measurement only sees the square of an amplitude, and squaring removes the "
        "sign. If we measured now, we would learn nothing at all. The solution is marked, but the mark is "
        "invisible. So we need a second idea, one that turns a hidden sign into a visible probability.",
    ],

    # ------------------------------------------------------------------ Part 3: the Grover iteration
    "part3": [
        "That second idea is the heart of the algorithm. Let's watch it with our eight items. We begin with "
        "every qubit in zero, and apply a Hadamard gate to each one.",

        "Now all eight amplitudes are equal: one over the square root of eight, or about zero point three "
        "five. If we measured here, we would get a random item. The chance of finding the right one is one "
        "in eight. No better than guessing.",

        "Step one. We call the oracle, and it flips the sign of the solution. Its bar now points down.",

        "Look at the average of all the amplitudes, the dashed line. Because one bar has turned negative, the "
        "average has dropped a little.",

        "Step two. We reflect every amplitude about that average. The seven ordinary bars were slightly above "
        "the line, so they land slightly below it. But the marked bar was far below the line. So it is thrown "
        "far above it.",

        "In a single round, the marked amplitude has grown from zero point three five to zero point eight "
        "eight. And the probability of finding the solution has jumped from twelve and a half percent to "
        "about seventy-eight percent.",

        "These two steps together, flip and reflect, are called one Grover iteration. Let's do it again. "
        "Flip the sign. Find the new average. Reflect. And now the probability is about ninety-four and a "
        "half percent, after only two calls to the oracle.",

        "This is interference at work. The amplitudes of the wrong answers mostly cancel, and the amplitude of the "
        "right answer builds up. Nothing was tried one by one, and nothing was read out along the way.",

        "Reflecting about the average may sound exotic, but it is an ordinary quantum operation. Apply the "
        "Hadamards, flip the sign of every state except zero, and apply the Hadamards again.",

    ],

    # the 3D "probability city" has its own camera, so it is its own scene
    "part3b": [
        "Here is a larger search. Sixty-four items, one solution, and every tower shows the amplitude of one "
        "item. With each iteration, the solution rises, and the rest of the city sinks into the ground. "
        "After six iterations, the probability of success is ninety-nine point seven percent.",
    ],

    # ------------------------------------------------------------------ Part 4: the geometry
    "part4": [
        "Now, why does this work so well? There is a beautiful picture behind it. And although the state may "
        "live in a space with millions of dimensions, the picture needs only two.",

        "Put all the wrong answers together, in one equal superposition. We call this state alpha. And put "
        "all the solutions together in another one. We call that state beta. These two are perpendicular, so "
        "we can use them as the axes of a plane.",

        "Our starting state, psi, lies in this plane. Most items are wrong answers, so it points almost along "
        "alpha. It leans toward beta by only a small angle, which we call theta over two. The sine of that "
        "angle is the square root of M over N.",

        "Now watch the oracle. It changes the sign of the beta part, and leaves the alpha part alone. In our "
        "picture, that is a reflection. The state is mirrored across the alpha axis.",

        "The second step is also a reflection, but across a different line: the original state, psi. So the "
        "state jumps back up, and lands higher than where it began.",

        "And here is the key fact. Two reflections, one after the other, make a rotation. Every Grover "
        "iteration turns the state by the same angle, theta, toward the solutions.",

        "So the whole algorithm is one steady rotation. After k iterations, the angle from alpha is two k "
        "plus one, times theta over two. And the probability of success is the square of its sine.",

        "This also tells us how long the search takes. We want to turn by about ninety degrees, to reach "
        "beta. For a large search, each step turns by about two times the square root of M over N. Divide one "
        "by the other, and we need about pi over four, times the square root of N over M iterations.",

        "That is where the square root comes from. Here is another way to see it. In a classical search, "
        "every check adds a fixed amount to your probability of success. In a quantum search, every step "
        "first adds a nearly fixed amount to the amplitude. And the probability is the amplitude squared.",
    ],

    # ------------------------------------------------------------------ Part 5: when to stop
    "part5": [
        "So, what happens if we just keep going? Let's follow the probability of success for sixty-four items "
        "with one solution. On the left, the rotating state. On the right, its probability.",

        "The curve climbs, slowly at first, and then quickly. After six iterations, we are almost exactly at "
        "beta, with ninety-nine point seven percent.",

        "But if we continue, the state rotates past beta, and the probability falls again. After twelve "
        "iterations, it is almost zero. We have worked twice as hard, and lost the answer.",

        "This is very different from a classical search, where more work never hurts. A quantum search is more "
        "like baking. You need to know when to open the oven.",

        "There is one especially pretty case. With four items and one solution, the starting angle is exactly "
        "thirty degrees. One iteration triples it to ninety. So a single query finds the solution with "
        "certainty. A classical search needs two and a quarter checks on average.",

        "And for our million entries, the best moment to stop is after seven hundred and eighty-five "
        "iterations. The chance of failure is then below one in a million.",

        "If there are several solutions, the search is even faster. With four solutions among the sixty-four "
        "items, three iterations are enough, and we find one of the four with a probability of ninety-six "
        "percent.",
    ],

    # ------------------------------------------------------------------ Part 6: the circuit
    "part6": [
        "Let's now turn this into a real circuit, for our puzzle with the three switches. Three qubits hold "
        "the eight combinations, and the solution is one, zero, one.",

        "First, three Hadamards create the equal superposition.",

        "Next comes the oracle. A doubly controlled Z gate flips the sign of the state one, one, one. We want "
        "to flip one, zero, one instead. So we put an X gate on the middle qubit, before and after.",

        "Now, to be honest, we used the answer to draw this small circuit. A real oracle does not need it. It "
        "computes the rules of the puzzle on extra qubits, flips the sign if all of them hold, and then "
        "uncomputes. For our puzzle, both versions act on the three qubits in exactly the same way.",

        "Then the reflection about the average. Hadamards, X gates, a doubly controlled Z, X gates, and "
        "Hadamards. This gives the reflection up to an overall minus sign, which no measurement can detect.",

        "We repeat this block twice, because for eight items, two iterations are optimal. And then we measure.",

        "Here is the result from Qiskit. The outcome one, zero, one appears with a probability of ninety-four "
        "and a half percent. Each of the other seven has less than one percent.",

        "And if we are unlucky and get a wrong answer, it does no harm. One more question to the oracle tells "
        "us that it is wrong, and we simply run the search again.",
    ],

    # ------------------------------------------------------------------ Part 7: quantum counting
    "part7": [
        "There is one gap left to close. To know when to stop, we need to know M, the number of solutions. "
        "What if nobody tells us?",

        "Here, the last video comes back to help us. We have just seen that the Grover iteration is a "
        "rotation by the angle theta. And a rotation has two eigenvalues, e to the i theta, and e to the "
        "minus i theta. So the number of solutions is hidden in a phase.",

        "And we already know how to read out a phase: with phase estimation. We apply controlled Grover "
        "iterations, one, two, four, eight, and so on, and finish with an inverse quantum Fourier transform. "
        "This is called quantum counting.",

        "Let's try it with sixteen items, three of them solutions, and six counting qubits. The outcomes "
        "gather around two values, nine and fifty-five. These are the two signs of the same angle.",

        "Put either of them into the formula, N times the sine squared of theta over two, and we get an "
        "estimate of about two point nine. Round it, and the answer is three. We have counted the solutions "
        "without finding a single one.",

        "And counting is fast, too. The number of queries grows like the square root of N, and the typical "
        "error grows only like the square root of M. It can even tell us whether a solution exists at all.",
    ],

    # ------------------------------------------------------------------ Part 8: limits, uses, recap
    "part8": [
        "Now for the honest part. Can we do even better than a square root? For a search without structure, the "
        "answer is no. It has been proven that every quantum algorithm needs a number of queries that grows at "
        "least like the square root of N.",

        "The idea behind the proof is simple. Each query can push the state only a little toward one answer "
        "or another. After k queries, the total push, summed over all possible answers, is at most four k "
        "squared. But to tell N answers apart, it must be at least proportional to N. So k must grow like the "
        "square root of N.",

        "This has an important consequence. The speed-up is quadratic, not exponential. Take a hard logic "
        "puzzle with forty switches. That is about a trillion combinations. Quantum search needs fewer than a "
        "million iterations. Impressive. But every two extra switches still double the work.",

        "So quantum search alone does not make the famous hard problems, the N P complete problems, easy. "
        "Whether any quantum algorithm can solve them efficiently is not known, and most experts believe "
        "that the answer is no.",

        "It does matter for cryptography. Searching for a one hundred and twenty-eight bit key would take, in "
        "principle, about two to the sixty-four iterations, instead of up to two to the one hundred and "
        "twenty-eight. The remedy is simple: use a longer key.",

        "And what about our phone book? Well, it was a good picture, but not the best application. Before we "
        "can search a list in superposition, a quantum computer must be able to load it in superposition, and "
        "that is expensive. Quantum search is a better fit when the answers can be computed and checked, "
        "not just looked up.",

        "There is a practical point as well. Quantum operations are slow, and they need error correction. A "
        "quadratic speed-up must first pay for all of that. So any real advantage will need very large "
        "problems, and much better machines than we have today.",

        "But the idea reaches far beyond searching. Suppose any quantum algorithm succeeds with a small "
        "probability, p. Instead of repeating it about one over p times, we can rotate toward success in about "
        "one over the square root of p rounds. This is called amplitude amplification, and it is a building "
        "block of many other quantum algorithms.",

        "Let's recap. An oracle marks the solutions with a sign. A reflection about the average turns that "
        "sign into a larger amplitude. Together, they form a rotation, and after about the square root of N "
        "steps, the state points at the solution. Stop there, and measure. It is provably the best possible, "
        "and phase estimation can even count the solutions for us.",

        "So far in this series, we have treated qubits and gates as ideal objects. In the next video, we ask a "
        "very different question. What does it take to actually build a quantum computer?",
    ],
}
