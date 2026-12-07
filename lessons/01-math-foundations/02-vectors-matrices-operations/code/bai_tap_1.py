from matrix_ops import Matrix

# hai ham kiem tra
def gan_bang(a, b):
    return abs(a - b) < 1e-9
def la_don_vi(M):
    I = Matrix.identity(M.rows)
    for i in range(M.rows):
        for j in range(M.cols):
            if not gan_bang(M.data[i][j], I.data[i][j]):
                return False
    return True

#thu voi 3 ma tran
cac_ma_tran = [
    Matrix([[4, 7], [2, 6]]),
    Matrix([[1, 2], [3, 4]]),
    Matrix([[0.5, -1], [3, 2.5]])
]

for A in cac_ma_tran:
    tich = A @ A.inverse_2x2()
    print("A =", A.data, "| det =", A.determinant())
    print("A @ A^-1 =", tich.data)
    print("La ma tran don vi? ", la_don_vi(tich))
    print()

#ma tran suy bien(singular)
suy_bien = Matrix([[1, 2], [2, 4]])
print("det = ", suy_bien.determinant())
try:
    suy_bien.inverse_2x2()
except ValueError as e:
    print("Loi: ", e)

