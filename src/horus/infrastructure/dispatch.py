"""Tool body dispatch: keep synchronous tool work off the MCP event loop."""

import asyncio
import inspect
from functools import wraps
from typing import Awaitable, Callable, TypeVar

from horus.infrastructure.thread_affinity import run_uia_affine

T = TypeVar("T")


def run_tool(*, run_sync_in_thread: bool = True):
    """Wrap a tool function so it is always awaitable.

    run_sync_in_thread: for a synchronous ``func``, dispatch the call to a generic
        worker thread so it cannot block the event loop (the default). Set to False
        for UIAutomation/comtypes-affine tools: they run on the single dedicated UIA
        worker instead, preserving COM apartment affinity without blocking the MCP
        event loop. Ignored for async ``func``; async tools that need UIA must call
        ``run_uia_affine`` around the UIA operation itself.
    """

    def decorator(func: Callable[..., Awaitable[T]]) -> Callable[..., Awaitable[T]]:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> T:
            if inspect.iscoroutinefunction(func):
                return await func(*args, **kwargs)
            if run_sync_in_thread:
                return await asyncio.to_thread(func, *args, **kwargs)
            return await run_uia_affine(func, *args, **kwargs)

        return wrapper

    return decorator
