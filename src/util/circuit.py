from typing import Any, Union
from datetime import datetime
from os import PathLike
from pathlib import Path

from qiskit import transpile, QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit.visualization import plot_histogram
import matplotlib.pyplot as plt

from util.record import read_json, write_json
from util.runtime import service, Sampler


class Circuit:
    def __init__(self):
        self._circuit = QuantumCircuit()

    def run(self, shots: int) -> dict:
        """Run the circuit on an IBM quantum backend.

        Args:
            shots: The number of shots to run

        Returns:
            The counts for each measured outcome
        """
        backend = service.least_busy()
        sampler = Sampler(backend)
        compiled = transpile(self._circuit, backend=backend)
        job = sampler.run([compiled], shots=shots)
        result = job.result()
        pub_result = result[0]
        return pub_result.data.c.get_counts()

    def simulate(self, shots: int) -> dict:
        """Run the circuit using a simulator.

        Args:
            shots: The number of shots to run

        Returns:
            The count for each measured outcomes
        """
        sim = AerSimulator()
        compiled = transpile(self._circuit, sim)
        return sim.run(compiled, shots=shots).result().get_counts()

    def draw(self):
        """Draw the circuit"""
        self._circuit.draw("mpl")
        plt.show()

    def __str__(self) -> str:
        return str(self._circuit.draw())


def histogram(counts: dict[Any, int]):
    """Plot a histogram for the given count data.

    Args:
        counts: A dict whose values are counts
    """
    plot_histogram(counts)
    plt.show()


def write_json_with_time(counts: dict, directory: Union[str, PathLike[str]]):
    """Write a dict to a json file with the current time as the name.

    Args:
        counts: The dict to write
        directory: The directory that the json file with be in
    """
    absolute_dir = Path(__file__).parent / ".." / ".." / directory
    absolute_dir.mkdir(exist_ok=True)
    time = datetime.now().replace(microsecond=0).isoformat()
    file_path = absolute_dir / f"{time}.json"
    write_json(counts, file_path)  # type: ignore


def read_most_recent_json(directory: Union[str, PathLike[str]]) -> dict:
    """Read from the json file with the most recent time as the file name in
    a directory.

    Args:
        directory: The directory to look for the most recent json file

    Returns:
        The content of the json
    """
    absolute_dir = Path(__file__).parent / ".." / ".." / directory
    all_files = sorted(list(absolute_dir.glob("*.json")))
    return read_json(absolute_dir / all_files[-1])
