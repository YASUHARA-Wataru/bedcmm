import pytest
import numpy as np
from bedcmm.pattern.py_impl import pattern, periodicity

def test_pattern_1d_calculation():
    # パターンマッチングの数値計算テスト
    data = np.array([1.0, 0.0, 2.0, 4.0, 0.0, 8.0], dtype=np.float64)
    base = np.array([1.0, 0.0, 2.0], dtype=np.float64)
    
    # インデックス0: [1,0,2]/[1,0,2] -> min(1/1, 2/2) = 1.0
    # インデックス3: [4,0,8]/[1,0,2] -> min(4/1, 8/2) = 4.0
    result = pattern(data, base)
    
    assert result[0] == 1.0
    assert result[3] == 4.0

def test_periodicity_warning_on_negative(recwarn):
    # 負の値が含まれる場合に警告が出るかテスト
    data = np.array([-1.0, 2.0, 3.0])
    periodicity(data)
    
    assert len(recwarn) > 0
    assert "data contains negative" in str(recwarn[-1].message)

def test_pattern_dimension_mismatch():
    # データとベースの次元が合わない場合に例外を投げるか
    data = np.array([1, 2, 3])
    base = np.array([[1, 2], [3, 4]]) # 2D base vs 1D data
    
    with pytest.raises(Exception) as excinfo:
        pattern(data, base)
    assert "base must be same dimention" in str(excinfo.value)

# データサイズが0の場合
@pytest.mark.parametrize("shape", [
    (0,),
    (0, 5),
    (5, 0),
    (0, 5, 6),
    (4, 0, 6),
    (4, 5, 0),
])
def test_periodicity_empty_data(shape):
    data = np.empty(shape, dtype=np.float64)
    periods = np.zeros((1, data.ndim), dtype=np.int64)

    with pytest.raises(Exception):
        periodicity(data, periods=periods)


# periodsが範囲外の場合
@pytest.mark.parametrize("shape, periods", [
    # 1次元
    ((4,), [-1]),
    ((4,), [4]),

    # 2次元
    ((4, 5), [[-1, 0]]),
    ((4, 5), [[0, -1]]),
    ((4, 5), [[4, 0]]),
    ((4, 5), [[0, 5]]),

    # 3次元
    ((4, 5, 6), [[-1, 0, 0]]),
    ((4, 5, 6), [[0, -1, 0]]),
    ((4, 5, 6), [[0, 0, -1]]),
    ((4, 5, 6), [[4, 0, 0]]),
    ((4, 5, 6), [[0, 5, 0]]),
    ((4, 5, 6), [[0, 0, 6]]),

    # 正常値と異常値が混在する場合
    ((4,), [[0], [4]]),
    ((4, 5), [[0, 0], [3, 5]]),
    ((4, 5, 6), [[0, 0, 0], [3, 4, 6]]),
])
def test_periodicity_out_of_range(shape, periods):
    data = np.ones(shape, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.int64)

    with pytest.raises(Exception):
        periodicity(data, periods=periods)


# periodsが有効範囲の境界値の場合
@pytest.mark.parametrize("shape, periods", [
    # 1次元
    ((4,), [0,3]),

    # 2次元
    ((4, 5), [[0,3], [0,4]]),

    # 3次元
    ((4, 5, 6), [
        [0, 3],
        [0, 4],
        [0, 5],
    ]),

    # 各次元の長さが1の場合
    ((1,), [0]),
    ((1, 1), [[0],[0]]),
    ((1, 1, 1), [[0],[0],[0]]),
])
def test_periodicity_valid_boundary(shape, periods):
    data = np.ones(shape, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.int64)

    result = periodicity(data, periods=periods)
    if len(shape) == 1:
        periods = [periods]

    result_shape = []
    for period in periods:
        result_shape.append(len(period))
    desierd = np.ones(result_shape,dtype=np.float64)

    np.testing.assert_allclose(
        result,
        desierd,
    )