from typing import Union
from collections.abc import Callable
from os import PathLike
from csv import reader, writer
from json import load, dump
from pathlib import Path


def map_key[T, U, V](record: dict[U, T], fn: Callable[[U], V]) -> dict[V, T]:
    """Map the keys of a dict through a function.

    Args:
        record: The dict to be mapped
        fn: A function taking a key as a parameter and return a new key

    Returns:
        A new dict
    """
    return {fn(key): value for key, value in record.items()}


def map_value[T, U, V](record: dict[T, U], fn: Callable[[U], V]) -> dict[T, V]:
    """Map the values of a dict through a function.

    Args:
        record: The dict to be mapped
        fn: A function taking a value as a parameter and return a new value

    Returns:
        A new dict
    """
    return {key: fn(value) for key, value in record.items()}


def map[T, U, V, W](
    record: dict[T, U], key_fn: Callable[[T], V], value_fn: Callable[[U], W]
) -> dict[V, W]:
    """Map the keys and values of a dict through separate functions.

    Args:
        record: The dict to be mapped
        key_fn: A function taking a key as a parameter and return a new key
        value_fn: A function taking a value as a parameter and return a new
        value

    Returns:
        A new dict
    """
    return {key_fn(key): value_fn(value) for key, value in record.items()}


def to_abs_path(relative_path: Union[str, PathLike[str]]):
    """Convert a relative path from the project's root directory to an absolute
    path

    Args:
        relative_path: The relative path to convert

    Returns:
        The resulting absolute path
    """
    return Path(__file__).parent / ".." / ".." / relative_path


def read_csv(file_path: Union[str, PathLike[str]]) -> dict:
    """Read from an csv file.

    Args:
        file_path: The path of the file

    Returns:
        The content of the csv
    """
    data = {}
    with open(to_abs_path(file_path), "r", newline="") as file:
        row_reader = reader(file)
        data = dict(row_reader)
    return data


def write_csv(record: dict, file_path: Union[str, PathLike[str]]):
    """Write to a csv file.

    Args:
        record: The dict to write from
        file_path: The path of the written file
    """
    with open(to_abs_path(file_path), "x", newline="") as file:
        row_writer = writer(file)
        row_writer.writerows(record.items())


def read_json(file_path: Union[str, PathLike[str]]) -> dict:
    """Read from an json file.

    Args:
        file_path: The path of the file

    Returns:
        The content of the json
    """
    data = {}
    with open(to_abs_path(file_path), "r", newline="") as file:
        data = load(file)
    return data


def write_json(record: dict, file_path: Union[str, PathLike[str]]):
    """Write to a json file.

    Args:
        record: The dict to write from
        file_path: The path of the written file
    """
    with open(to_abs_path(file_path), "x", newline="") as file:
        dump(record, file, indent=2)
