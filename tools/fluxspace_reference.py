"""Espelho bit a bit de std/fluxspace.assis (FS 0.5) e gerador da tabela de seno.

Rodar `python3 tools/fluxspace_reference.py --gerar` reescreve std/fluxspace_tabela.assis.
Toda conta é inteira: Python e AssisScript dão exatamente o mesmo resultado.
"""
import math
import sys
from pathlib import Path

Q16 = 65536
Q24 = 1 << 24
Q30 = 1 << 30
QUARTER = 90 * Q16          # 90 graus em Q16
TURN = 360 * Q16
STEPS = 1024                # intervalos da tabela num quarto de volta
SPAN = STEPS * QUARTER      # posição contínua dentro de um quarto
LIMIT = 1 << 30             # |entrada da matriz| Q24 (escala composta <= 64)
MOVE = 1 << 31              # |translação| Q16 (32768 unidades)


def table():
    return [round(math.sin(math.pi / 2 * i / STEPS) * Q30) for i in range(STEPS + 1)]


TABLE = table()


def shift(value, bits):
    """Arredonda value / 2**bits (metade para cima)."""
    return (value + (1 << (bits - 1))) >> bits


def div_round(n, d):
    """n / d arredondado (metade para cima), d > 0, sem dobrar n (não estoura 64 bits)."""
    q, r = divmod(n, d)
    return q + 1 if 2 * r >= d else q


def quarter(u):
    i, f = divmod(u, QUARTER)
    if i >= STEPS:
        return TABLE[STEPS]
    return TABLE[i] + ((TABLE[i + 1] - TABLE[i]) * f + QUARTER // 2) // QUARTER


def sin_deg(angle):
    a = angle % TURN
    q, r = divmod(a, QUARTER)
    t = r * STEPS
    if q == 0:
        return quarter(t)
    if q == 1:
        return quarter(SPAN - t)
    if q == 2:
        return -quarter(t)
    return -quarter(SPAN - t)


def cos_deg(angle):
    return sin_deg(angle + QUARTER)


def clamp(v, limit):
    return max(-limit, min(limit, v))


def mul3(a, b):
    """a*b de matrizes 3x3 em Q30 (linhas)."""
    return [shift(sum(a[r * 3 + k] * b[k * 3 + c] for k in range(3)), 30) for r in range(3) for c in range(3)]


def build(x, y, z, rx, ry, rz, sx, sy, sz):
    """Matriz Q24 (3x3, por linhas) + translação Q16: p' = Rx*Ry*Rz*S*p + t."""
    cx, sx_ = cos_deg(rx), sin_deg(rx)
    cy, sy_ = cos_deg(ry), sin_deg(ry)
    cz, sz_ = cos_deg(rz), sin_deg(rz)
    mx = [Q30, 0, 0, 0, cx, -sx_, 0, sx_, cx]
    my = [cy, 0, sy_, 0, Q30, 0, -sy_, 0, cy]
    mz = [cz, -sz_, 0, sz_, cz, 0, 0, 0, Q30]
    r = mul3(mul3(mx, my), mz)
    scale = [sx, sy, sz]
    m = [clamp(shift(r[i] * scale[i % 3], 22), LIMIT) for i in range(9)]
    return m + [clamp(x, MOVE), clamp(y, MOVE), clamp(z, MOVE)]


def compose(parent, child):
    p, c = parent, child
    m = [clamp(shift(sum(p[r * 3 + k] * c[k * 3 + col] for k in range(3)), 24), LIMIT) for r in range(3) for col in range(3)]
    t = [clamp(p[9 + r] + shift(sum(p[r * 3 + k] * c[9 + k] for k in range(3)), 24), MOVE) for r in range(3)]
    return m + t


def apply(m, point):
    point = [clamp(v, MOVE) for v in point]
    return [clamp(m[9 + r] + shift(sum(m[r * 3 + k] * point[k] for k in range(3)), 24), MOVE) for r in range(3)]


def project(point, focal, cx, cy, near):
    """Câmera olhando para -z. Devolve (visível, x, y, profundidade) em Q16."""
    x, y, z = (clamp(v, MOVE) for v in point)
    depth = -z
    if near <= 0 or depth < near or focal <= 0 or focal > MOVE:
        return (0, 0, 0, depth)
    return (1, cx + div_round(focal * x, depth), cy - div_round(focal * y, depth), depth)


def generate():
    lines = ['namespace fluxspace_tabela;',
             '// GERADO por tools/fluxspace_reference.py --gerar. Não edite à mão.',
             '',
             f'/// sen(90° * i / {STEPS}) em Q30 para i = 0..{STEPS}, 4 bytes little-endian cada.',
             'public fn seno():borrow(static) slice<byte>{',
             '    return']
    data = b''.join(v.to_bytes(4, 'little') for v in TABLE)
    for i in range(0, len(data), 64):
        lines.append('        b"' + ''.join(f'\\x{b:02x}' for b in data[i:i + 64]) + '"')
    lines[-1] += ';'
    lines.append('}')
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    target = Path(__file__).resolve().parent.parent / 'std' / 'fluxspace_tabela.assis'
    if '--gerar' in sys.argv:
        target.write_text(generate())
    elif target.read_text() != generate():
        sys.exit('std/fluxspace_tabela.assis não bate com o gerador')
