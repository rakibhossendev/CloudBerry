"""Application lifecycle hook management."""

from __future__ import annotations

from collections.abc import Callable


LifecycleHook = Callable[[], None]


class LifecycleManager:
    """Tracks and executes startup and shutdown hooks in order."""

    def __init__(self) -> None:
        self._startup_hooks: list[LifecycleHook] = []
        self._shutdown_hooks: list[LifecycleHook] = []
        self._started: bool = False

    @property
    def is_started(self) -> bool:
        return self._started

    def on_startup(self, hook: LifecycleHook) -> None:
        """Register a callable to run during application startup."""
        if not callable(hook):
            raise TypeError(
                f"Startup hook must be callable, got {type(hook).__name__}"
            )
        self._startup_hooks.append(hook)

    def on_shutdown(self, hook: LifecycleHook) -> None:
        """Register a callable to run during application shutdown."""
        if not callable(hook):
            raise TypeError(
                f"Shutdown hook must be callable, got {type(hook).__name__}"
            )
        self._shutdown_hooks.append(hook)

    def startup(self) -> None:
        """Run all startup hooks once."""
        if self._started:
            return
        for hook in self._startup_hooks:
            hook()
        self._started = True

    def shutdown(self) -> None:
        """Run all shutdown hooks in reverse registration order."""
        if not self._started:
            return
        errors: list[Exception] = []
        for hook in reversed(self._shutdown_hooks):
            try:
                hook()
            except Exception as exc:
                errors.append(exc)
        self._started = False
        if errors:
            raise errors[0]
