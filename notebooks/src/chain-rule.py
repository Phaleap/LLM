# %% [markdown]
# # The Chain Rule
#
# You'll backpropagate by hand through a tiny network, then build a mini **autograd**
# engine (a few dozen lines) that does it automatically.

# %% [markdown]
# ## Exercise 1: backprop through one neuron
# `z = w*x + b`, `y = sigmoid(z)`, `L = (y - t)²`. Return `(dL/dw, dL/db)` using the chain rule.

# %%
def sigmoid(z):
    return 1 / (1 + np.exp(-z))

def neuron_grads(x, t, w, b):
    # TODO: forward pass, then multiply local derivatives backward
    raise NotImplementedError

# %% [check]
def _num(x, t, w, b, h=1e-6):
    L = lambda w, b: (sigmoid(w * x + b) - t) ** 2
    return ((L(w + h, b) - L(w - h, b)) / (2 * h), (L(w, b + h) - L(w, b - h)) / (2 * h))
check("matches numerical gradient", lambda: np.allclose(neuron_grads(2.0, 1.0, 0.5, -0.3), _num(2.0, 1.0, 0.5, -0.3), atol=1e-6))

# %% [solution]
def neuron_grads(x, t, w, b):
    z = w * x + b
    y = sigmoid(z)
    dL_dy = 2 * (y - t)
    dL_dz = dL_dy * y * (1 - y)
    return dL_dz * x, dL_dz

# %% [markdown]
# ## Exercise 2: a tiny autograd `Value`
# Each `Value` stores `data`, `grad`, its parents and a `_backward` function. `+` and `*` are
# done for you. Implement `tanh` and the topological-order `backward()`.

# %%
class Value:
    def __init__(self, data, parents=()):
        self.data, self.grad = float(data), 0.0
        self._parents, self._backward = parents, lambda: None

    def __add__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data + other.data, (self, other))
        def _backward():
            self.grad += out.grad          # d(a+b)/da = 1
            other.grad += out.grad
        out._backward = _backward
        return out

    def __mul__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data * other.data, (self, other))
        def _backward():
            self.grad += other.data * out.grad   # d(a*b)/da = b
            other.grad += self.data * out.grad
        out._backward = _backward
        return out

    __radd__, __rmul__ = __add__, __mul__

    def tanh(self):
        # TODO: out = tanh(self); local derivative is 1 - tanh²
        raise NotImplementedError

    def backward(self):
        # TODO: topologically sort the graph, set self.grad = 1, call _backward in reverse order
        raise NotImplementedError

# %% [check]
def _graph():
    x, w, b = Value(0.5), Value(-1.2), Value(0.3)
    y = (x * w + b).tanh()
    L = y * y
    L.backward()
    return x, w, b
check("dL/dw", lambda: abs(_graph()[1].grad - 2 * np.tanh(0.5 * -1.2 + 0.3) * (1 - np.tanh(-0.3) ** 2) * 0.5) < 1e-9)
check("gradient sums over two paths", lambda: (lambda a: ((a * a + a).backward(), a.grad)[1])(Value(3.0)) == 7.0)

# %% [solution]
def _tanh(self):
    t = np.tanh(self.data)
    out = Value(t, (self,))
    def _backward():
        self.grad += (1 - t * t) * out.grad
    out._backward = _backward
    return out

def _backward_all(self):
    order, seen = [], set()
    def visit(v):
        if id(v) not in seen:
            seen.add(id(v))
            for p in v._parents:
                visit(p)
            order.append(v)
    visit(self)
    self.grad = 1.0
    for v in reversed(order):
        v._backward()

Value.tanh, Value.backward = _tanh, _backward_all

# %% [markdown]
# ## Experiment
# You just wrote the core of PyTorch's autograd. Try `(a * b + a).tanh()` with your own numbers and
# verify one gradient numerically.
