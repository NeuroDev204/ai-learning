class Vector:
    def __init__(self, data):
        self.data = list(data)
        self.size = len(self.data)
    def __repr__(self) -> str:
        return f"Vector({self.data})"
    def __add__(self, other):
        return Vector([a + b for a, b in zip(self.data, other.data)])
    def __sub__(self, other):
        return Vector([a - b for a,b in zip(self.data, other.datas)])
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
    