from collections.abc import Awaitable, Callable

from pydantic import BaseModel, JsonValue, TypeAdapter

from mission_engine.contracts import MissionStatus

type ScenarioAction[C] = Callable[[C], Awaitable[MissionStatus]]
type ScenarioLoader[C] = Callable[[dict[str, JsonValue]], ScenarioAction[C]]

_DOCUMENT = TypeAdapter(dict[str, JsonValue])


class ScenarioResolutionError(ValueError):
    """The input does not identify a registered scenario."""


class ScenarioRegistry[C]:
    def __init__(self, *, default: str | None = None) -> None:
        self._default = default
        self._loaders: dict[str, ScenarioLoader[C]] = {}
        self._legacy_fields: dict[str, str] = {}

    def register[M: BaseModel](
        self,
        name: str,
        model: type[M],
        execute: Callable[[M, C], Awaitable[MissionStatus]],
        *,
        legacy_field: str | None = None,
    ) -> None:
        if not name or name in self._loaders:
            raise ValueError(f"Invalid or duplicate scenario name: {name!r}.")
        if legacy_field is not None and (
            not legacy_field
            or legacy_field == "scenario"
            or legacy_field in self._legacy_fields
        ):
            raise ValueError(f"Invalid or duplicate legacy selector: {legacy_field!r}.")

        def load(payload: dict[str, JsonValue]) -> ScenarioAction[C]:
            mission = model.model_validate(payload)

            async def run(context: C) -> MissionStatus:
                return await execute(mission, context)

            return run

        self._loaders[name] = load
        if legacy_field is not None:
            self._legacy_fields[legacy_field] = name

    def resolve(self, raw: bytes) -> ScenarioAction[C]:
        payload = _DOCUMENT.validate_json(raw)
        if "scenario" in payload:
            name = payload.pop("scenario")
            if not isinstance(name, str) or not name:
                raise ScenarioResolutionError(
                    "The scenario identifier must be a non-empty string."
                )
        else:
            name = self._resolve_legacy(payload)
        if name is None or name not in self._loaders:
            raise ScenarioResolutionError("Select a registered mission scenario.")
        return self._loaders[name](payload)

    def _resolve_legacy(self, payload: dict[str, JsonValue]) -> str | None:
        matches = []
        for field, name in self._legacy_fields.items():
            if field not in payload:
                continue
            if payload[field] is None:
                del payload[field]
            else:
                matches.append(name)
        if len(matches) > 1:
            raise ScenarioResolutionError(
                "Multiple legacy selectors match. Specify a scenario explicitly."
            )
        return matches[0] if matches else self._default
