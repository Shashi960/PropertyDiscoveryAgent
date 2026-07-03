from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel

from property_agent.config import settings
from property_agent.models.neighbourhood import NeighbourhoodInfo
from property_agent.models.property import PriceHistory, Property

T = TypeVar("T", bound=BaseModel)

_properties: list[Property] | None = None
_neighbourhoods: dict[str, NeighbourhoodInfo] | None = None
_price_histories: dict[str, PriceHistory] | None = None


def _load_json_list(path: Path, model: type[T]) -> list[T]:
    import json

    raw = json.loads(path.read_text(encoding="utf-8"))
    return [model.model_validate(item) for item in raw]


def _load_json_dict_by_key(path: Path, model: type[T], key: str) -> dict[str, T]:
    import json

    raw = json.loads(path.read_text(encoding="utf-8"))
    return {item[key]: model.model_validate(item) for item in raw}


def get_properties() -> list[Property]:
    global _properties
    if _properties is None:
        path = settings.data_dir / "properties.json"
        _properties = _load_json_list(path, Property)
    return _properties


def get_neighbourhoods() -> dict[str, NeighbourhoodInfo]:
    global _neighbourhoods
    if _neighbourhoods is None:
        path = settings.data_dir / "neighbourhoods.json"
        _neighbourhoods = _load_json_dict_by_key(path, NeighbourhoodInfo, "locality")
    return _neighbourhoods


def get_price_histories() -> dict[str, PriceHistory]:
    global _price_histories
    if _price_histories is None:
        path = settings.data_dir / "price_history.json"
        _price_histories = _load_json_dict_by_key(path, PriceHistory, "property_id")
    return _price_histories


def clear_cache() -> None:
    """Reset cached datasets (useful in tests)."""
    global _properties, _neighbourhoods, _price_histories
    _properties = None
    _neighbourhoods = None
    _price_histories = None
