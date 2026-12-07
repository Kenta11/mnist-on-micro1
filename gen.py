import sys

if len(sys.argv) != 5:
    sys.exit("usage: gen.py <weights.txt> <mnist dir> <test image index> <out>")
weights = [int(v) for v in open(sys.argv[1]).read().split()]
index = int(sys.argv[3])
with open(sys.argv[2] + "/t10k-images-idx3-ubyte", "rb") as f:
    f.seek(16 + index * 784)
    image = [1 if p >= 128 else 0 for p in f.read(784)]

CODE = '''
        L    1, IMGP
        LC   2, 28
ROW:    LC   3, 28
COL:    LX   0, (1)
        CMP  0, 0
        BZ   DOT
        LC   0, 35
        B    PUT
DOT:    LC   0, 46
PUT:    WIO  LPT
        LEA  1, 1(1)
        SUB  3, 1
        BNZ  COL
        LC   0, 10
        WIO  LPT
        SUB  2, 1
        BNZ  ROW

        L    1, IMGP
        L    2, LISTP
        LC   3, 0
BUILD:  LX   0, (1)
        CMP  0, 0
        BZ   SKIP
        STX  3, (2)
        LEA  2, 1(2)
SKIP:   LEA  1, 1(1)
        LEA  3, 1(3)
        L    0, NPIX
        CMP  0, (3)
        BNZ  BUILD
        L    0, END
        STX  0, (2)

        L    2, WP
CLASS:  L    1, LISTP
        L    3, BIASP
        LX   0, (3)
SUM:    LX   3, (1)
        CMP  3, 0
        BM   DONE
        ADD  3, (2)
        LX   3, (3)
        ADD  0, (3)
        LEA  1, 1(1)
        B    SUM
DONE:   L    3, BEST
        CMP  0, (3)
        BNP  NEXT
        ST   0, BEST
        L    0, K
        ST   0, DIGIT
NEXT:   L    3, BIASP
        LEA  3, 1(3)
        ST   3, BIASP
        L    3, NPIX
        ADD  2, (3)
        L    0, K
        ADD  0, 1
        ST   0, K
        CMP  0, 10
        BNZ  CLASS

        LA   1, MSG
PRINT:  LX   0, (1)
        CMP  0, 0
        BZ   NUM
        WIO  LPT
        LEA  1, 1(1)
        B    PRINT
NUM:    L    0, DIGIT
        ADD  0, 48
        WIO  LPT
        LC   0, 10
        WIO  LPT
        HLT

IMGP:   DC   X"0800
LISTP:  DC   X"0C00
WP:     DC   X"1000
BIASP:  DC   X"0F00
NPIX:   DC   X"0310
END:    DC   X"FFFF
BEST:   DC   X"C000
DIGIT:  DC   X"0000
K:      DC   X"0000
MSG:    DC   X"0064
        DC   X"0069
        DC   X"0067
        DC   X"0069
        DC   X"0074
        DC   X"003D
        DC   X"0000
'''

def words(values):
    return ''.join('        DC   X"%04X\n' % (v & 0xFFFF) for v in values)

out = "TITLE MNIST\n        ORG  0200" + CODE
out += "        ORG  0800\n" + words(image)
out += "        ORG  0F00\n" + words(weights[:10])
out += "        ORG  1000\n" + words(weights[10:])
out += "END\n"
open(sys.argv[4], "w", newline="\r\n").write(out)
