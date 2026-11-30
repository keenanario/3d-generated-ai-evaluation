import struct, sys, zlib

path = sys.argv[1]
data = open(path, 'rb').read()

# Parse PNG: signature, then chunks.
assert data[:8] == b'\x89PNG\r\n\x1a\n', 'not a png'
pos = 8
ihdr = None
idat = b''
while pos < len(data):
    length = struct.unpack('>I', data[pos:pos+4])[0]
    ctype = data[pos+4:pos+8]
    body = data[pos+8:pos+8+length]
    if ctype == b'IHDR':
        ihdr = body
    elif ctype == b'IDAT':
        idat += body
    elif ctype == b'IEND':
        break
    pos += 12 + length

w, h, bitdepth, colortype = struct.unpack('>IIBB', ihdr[:10])
channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[colortype]
print(f'dim {w}x{h} bitdepth={bitdepth} colortype={colortype} channels={channels}')
assert bitdepth == 8, 'only 8-bit supported'
assert colortype in (2, 6), 'only RGB/RGBA supported'

raw = zlib.decompress(idat)
stride = w * channels
bpp = channels
prev = bytearray(stride)
out = bytearray()
i = 0
rowlen = stride
for y in range(h):
    ft = raw[i]
    i += 1
    row = bytearray(raw[i:i+rowlen])
    i += rowlen
    if ft == 1:  # Sub
        for x in range(bpp, rowlen):
            row[x] = (row[x] + row[x-bpp]) & 0xFF
    elif ft == 2:  # Up
        for x in range(rowlen):
            row[x] = (row[x] + prev[x]) & 0xFF
    elif ft == 3:  # Average
        for x in range(rowlen):
            a = row[x-bpp] if x >= bpp else 0
            b = prev[x]
            row[x] = (row[x] + ((a + b) >> 1)) & 0xFF
    elif ft == 4:  # Paeth
        for x in range(rowlen):
            a = row[x-bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x-bpp] if x >= bpp else 0
            p = a + b - c
            pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
            row[x] = (row[x] + pr) & 0xFF
    out += row
    prev = row

# Sample the center region, counting non-background pixels.
nonbg = 0
total = 0
orange = 0
dark = 0
x0, x1 = int(w*0.20), int(w*0.80)
y0, y1 = int(h*0.10), int(h*0.90)
for y in range(y0, y1, 2):
    rowbase = y * stride
    for x in range(x0, x1, 2):
        o = rowbase + x * channels
        r, g, b = out[o], out[o+1], out[o+2]
        total += 1
        if abs(r-243) > 18 or abs(g-244) > 18 or abs(b-246) > 18:
            nonbg += 1
        if r > 180 and 60 < g < 150 and b < 70:
            orange += 1
        if r < 70 and g < 70 and b < 90:
            dark += 1
print(f'sampled={total} nonBackground={nonbg} orangeish={orange} darkish={dark}')