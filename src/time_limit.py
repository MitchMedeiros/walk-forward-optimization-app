import gc
import multiprocessing
import traceback
from collections.abc import Callable
from multiprocessing.connection import Connection


class TimeLimitExceeded(Exception):
    pass


class ProcessKilled(Exception):
    """The child process died without a result, usually killed for running out of memory."""


def run_with_time_limit[T](func: Callable[[], T], seconds: float | None) -> T:
    """Runs func in a forked child process that is killed after the given seconds.

    Args:
        func: The function to run. Its result must be picklable.
        seconds: The time limit. None runs func in the current process with no limit.

    Returns:
        The value returned by func.

    Raises:
        TimeLimitExceeded: func did not finish in time.
        ProcessKilled: the child process died without a result.
        RuntimeError: func raised an exception.
    """
    if seconds is None:
        return func()

    receiver, sender = multiprocessing.Pipe(duplex=False)
    process = multiprocessing.get_context('fork').Process(target=_send_result, args=(func, sender), daemon=True)
    process.start()
    sender.close()
    try:
        if not receiver.poll(max(seconds, 0)):
            raise TimeLimitExceeded
        try:
            succeeded, value = receiver.recv()
        except EOFError:
            process.join()
            raise ProcessKilled(f"The child process exited with code {process.exitcode} without a result") from None
    finally:
        process.kill()
        process.join()
        receiver.close()

    if not succeeded:
        raise RuntimeError(f"The child process failed:\n{value}")
    return value


def _send_result(func: Callable[[], object], sender: Connection) -> None:
    # Collections then skip the objects inherited from the parent, so they stay fast and don't copy its memory pages.
    gc.freeze()
    try:
        result = (True, func())
    except Exception:
        result = (False, traceback.format_exc())
    sender.send(result)
