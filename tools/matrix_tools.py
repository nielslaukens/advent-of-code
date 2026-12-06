from fractions import Fraction

import numpy as np

from tools import tuple_tools


def matrix_minor(m: np.array, row: int, col: int) -> np.array:
    """
    Returns the matrix `m` with row `row` and column `col` removed
    """
    without_row = m[
                  [_ for _ in range(m.shape[0]) if _ != row],
                  :,
                  ]
    without_row_and_col = without_row[
                          :,
                          [_ for _ in range(m.shape[1]) if _ != col],
                          ]
    return without_row_and_col


def matrix_determinant(m: np.ndarray) -> Fraction | int:
    """
    Returns the determinant of the given matrix.
    Similar to numpy.linalg.det(), but keeps integers instead of going to float
    """
    if m.shape[0] != m.shape[1]:
        raise ValueError(f"Expected square matrix, got {m.shape}")
    N = m.shape[0]
    if N == 1:
        return int(m[0, 0])
    det = 0
    for i in range(N):
        minor = matrix_minor(m, 0, i)
        det_minor = matrix_determinant(minor)
        det += (-1)**i * int(m[0, i]) * det_minor
    return det


def matrix_inverse(m: np.ndarray) -> np.ndarray:
    """
    Does numpy.inverse(m), but returns Fractions instead of floats
    """
    det = matrix_determinant(m)
    inv = np.empty(m.shape, dtype='object')
    for _ in (it := np.nditer(m, flags=['multi_index'])):
        row, col = it.multi_index
        inv[row, col] = (-1)**(row + col) * Fraction(matrix_determinant(matrix_minor(m, row, col)), det)
    inv = inv.transpose()
    return inv


NTuple = tuple_tools.NTuple

def transform_matrix(
        pairs: list[tuple[NTuple, NTuple]],
) -> np.ndarray:
    """
    Given a list of pairs of coordinates, calculates the transformation matrix
    to project the first NTuple's onto second NTuple's:

    numpy.matmul(matrix, numpy.append(pairs[N][0], 1)) == pairs[N][1]
    """
    dimensions = len(pairs[0][0])
    for i, pair in enumerate(pairs):
        if len(pair[0]) != dimensions:
            raise ValueError(f"Element 0 of pair {i} has {len(pair[0])} elements, but expected {dimensions}")
        if len(pair[1]) != dimensions:
            raise ValueError(f"Element 1 of pair {i} has {len(pair[0])} elements, but expected {dimensions}")
    if len(pairs) > dimensions+1:
        raise ValueError(f"Expecting at most {dimensions+1} pairs for {dimensions} dimensions, got {len(pairs)}")
    if len(pairs) != dimensions+1:
        raise NotImplementedError()

    # Let's take the first point-pair for translation, and compensate for that for the remainder of the calculation
    pairs_minus_translation = [
        (tuple_tools.tuple_sub(a, pairs[0][0]), tuple_tools.tuple_sub(b, pairs[0][1]))
        for a, b in pairs
    ][1:]
    p = np.empty((len(pairs_minus_translation), dimensions))
    q = np.empty((len(pairs_minus_translation), dimensions))
    for i, pair in enumerate(pairs_minus_translation):
        a, b = pair
        p[:, i] = np.array(a)
        q[:, i] = np.array(b)

    xform = np.matmul(q, np.linalg.inv(p))

    offset = (
            np.array(pairs[0][1])[:, None]
            - np.matmul(xform, np.array(pairs[0][0])[:, None])
    )
    xform = np.append(xform, offset, axis=1)
    return xform


if __name__ == "__main__":
    A = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
    assert matrix_determinant(A) == 0

    A = np.array([[1, 2], [3, 4]])
    assert matrix_determinant(A) == -2
    B = matrix_inverse(A)
    assert np.all(np.matmul(A, B) == np.eye(2))
    assert np.all(np.matmul(B, A) == np.eye(2))

    c = [
        ((0, 0), (100, 100)),
        ((1, 0), (100, 200)),
        ((0, 1), (110, 100)),
    ]
    m = transform_matrix(c)
    for a, b in c:
        d = np.matmul(m, np.array([*a, 1]))
        assert np.all(d == b)

    c = [
        ((1, 0), (100, 200)),
        ((0, 0), (100, 100)),
        ((0, 1), (110, 100)),
    ]
    m = transform_matrix(c)
    for a, b in c:
        d = np.matmul(m, np.array([*a, 1]))
        assert np.all(d == b)

    c = [
        ((2, 1), (47, 30)),
        ((0, 2), (29, 59)),
        ((2, 0), (56, 35)),
    ]
    m = transform_matrix(c)
    for a, b in c:
        d = np.matmul(m, np.array([*a, 1]))
        assert np.all(d == b)
