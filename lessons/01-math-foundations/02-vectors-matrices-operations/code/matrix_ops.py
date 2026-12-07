class Vector:
    def __init__(self, data):
        self.data = list(data)
        self.size = len(self.data)
    def __repr__(self) -> str:
        return f"Vector({self.data})"
    def __add__(self, other):
        return Vector([a + b for a, b in zip(self.data, other.data)])
    def __sub__(self, other):
        return Vector([a - b for a,b in zip(self.data, other.data)])
    def __mul__(self, scalar):
        return Vector([x * scalar for x in self.data])
    def dot(self,other):
        return sum(a * b for a, b in zip(self.data, other.data))
    def magnitude(self):
        return sum (x ** 2 for x in self.data) ** 0.5

class Matrix:
    def __init__(self, data):
        self.data = [list(row) for row in data]
        self.rows = len(self.data)
        self.cols = len(self.data[0])
        self.shape = (self.rows, self.cols)
    def __repr__(self) -> str:
        rows_str = "\n ".join(str(row) for row in self.data)
        return f"Matrix({self.shape}):\n {rows_str}"
    def __add__(self, other):
        if self.shape != other.shape:
            raise ValueError(f"Cannot add shapes {self.shape} and {other.shape}")
        return Matrix([
            [self.data[i][j] + other.data[i][j] for j in range(self.cols)]
            for i in range(self.rows)
        ])
    def __sub__(self, other):
        if self.shape != other.shape:
            raise ValueError(f"Cannot subtract shapes {self.shape} and {other.shape}")
        return Matrix([
            [self.data[i][j] - other.data[i][j] for j in range (self.cols)]
            for i in range(self.rows)
        ])
    def scalar_multiply(self, scalar):
        return Matrix([
            [self.data[i][j] * scalar for j in range(self.cols)]
            for i in range(self.rows)
        ])
    def element_wise_multiply(self, other):
        return Matrix([
            [self.data[i][j] * other.data[i][j] for j in range(self.cols)]
            for i in range(self.rows)
        ])
    def matmul(self, other):
        if self.cols != other.rows:
            raise ValueError(
                f"Cannot multiply shapes {self.shape} and {other.shape}: "
                f"inner dimensions {self.cols} != {other.rows}"
            )
        return Matrix([
            [sum(self.data[i][k] * other.data[k][j] for k in range(self.cols))
             for j in range(other.cols)]
            for i in range(self.rows)
        ])

    def __matmul__(self, other):
        return self.matmul(other)
    def transpose(self):
        return Matrix([
            [self.data[i][j] for i in range(self.rows)]
            for j in range(self.cols)
        ])
    @property
    def T(self):
        return self.transpose()
    def determinant(self):
        if self.rows != self.cols:
            raise ValueError("Determinant requires a square matrix")
        if self.rows == 1:
            return self.data[0][0]
        if self.rows == 2:
            a, b = self.data[0]
            c, d = self.data[1]
            return a * d - b * c
        total = 0
        for j in range(self.cols):
            minor = Matrix([row[:j] + row[j +1:] for row in self.data[1:]])
            total += ((-1) ** j) * self.data[0][j] * minor.determinant()
        return total

    def inverse_2x2(self):
        if self.shape != (2, 2):
            raise ValueError("inverse_2x2 requires a 2x2 matrix")
        det = self.determinant()
        if det == 0:
            raise ValueError("Matrix is singular (determinant = 0), no inverse")
        a, b = self.data[0]
        c, d = self.data[1]
        return Matrix([[d, -b], [-c, a]]).scalar_multiply(1 / det)
    def inverse_3x3(self):
        if self.shape != (3, 3):
            raise ValueError("inverse_3x3 require 3x3 matrix")
        det = self.determinant()
        if det == 0:
            raise ValueError("Matrix is singular (determinant =0), no inverse")
        cofactors = []
        for i in range(3):
            hang = []
            for j in range(3):
                minor = Matrix([row[:j] + row[j + 1:]
                                for k, row in enumerate(self.data) if k != i])
                hang.append(((-1) ** (i + j)) * minor.determinant())
            cofactors.append(hang)
        adjugate = Matrix(cofactors).T
        return adjugate.scalar_multiply(1 / det)
    @staticmethod
    def identity(n):
       return Matrix([[1 if i == j else 0 for j in range(n)] for i in range(n)])


def relu_matrix(m):
    return Matrix([max(0, v) for v in row] for row in m.data)

if __name__ == "__main__":
    W = Matrix([[0.2, -0.5, 0.1],
                [0.7, 0.3, 3.0]])
    x = Matrix([[1.0], [2.0], [-0.4]])
    b = Matrix([[0.1], [-0.2]])

    z = W @ x + b
    print ("z = ", z)
    print("relu(z) = ", relu_matrix(z))

