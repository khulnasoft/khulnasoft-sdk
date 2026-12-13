"""Run simple non-suspending coroutines synchronously."""

import typing

_T = typing.TypeVar("_T")


def iter_coroutine[T](coro: typing.Coroutine[None, None, T]) -> T:
    """Execute a non-suspending coroutine synchronously."""
    try:
        coro.send(None)
    except StopIteration as ex:
        return ex.value  # type: ignore [no-any-return]
    else:
        raise RuntimeError(f"coroutine {coro!r} did not stop after one iteration!")
    finally:
        coro.close()


__all__ = ["iter_coroutine"]
