# bedcmm/pattern/__init__.py
from ._config import implementation
from .py_impl import pattern, periodicity,normalize_periodicity,normalized_periodicity,continuity,nanperiodicity,cross_periodicity, period2index,NegativeValueWarning
import warnings
import sys

if implementation != 'Cython':
    python_exe = sys.executable
    warnings.warn(
        f"\n{'='*60}\n"
        f"[bedcmm] 高速版(Cython)がビルドされていないか、読み込めません。\n"
        f"現在は低速なPython版で動作しています。\n\n"
        f"高速化を有効にするには、以下のコマンドを実行してビルドしてください：\n"
        f" {python_exe} setup.py build_ext --inplace\n"
        f"{'='*60}\n",
        RuntimeWarning
    )

__all__ = ['pattern', 'periodicity','normalize_periodicity','normalized_periodicity', 'continuity', 'nanperiodicity', 'cross_periodicity', 'period2index','NegativeValueWarning','implementation']