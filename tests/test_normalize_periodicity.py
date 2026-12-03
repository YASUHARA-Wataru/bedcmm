import numpy as np
import pytest
from itertools import product

from bedcmm.pattern import (
    periodicity,
    normalize_periodicity,
    normalized_periodicity,
)


METHODS = [
    'lag0',
    'lagwise',
    'lagwise_left',
    'lagwise_right',
]

BOUNDED_METHODS = [
    'lagwise',
    'lagwise_left',
    'lagwise_right',
]

SHAPES = [
    (10,),
    (5, 8),
    (4, 5, 6),
]


# ----------------------------------------
# 参照実装
# ----------------------------------------

def reference_normalized_periodicity(
    data, periods, method
):

    # 追加
    if data.ndim == 1:
        periods = [periods]

    results = []

    for shifts in product(*periods):

        left_slice = tuple(
            slice(0, n - k)
            for n, k in zip(data.shape, shifts)
        )

        right_slice = tuple(
            slice(k, n)
            for n, k in zip(data.shape, shifts)
        )

        left = data[left_slice]
        right = data[right_slice]

        p = np.mean(np.minimum(left, right))

        if method == 'lag0':
            norm = np.mean(data)

        elif method == 'lagwise':
            norm = 0.5 * (
                np.mean(left) + np.mean(right)
            )

        elif method == 'lagwise_left':
            norm = np.mean(left)

        elif method == 'lagwise_right':
            norm = np.mean(right)

        else:
            raise ValueError(f'Unknown method: {method}')

        results.append(p / norm if norm > 0 else 0.0)

    shape = tuple(len(p) for p in periods)

    return np.asarray(results).reshape(shape)


# ----------------------------------------
# テストデータ
# ----------------------------------------

@pytest.fixture(params=SHAPES)
def sample(request):

    rng = np.random.default_rng(42)

    data = rng.random(request.param)

    if len(request.param) == 1:
        periods = np.arange(data.shape[0]//2)
    else:
        periods = [
            np.arange(n//2) for n in data.shape
        ]

    return data, periods


# ----------------------------------------
# 参照実装との一致
# ----------------------------------------

@pytest.mark.parametrize('method', METHODS)
def test_normalized_periodicity(sample, method):

    data, periods = sample

    actual = normalized_periodicity(
        data,
        periods=periods,
        method=method
    )

    expected = reference_normalized_periodicity(
        data, periods, method
    )

    np.testing.assert_allclose(
        actual, expected,
        rtol=1e-12,
        atol=1e-12
    )


# ----------------------------------------
# 正規化関数単体のテスト
# ----------------------------------------

@pytest.mark.parametrize('method', METHODS)
def test_normalize_periodicity(sample, method):

    data, periods = sample

    p = periodicity(data, periods=periods)

    actual = normalize_periodicity(
        data, p, periods, method=method
    )

    expected = reference_normalized_periodicity(
        data, periods, method
    )

    np.testing.assert_allclose(
        actual, expected,
        rtol=1e-12,
        atol=1e-12
    )


# ----------------------------------------
# periods=None のデフォルト動作
# ----------------------------------------

@pytest.mark.parametrize('method', METHODS)
@pytest.mark.parametrize('shape', [
    (10,),
    (11,),
    (5, 8),
    (4, 5, 7),
])
def test_default_periods(shape, method):

    rng = np.random.default_rng(42)
    data = rng.random(shape)
    if data.ndim == 1:
        periods = np.arange(shape[0]//2)
    else:
        periods = [
            np.arange(n // 2) for n in shape
        ]

    actual = normalized_periodicity(
        data, method=method
    )

    expected = reference_normalized_periodicity(
        data, periods, method
    )

    assert actual.shape == tuple(
        n // 2 for n in shape
    )

    np.testing.assert_allclose(
        actual, expected,
        rtol=1e-12,
        atol=1e-12
    )


# ----------------------------------------
# 任意のperiods（不連続・周期0なし）
# ----------------------------------------

@pytest.mark.parametrize('method', METHODS)
def test_custom_periods(method):

    rng = np.random.default_rng(42)
    data = rng.random((8, 9, 10))

    periods = [
        [1, 3, 5],
        [2, 4],
        [1, 2, 5, 7],
    ]

    actual = normalized_periodicity(
        data,
        periods=periods,
        method=method
    )

    expected = reference_normalized_periodicity(
        data, periods, method
    )

    assert actual.shape == (3, 2, 4)

    np.testing.assert_allclose(
        actual, expected,
        rtol=1e-12,
        atol=1e-12
    )


# ----------------------------------------
# 0～1の値域
# ----------------------------------------

@pytest.mark.parametrize('method', BOUNDED_METHODS)
def test_bounded(sample, method):

    data, periods = sample

    p = normalized_periodicity(
        data, periods=periods, method=method
    )

    assert np.all(p >= -1e-12)
    assert np.all(p <= 1.0 + 1e-12)


# ----------------------------------------
# lag0方式では1を超える場合がある
# ----------------------------------------

def test_lag0_can_exceed_one():

    data = np.array([1., 0., 1., 0., 1.])
    periods = [2]

    p = normalized_periodicity(
        data,
        periods=periods,
        method='lag0'
    )

    assert p[0] > 1.0


# ----------------------------------------
# 周期0では1になる
# ----------------------------------------

@pytest.mark.parametrize('method', METHODS)
def test_zero_period(sample, method):

    data, _ = sample
    if data.ndim == 1:
        periods = [0]
    else:
        periods = [[0] for _ in range(data.ndim)]

    p = normalized_periodicity(
        data,
        periods=periods,
        method=method
    )

    np.testing.assert_allclose(
        p, 1.0,
        rtol=1e-12,
        atol=1e-12
    )


# ----------------------------------------
# 振幅スケーリングに対する不変性
# ----------------------------------------

@pytest.mark.parametrize('method', METHODS)
@pytest.mark.parametrize('scale', [
    0.001, 10.0, 1000.0
])
def test_scale_invariance(sample, method, scale):

    data, periods = sample

    original = normalized_periodicity(
        data, periods=periods, method=method
    )

    scaled = normalized_periodicity(
        data * scale,
        periods=periods,
        method=method
    )

    np.testing.assert_allclose(
        original, scaled,
        rtol=1e-12,
        atol=1e-12
    )


# ----------------------------------------
# 全軸反転に対する対称性
# ----------------------------------------

@pytest.mark.parametrize('method', [
    'lag0', 'lagwise'
])
def test_flip_invariance(sample, method):

    data, periods = sample

    original = normalized_periodicity(
        data, periods=periods, method=method
    )

    flipped = normalized_periodicity(
        np.flip(data),
        periods=periods,
        method=method
    )

    np.testing.assert_allclose(
        original, flipped,
        rtol=1e-12,
        atol=1e-12
    )


def test_flip_left_right(sample):

    data, periods = sample

    left = normalized_periodicity(
        data,
        periods=periods,
        method='lagwise_left'
    )

    right = normalized_periodicity(
        np.flip(data),
        periods=periods,
        method='lagwise_right'
    )

    np.testing.assert_allclose(
        left, right,
        rtol=1e-12,
        atol=1e-12
    )


# ----------------------------------------
# 大振幅インパルスによる数値誤差
# ----------------------------------------

@pytest.mark.parametrize('method', METHODS)
@pytest.mark.parametrize('position', [0, -1])
def test_impulse_noise(sample, method, position):

    data, periods = sample
    data = data.copy()

    data.flat[position] = 1e18

    actual = normalized_periodicity(
        data, periods=periods, method=method
    )

    expected = reference_normalized_periodicity(
        data, periods, method
    )

    np.testing.assert_allclose(
        actual, expected,
        rtol=1e-12,
        atol=1e-12
    )


# ----------------------------------------
# 全要素がゼロの場合
# ----------------------------------------

@pytest.mark.parametrize('method', METHODS)
def test_all_zeros(sample, method):

    data, periods = sample
    data = np.zeros_like(data)

    with np.errstate(divide='raise', invalid='raise'):

        actual = normalized_periodicity(
            data,
            periods=periods,
            method=method
        )

    np.testing.assert_array_equal(
        actual,
        np.zeros_like(actual)
    )

# ----------------------------------------
# 正規化関数の異常な引数
# ----------------------------------------

@pytest.mark.parametrize(
    'data, p, periods, method',
    [
        # 空データ
        ([], [1], [0], 'lagwise'),

        # 負値
        ([1, -1], [1], [0], 'lagwise'),

        # shape不一致
        ([1, 2], [1, 2], [0], 'lagwise'),

        # 負の周期
        ([1, 2], [1], [-1], 'lagwise'),

        # 範囲外の周期
        ([1, 2], [1], [2], 'lagwise'),

        # 浮動小数点の周期
        ([1, 2], [1], [0.5], 'lagwise'),

        # 次元数不一致
        ([[1, 2]], [1], [0], 'lagwise'),

        # 未定義のmethod
        ([1, 2], [1], [0], 'invalid'),
    ]
)
def test_invalid_arguments(data, p, periods, method):

    with pytest.raises(Exception):

        normalize_periodicity(
            data, p, periods, method=method
        )


# ----------------------------------------
# ラッパー関数の異常な引数
# ----------------------------------------

@pytest.mark.parametrize(
    'data, periods, method',
    [
        ([], [0], 'lagwise'),
        ([1, -1], [0], 'lagwise'),
        ([1, 2], [0], 'invalid'),
    ]
)
def test_invalid_normalized_arguments(
    data, periods, method
):

    with pytest.raises(Exception):

        normalized_periodicity(
            data,
            periods=periods,
            method=method
        )
