from math import asin, sqrt
from scipy.stats import chisquare
from qiskit import QuantumCircuit

from util.circuit import Circuit, histogram, write_json_with_time


def _reverse_range(length: int):
    """Generate a descending range (length - 1, length - 2, ..., 0).

    Args:
        length: The length of the generated range

    Returns:
        The descending range with the given length
    """
    return range(length - 1, -1, -1)


class RNG(Circuit):
    """Class for generating a random number generator."""

    def __init__(self, n: int):
        """Create a new random number generator circuit.

        Args:
            n: The upper bound (exclusive) of the range of possible generated
            integers

        Raises:
            ValueError: If n is not greater than zero
        """
        if n <= 0:
            raise ValueError("n must be at least 1.")

        # Largest number needed to represent is n - 1.
        num_bits = (n - 1).bit_length()
        # Indices of 1-bit in n's binary represenation.
        one_indices = [i for i in _reverse_range(n.bit_length()) if 1 << i & n]
        # Number of RY gates in the circuit
        num_ry = len(one_indices) - 1
        # Number of Hadamard gates in the circuit
        num_hadamard = num_bits if num_ry == 0 else num_bits - 1
        circuit = QuantumCircuit(1, num_hadamard + num_ry)

        if num_ry != 0:
            for i in range(num_ry):
                # For each 1-bit of n except the least significant 1-bit, apply
                # an RY gate that sets the probability of measuring |1> to
                # mod / (power + mod). This is the probability of a randomly
                # generated number having this bit (at index bit_i) be 1,
                # assuming all more significant bits have the same values as n.
                bit_i = one_indices[i]
                power = 1 << bit_i
                mod = n & (power - 1)
                one_prob = mod / (power + mod)

                circuit.reset(0)
                circuit.ry(2 * asin(sqrt(one_prob)), 0)
                circuit.measure(0, num_hadamard + num_ry - 1 - i)

        for i in _reverse_range(num_hadamard):
            # Used for the least significant bits of the generated number,
            # after encountering a RY bit measuring to |0>, or after going
            # through all 1-bits of n.
            circuit.h(0)
            circuit.measure(0, i)

        self._n = n
        self._one_indices = one_indices
        self._num_hadamard = num_hadamard
        self._num_ry = num_ry
        self._circuit = circuit

    def run(self, shots: int) -> dict[int, int]:
        """Run the circuit on an IBM quantum backend.

        Args:
            shots: The number of shots to run

        Returns:
            The count for each generated value
        """
        bit_str_counts = super().run(shots)
        return self.bits_to_int_counts(bit_str_counts)

    def simulate(self, shots: int) -> dict[int, int]:
        """Run the circuit using a simulator.

        Args:
            shots: The number of shots to run

        Returns:
            The count for each generated value
        """
        bit_str_counts = super().simulate(shots)
        return self.bits_to_int_counts(bit_str_counts)

    def bits_to_int_counts(self, bit_str_counts: dict[str, int]) -> dict[int, int]:
        """Convert a dict with bit-string keys into a dict with int keys.

        Args:
            bit_str_counts: The dict to convert

        Returns:
            A new dict with int keys
        """

        int_counts = {}
        for bit_str, count in bit_str_counts.items():
            hadamard_bits = bit_str[self._num_ry :]
            ry_bits = bit_str[: self._num_ry]
            int_result = 0
            meet_a_one = False
            for i in range(self._num_ry):
                one_index = self._one_indices[i]
                if ry_bits[i] == "0":
                    int_result += int(hadamard_bits[:one_index], 2)
                    meet_a_one = True
                    break

                int_result += 1 << one_index

            least_sig = self._one_indices[-1]
            if not meet_a_one and least_sig != 0:
                int_result += int(hadamard_bits[-least_sig:], 2)

            if int_result in int_counts:
                int_counts[int_result] += count
            else:
                int_counts[int_result] = count

        return dict(sorted(int_counts.items()))

    def chi_square(self, counts: dict[int, int]):
        """Perform a Chi-squared test on a set of outcome counts.

        Args:
            counts: dict of outcomes and their number of occurences

        Returns:
            An object containing attributes:
                statistic: The Chi-squared statistic
                pvalue: The p-value of the test
        """
        shots = sum(counts.values())
        observed = [0] * len(counts)
        for key, value in counts.items():
            observed[key] = value
        expected = [shots / self._n] * self._n
        expected.extend([0] * (len(counts) - self._n))
        return chisquare(observed, expected)


if __name__ == "__main__":
    random = RNG(67)
    random.draw()
    counts = random.simulate(5000)
    write_json_with_time(counts, "data/rng/sim")
    print(random.chi_square(counts))
    histogram(counts)
