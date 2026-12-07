import sys

import numpy as np

if len(sys.argv) != 3:
    sys.exit("usage: train.py <mnist dir> <weights.txt>")


def load(name, skip):
    return np.fromfile(sys.argv[1] + "/" + name, dtype=np.uint8, offset=skip)


def images(name):
    return (load(name, 16).reshape(-1, 784) >= 128).astype(np.float64)


x, y = images("train-images-idx3-ubyte"), load("train-labels-idx1-ubyte", 8)
tx, ty = images("t10k-images-idx3-ubyte"), load("t10k-labels-idx1-ubyte", 8)

rng = np.random.default_rng(1)
w, b = np.zeros((784, 10)), np.zeros(10)
for epoch in range(30):
    lr = 0.5 / (1 + epoch * 0.3)
    order = rng.permutation(len(x))
    for start in range(0, len(x), 64):
        i = order[start:start + 64]
        z = x[i] @ w + b
        p = np.exp(z - z.max(axis=1, keepdims=True))
        p /= p.sum(axis=1, keepdims=True)
        p[np.arange(len(i)), y[i]] -= 1
        w -= lr * (x[i].T @ p / len(i) + 1e-4 * w)
        b -= lr * p.mean(axis=0)

# every partial sum must fit in a signed 16-bit register, including CMP
bound = 0
for part in np.array_split(np.concatenate([x, tx]), 100):
    partial = np.cumsum(part[:, :, None] * w, axis=1) + b
    bound = max(bound, np.abs(partial).max(), np.abs(b).max())
scale = 15000 / bound
qw = np.rint(w * scale).astype(np.int64)
qb = np.rint(b * scale).astype(np.int64)

accuracy = np.mean((tx.astype(np.int64) @ qw + qb).argmax(axis=1) == ty)
print("scale %.1f, test accuracy (integer weights) %.2f%%" % (scale, accuracy * 100))

np.savetxt(sys.argv[2], np.concatenate([qb, qw.T.ravel()]), fmt="%d")
