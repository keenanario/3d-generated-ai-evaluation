from PIL import Image
im = Image.open('/Users/socslab/.config/browser-harness/tmp/p-37fb1560b789/shot.png').convert('RGB')
w, h = im.size
px = im.load()
colors = [px[x, y] for y in range(0, h, 10) for x in range(0, w, 10)]
uniq = len(set(colors))
center = [px[x, y] for y in range(int(h * 0.35), int(h * 0.7), 5) for x in range(int(w * 0.35), int(w * 0.7), 5)]
orange = sum(1 for r, g, b in center if r > 150 and 60 < g < 160 and b < 80)
dark = sum(1 for r, g, b in center if r < 100 and g < 100 and b < 100)
print('size', w, h, 'unique colors', uniq)
print('center samples', len(center), 'orange-ish', orange, 'dark', dark)
print('corner bg', px[5, 5], px[w - 5, h - 5])
