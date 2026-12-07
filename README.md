# MNIST on MICRO-1

Handwritten digit recognition (MNIST) with a linear classifier, written in the machine language of MICRO-1, a tiny microprogram-controlled computer for educational purposes. The model is trained on a PC, and only inference runs on MICRO-1.

## Requirements

- Python 3 with NumPy

## Usage

```sh
make                # download MNIST, train, and build mnist.b
make run IMAGE=5    # run test image 5 (0 to 9999) on m1sim
```

## How it works

Each pixel becomes 1 if it is 128 or more, and 0 otherwise. The answer is the digit with the highest score.

```
score[k] = bias[k] + sum of weight[k][i] over the black pixels i
```

Since every input is 0 or 1, no multiplication is needed. The program:

1. prints the image,
2. makes a list of the black pixels,
3. adds up the weights of the listed pixels for each of the 10 digits and picks the largest score,
4. prints the digit.

The weights are integers. They are scaled so that every intermediate sum stays within ±15000 for all training and test images.

## Memory map

| Address (hex) | Contents |
|---|---|
| `0200`- | Program and variables |
| `0800`-`0B0F` | Image (784 words) |
| `0C00`- | List of black pixels (built at run time) |
| `0F00`-`0F09` | Biases (10 words) |
| `1000`-`2E9F` | Weights (784 words x 10) |

## Results

- Accuracy on the 10,000 test images is 91.87% (calculated on a PC with the integer weights).
- For the first 100 test images, the output of `m1sim` matched the PC calculation in every case (98 correct).
- Image 0 takes 142,697 steps.

## Files

| File | Contents |
|---|---|
| `train.py` | Trains the model and writes `weights.txt` |
| `gen.py` | Generates `mnist` from the weights and a test image |
| `Makefile` | Downloads MNIST, builds and runs the program |

## License

MIT
