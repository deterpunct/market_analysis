from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from core.models import Signal


class BaseAdapter(ABC):
  signal_type: str = ""

  def __init__(self, samples_dir: Path) -> None:
    self.samples_dir = samples_dir

  @abstractmethod
  def fetch(self, market: str, category: str, **kwargs) -> Signal:
    raise NotImplementedError
