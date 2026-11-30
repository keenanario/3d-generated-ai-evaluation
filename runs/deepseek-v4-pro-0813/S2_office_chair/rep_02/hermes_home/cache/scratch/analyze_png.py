import zlib, struct, sys
from collections import Counter

def read_png(path):
    data = open(path, 'rb').read()
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    pos = 8
    width = height = None
    idat = b''
    bit_depth = color_type = None
    while pos < len(data):
        length = struct.unpack('>I', data[pos:pos+4])[0]
        ctype = data[pos+4:pos+8]
        chunk = data[pos+8:pos+8+length]
        if ctype == b'IHDR':
            width, height, bit_depth, color_type = struct.unpack('>IIBB', chunk[:10])
        elif ctype == b'IDAT':
            idat += chunk
        pos += 12 + length
    raw = zlib.decompress(idat)
    bpp = {2: 3, 6: 4}[color_type]
    stride = width * bpp
    rows = []
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]; p += 1
        line = bytearray(raw[p:p+stride]); p += stride
        if filt == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i-bpp]) & 255
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif filt == 3:
            for i in range(stride):
                a = line[i-bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif filt == 4:
            for i in range(stride):
                a = line[i-bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i-bpp] if i >= bpp else 0
                x = a + b - c
                pa = abs(x-a); pb = abs(x-b); pc = abs(x-c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        rows.append(bytes(line))
        prev = line
    return width, height, rows

path = sys.argv[1]
w, h, rows = read_png(path)
print("image size:", w, "x", h)
counter = Counter()
for y in range(0, h, 8):
    row = rows[y]
    for x in range(0, w, 8):
        idx = x * 3
        counter[(row[idx], row[idx+1], row[idx+2])] += 1
print("distinct sampled colors:", len(counter))
print("top colors:", counter.most_common(6))
nonbg = 0
tot = 0
for y in range(h//4, 3*h//4, 3):
    row = rows[y]
    for x in range(w//4, 3*w//4, 3):
        idx = x*3
        r, g, b = row[idx], row[idx+1], row[idx+2]
        tot += 1
        if (abs(r-g) > 6 or abs(g-b) > 6 or r < 200):
            nonbg += 1
print(f"center-area non-background pixels: {nonbg}/{tot}")