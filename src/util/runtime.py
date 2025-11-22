from os import getenv
from pathlib import Path
from dotenv import load_dotenv
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler
from qiskit_ibm_runtime.accounts import AccountAlreadyExistsError

load_dotenv(Path(__file__).parent / ".." / ".." / ".env")
try:
    QiskitRuntimeService.save_account(
        token=getenv("API_KEY"),
        instance=getenv("INSTANCE"),
        set_as_default=True,
        plans_preference=["open"],
    )
except AccountAlreadyExistsError:
    pass

service = QiskitRuntimeService()


def get_most_recent_job():
    """Get the most recent job.

    Returns:
        The most recent job
    """
    return service.jobs(1, descending=True)[0]


__all__ = ["service", "Sampler"]
