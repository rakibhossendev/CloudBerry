"""Dependency Injection Container with constructor injection and cycle detection."""

from __future__ import annotations

import inspect
from collections.abc import Callable
from typing import Any, get_type_hints

from ..exceptions.base import (
    CircularDependencyError,
    DependencyError,
    MissingDependencyError,
)
from .provider import ProviderDefinition, Scope, to_snake_case


class DIContainer:
    """Resolves classes and services using constructor dependency injection."""

    def __init__(self, name: str = "root") -> None:
        self.name = name
        self._providers: dict[type[Any], ProviderDefinition] = {}
        self._imported: dict[type[Any], DIContainer] = {}
        self._singletons: dict[type[Any], Any] = {}
        self._creation_order: list[Any] = []

    def register(
        self,
        token: type[Any],
        implementation: type[Any] | Callable[..., Any] | None = None,
        scope: Scope | None = None,
    ) -> None:
        """Register a provider class or factory under a token."""
        if not isinstance(token, type):
            raise DependencyError(
                f"Provider token must be a class/type, got {token!r}"
            )
        impl = implementation or token
        if not callable(impl):
            raise DependencyError(
                f"Provider implementation must be callable, got {impl!r}"
            )

        resolved_scope = scope or getattr(impl, "scope", Scope.SINGLETON)
        if not isinstance(resolved_scope, Scope):
            raise DependencyError(
                f"Invalid provider scope {resolved_scope!r}; expected Scope enum"
            )

        existing = self._providers.get(token)
        if existing is not None and existing.implementation is not impl:
            raise DependencyError(
                f"Conflicting provider registration for {token.__name__} in {self.name}"
            )

        self._providers[token] = ProviderDefinition(
            token=token,
            implementation=impl,
            scope=resolved_scope,
            source_container=self,
        )

    def register_instance(self, token: type[Any], instance: Any) -> None:
        """Register an already-constructed singleton instance."""
        if not isinstance(token, type):
            raise DependencyError(
                f"Provider token must be a class/type, got {token!r}"
            )
        self._providers[token] = ProviderDefinition(
            token=token,
            implementation=type(instance),
            scope=Scope.SINGLETON,
            source_container=self,
        )
        self._singletons[token] = instance

    def import_provider(self, token: type[Any], source_container: DIContainer) -> None:
        """Make an exported provider from another container visible in this one."""
        self._imported[token] = source_container

    def has_provider(self, token: type[Any]) -> bool:
        """Return True if token is registered locally or imported."""
        return token in self._providers or token in self._imported

    def resolve(
        self,
        token: type[Any],
        _stack: list[type[Any]] | None = None,
        request_cache: dict[type[Any], Any] | None = None,
    ) -> Any:
        """Resolve an instance for ``token``, injecting its constructor dependencies."""
        stack = list(_stack) if _stack is not None else []

        if token in stack:
            cycle = " -> ".join(t.__name__ for t in [*stack, token])
            raise CircularDependencyError(
                f"Circular dependency detected: {cycle}"
            )

        if token in self._providers:
            definition = self._providers[token]
            return self._resolve_definition(definition, stack, request_cache)

        if token in self._imported:
            source = self._imported[token]
            return source.resolve(token, _stack=stack, request_cache=request_cache)

        raise MissingDependencyError(
            f"Missing dependency {token.__name__} in container '{self.name}'"
        )

    def instantiate(
        self,
        cls: type[Any],
        _stack: list[type[Any]] | None = None,
        request_cache: dict[type[Any], Any] | None = None,
    ) -> Any:
        """Instantiate an arbitrary class (e.g. a Controller) using this container."""
        stack = list(_stack) if _stack is not None else []
        if cls in stack:
            cycle = " -> ".join(t.__name__ for t in [*stack, cls])
            raise CircularDependencyError(
                f"Circular dependency detected: {cycle}"
            )
        return self._construct(cls, [*stack, cls], request_cache)

    def _resolve_definition(
        self,
        definition: ProviderDefinition,
        stack: list[type[Any]],
        request_cache: dict[type[Any], Any] | None,
    ) -> Any:
        token = definition.token

        if definition.scope == Scope.SINGLETON:
            if token in self._singletons:
                return self._singletons[token]
            instance = self._construct(
                definition.implementation,
                [*stack, token],
                request_cache,
            )
            self._singletons[token] = instance
            self._creation_order.append(instance)
            self._call_on_init(instance)
            return instance

        if definition.scope == Scope.REQUEST and request_cache is not None:
            if token in request_cache:
                return request_cache[token]
            instance = self._construct(
                definition.implementation,
                [*stack, token],
                request_cache,
            )
            request_cache[token] = instance
            self._call_on_init(instance)
            return instance

        # TRANSIENT (or REQUEST outside an active HTTP request context)
        instance = self._construct(
            definition.implementation,
            [*stack, token],
            request_cache,
        )
        self._call_on_init(instance)
        return instance

    def _construct(
        self,
        target: type[Any] | Callable[..., Any],
        stack: list[type[Any]],
        request_cache: dict[type[Any], Any] | None,
    ) -> Any:
        init_fn = target.__init__ if isinstance(target, type) else target
        if init_fn is object.__init__:
            return target()

        sig = inspect.signature(init_fn)
        try:
            hints = get_type_hints(init_fn)
        except Exception:
            hints = {}

        kwargs: dict[str, Any] = {}
        for param_name, param in sig.parameters.items():
            if param_name == "self":
                continue
            if param.kind in (
                inspect.Parameter.VAR_POSITIONAL,
                inspect.Parameter.VAR_KEYWORD,
            ):
                continue

            dep_token = self._match_parameter_token(
                target_name=getattr(target, "__name__", str(target)),
                param_name=param_name,
                annotation=hints.get(param_name, param.annotation),
            )

            if dep_token is not None:
                kwargs[param_name] = self.resolve(
                    dep_token,
                    _stack=stack,
                    request_cache=request_cache,
                )
            elif param.default is not inspect.Parameter.empty:
                continue
            else:
                ann = hints.get(param_name, param.annotation)
                expected = (
                    ann.__name__
                    if isinstance(ann, type) and ann is not inspect.Parameter.empty
                    else repr(param_name)
                )
                target_label = getattr(target, "__name__", str(target))
                raise MissingDependencyError(
                    f"Cannot resolve dependency {expected} for "
                    f"'{target_label}.{param_name}' in container '{self.name}'"
                )

        return target(**kwargs)

    def _match_parameter_token(
        self,
        target_name: str,
        param_name: str,
        annotation: Any,
    ) -> type[Any] | None:
        # 1. Explicit type annotation
        if annotation is not inspect.Parameter.empty and isinstance(annotation, type):
            if self.has_provider(annotation):
                return annotation
            return None

        # 3. Fallback for untyped parameters: match snake_case of provider class name
        available_tokens = list(self._providers.keys()) + list(self._imported.keys())
        matches = [
            tok
            for tok in dict.fromkeys(available_tokens)
            if to_snake_case(tok.__name__) == param_name
        ]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            names = ", ".join(m.__name__ for m in matches)
            raise DependencyError(
                f"Ambiguous untyped parameter '{param_name}' on {target_name}; "
                f"matches multiple providers: {names}. Add a type annotation."
            )
        return None

    @staticmethod
    def _call_on_init(instance: Any) -> None:
        hook = getattr(instance, "on_init", None)
        if callable(hook):
            hook()

    def destroy(self) -> None:
        """Destroy all singleton instances created by this container."""
        for instance in reversed(self._creation_order):
            hook = getattr(instance, "on_destroy", None)
            if callable(hook):
                hook()
        self._creation_order.clear()
        self._singletons.clear()
