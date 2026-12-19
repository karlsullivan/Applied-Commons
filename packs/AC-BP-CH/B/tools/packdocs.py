#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Pack documents required by AC standard ac-build-pack-docs, shared by AC
packs (each pack carries its own copy, so it stands alone):

- step(): a STEP AP214 model (planar B-rep) of closed polyhedral solids;
- qr_svg(): a QR code (byte mode, level M) as SVG, for the nameplate;
- okh_yml(): an Open Know-How manifest (IoPA OKH v1).

Standard library only; output is deterministic.
"""
import math

# ---- STEP ---------------------------------------------------------------------


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _newell(face):
    n = len(face)
    return _unit((
        sum((face[i][1] - face[(i + 1) % n][1]) * (face[i][2] + face[(i + 1) % n][2]) for i in range(n)),
        sum((face[i][2] - face[(i + 1) % n][2]) * (face[i][0] + face[(i + 1) % n][0]) for i in range(n)),
        sum((face[i][0] - face[(i + 1) % n][0]) * (face[i][1] + face[(i + 1) % n][1]) for i in range(n))))


def step(solids, name, date, author="Applied Commons"):
    """solids: [(label, faces)], each face a list of (x, y, z) in mm, counter-
    clockwise seen from outside the solid; the faces close the solid."""
    ents = []

    def add(text):
        ents.append(text)
        return "#%d" % len(ents)

    def f(v):
        s = "%.4f" % v
        s = s.rstrip("0")
        return s if not s.endswith(".") else s + "0" if s != "-0." else "0."

    def pt(p):
        return add("CARTESIAN_POINT('',(%s,%s,%s))" % tuple(f(c) for c in p))

    def dr(d):
        return add("DIRECTION('',(%s,%s,%s))" % tuple(f(c) for c in d))

    ac = add("APPLICATION_CONTEXT('automotive design')")
    add("APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,%s)" % ac)
    pc = add("PRODUCT_CONTEXT('',%s,'mechanical')" % ac)
    prod = add("PRODUCT('%s','%s','',(%s))" % (name, name, pc))
    add("PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,(%s))" % prod)
    pdf = add("PRODUCT_DEFINITION_FORMATION('','',%s)" % prod)
    pdc = add("PRODUCT_DEFINITION_CONTEXT('part definition',%s,'design')" % ac)
    pd = add("PRODUCT_DEFINITION('design','',%s,%s)" % (pdf, pdc))
    pds = add("PRODUCT_DEFINITION_SHAPE('','',%s)" % pd)
    lu = add("( LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.) )")
    au = add("( NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.) )")
    su = add("( NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT() )")
    um = add("UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-03),%s,'distance_accuracy_value','')" % lu)
    ctx = add("( GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((%s)) "
              "GLOBAL_UNIT_ASSIGNED_CONTEXT((%s,%s,%s)) REPRESENTATION_CONTEXT('','') )" % (um, lu, au, su))
    origin = add("AXIS2_PLACEMENT_3D('',%s,%s,%s)" % (pt((0, 0, 0)), dr((0, 0, 1)), dr((1, 0, 0))))
    breps = []
    for label, faces in solids:
        vid, vref, eref = {}, [], {}
        for face in faces:
            for p in face:
                k = tuple(round(c, 4) for c in p)
                if k not in vid:
                    vid[k] = len(vref)
                    vref.append(add("VERTEX_POINT('',%s)" % pt(k)))
        keys = list(vid)
        afaces = []
        for face in faces:
            idx = [vid[tuple(round(c, 4) for c in p)] for p in face]
            oes = []
            for i in range(len(idx)):
                a, b = idx[i], idx[(i + 1) % len(idx)]
                key = (min(a, b), max(a, b))
                if key not in eref:
                    pa, pb = keys[key[0]], keys[key[1]]
                    d = tuple(pb[c] - pa[c] for c in range(3))
                    ln = math.sqrt(sum(c * c for c in d))
                    line = add("LINE('',%s,%s)" % (pt(pa), add("VECTOR('',%s,%s)" % (dr(_unit(d)), f(ln)))))
                    eref[key] = add("EDGE_CURVE('',%s,%s,%s,.T.)" % (vref[key[0]], vref[key[1]], line))
                oes.append(add("ORIENTED_EDGE('',*,*,%s,%s)" % (eref[key], ".T." if a == key[0] else ".F.")))
            loop = add("EDGE_LOOP('',(%s))" % ",".join(oes))
            bound = add("FACE_OUTER_BOUND('',%s,.T.)" % loop)
            n = _newell(face)
            p0 = keys[idx[0]]
            ref = _unit(tuple(keys[idx[1]][c] - p0[c] for c in range(3)))
            plane = add("PLANE('',%s)" % add("AXIS2_PLACEMENT_3D('',%s,%s,%s)" % (pt(p0), dr(n), dr(ref))))
            afaces.append(add("ADVANCED_FACE('',(%s),%s,.T.)" % (bound, plane)))
        shell = add("CLOSED_SHELL('',(%s))" % ",".join(afaces))
        breps.append(add("MANIFOLD_SOLID_BREP('%s',%s)" % (label.replace("'", ""), shell)))
    rep = add("ADVANCED_BREP_SHAPE_REPRESENTATION('',(%s),%s)" % (",".join([origin] + breps), ctx))
    add("SHAPE_DEFINITION_REPRESENTATION(%s,%s)" % (pds, rep))
    head = ["ISO-10303-21;", "HEADER;",
            "FILE_DESCRIPTION(('%s'),'2;1');" % name,
            "FILE_NAME('%s.step','%sT00:00:00',('%s'),('%s'),'AC packdocs.py','AC packdocs.py','');" % (
                name, date, author, author),
            "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));", "ENDSEC;", "DATA;"]
    body = ["#%d=%s;" % (i + 1, e) for i, e in enumerate(ents)]
    return "\n".join(head + body + ["ENDSEC;", "END-ISO-10303-21;"]) + "\n"


# ---- QR code (ISO/IEC 18004; byte mode, error correction level M) -----------------

_ECC_M = [None, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26]
_BLOCKS_M = [None, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5]


def _raw_modules(ver):
    r = (16 * ver + 128) * ver + 64
    if ver >= 2:
        na = ver // 7 + 2
        r -= (25 * na - 10) * na - 55
        if ver >= 7:
            r -= 36
    return r


def _gf_mul(x, y):
    z = 0
    for i in reversed(range(8)):
        z = (z << 1) ^ ((z >> 7) * 0x11D)
        z ^= ((y >> i) & 1) * x
    return z


def _rs_divisor(degree):
    res = [0] * (degree - 1) + [1]
    root = 1
    for _ in range(degree):
        for j in range(len(res)):
            res[j] = _gf_mul(res[j], root)
            if j + 1 < len(res):
                res[j] ^= res[j + 1]
        root = _gf_mul(root, 2)
    return res


def _rs_remainder(data, div):
    res = [0] * len(div)
    for b in data:
        factor = b ^ res.pop(0)
        res.append(0)
        for i, c in enumerate(div):
            res[i] ^= _gf_mul(c, factor)
    return res


def qr_matrix(text):
    data = text.encode("utf-8")
    for ver in range(1, 11):
        cap = _raw_modules(ver) // 8 - _ECC_M[ver] * _BLOCKS_M[ver]
        cc_bits = 8 if ver < 10 else 16
        if 4 + cc_bits + 8 * len(data) <= cap * 8:
            break
    else:
        raise ValueError("text too long for a version 10 QR code")
    bits = [0, 1, 0, 0] + [(len(data) >> i) & 1 for i in reversed(range(cc_bits))]
    for b in data:
        bits += [(b >> i) & 1 for i in reversed(range(8))]
    bits += [0] * min(4, cap * 8 - len(bits))
    bits += [0] * (-len(bits) % 8)
    words = [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]
    pad = 0xEC
    while len(words) < cap:
        words.append(pad)
        pad ^= 0xEC ^ 0x11
    nb, ecl = _BLOCKS_M[ver], _ECC_M[ver]
    raw = _raw_modules(ver) // 8
    nshort, slen = nb - raw % nb, raw // nb
    div = _rs_divisor(ecl)
    blocks, k = [], 0
    for i in range(nb):
        dat = words[k:k + slen - ecl + (0 if i < nshort else 1)]
        k += len(dat)
        ecc = _rs_remainder(dat, div)
        if i < nshort:
            dat = dat + [0]
        blocks.append(dat + ecc)
    seq = []
    for i in range(len(blocks[0])):
        for j, blk in enumerate(blocks):
            if i != slen - ecl or j >= nshort:
                seq.append(blk[i])

    size = ver * 4 + 17
    mod = [[False] * size for _ in range(size)]
    fun = [[False] * size for _ in range(size)]

    def setf(x, y, dark):
        mod[y][x] = dark
        fun[y][x] = True
    for i in range(size):
        setf(6, i, i % 2 == 0)
        setf(i, 6, i % 2 == 0)
    for cx, cy in ((3, 3), (size - 4, 3), (3, size - 4)):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                x, y = cx + dx, cy + dy
                if 0 <= x < size and 0 <= y < size:
                    setf(x, y, max(abs(dx), abs(dy)) not in (2, 4))
    if ver > 1:
        na = ver // 7 + 2
        stepa = (ver * 8 + na * 3 + 5) // (na * 4 - 4) * 2
        pos = list(reversed([size - 7 - i * stepa for i in range(na - 1)] + [6]))
        last = len(pos) - 1
        for i in range(len(pos)):
            for j in range(len(pos)):
                if (i, j) in ((0, 0), (0, last), (last, 0)):
                    continue
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        setf(pos[i] + dx, pos[j] + dy, max(abs(dx), abs(dy)) != 1)

    def format_bits(mask):
        d = (0 << 3) | mask          # level M = 00
        r = d
        for _ in range(10):
            r = (r << 1) ^ ((r >> 9) * 0x537)
        b = (d << 10 | r) ^ 0x5412
        g = [(b >> i) & 1 == 1 for i in range(15)]
        for i in range(6):
            setf(8, i, g[i])
        setf(8, 7, g[6])
        setf(8, 8, g[7])
        setf(7, 8, g[8])
        for i in range(9, 15):
            setf(14 - i, 8, g[i])
        for i in range(8):
            setf(size - 1 - i, 8, g[i])
        for i in range(8, 15):
            setf(8, size - 15 + i, g[i])
        setf(8, size - 8, True)
    format_bits(0)
    if ver >= 7:
        r = ver
        for _ in range(12):
            r = (r << 1) ^ ((r >> 11) * 0x1F25)
        b = ver << 12 | r
        for i in range(18):
            dark = (b >> i) & 1 == 1
            a, c = size - 11 + i % 3, i // 3
            setf(a, c, dark)
            setf(c, a, dark)

    i, total = 0, len(seq) * 8
    right = size - 1
    while right >= 1:
        if right == 6:
            right = 5
        for vert in range(size):
            for j in range(2):
                x = right - j
                y = size - 1 - vert if ((right + 1) & 2) == 0 else vert
                if not fun[y][x] and i < total:
                    mod[y][x] = (seq[i >> 3] >> (7 - (i & 7))) & 1 == 1
                    i += 1
        right -= 2

    masks = [lambda x, y: (x + y) % 2 == 0, lambda x, y: y % 2 == 0, lambda x, y: x % 3 == 0,
             lambda x, y: (x + y) % 3 == 0, lambda x, y: (x // 3 + y // 2) % 2 == 0,
             lambda x, y: x * y % 2 + x * y % 3 == 0, lambda x, y: (x * y % 2 + x * y % 3) % 2 == 0,
             lambda x, y: ((x + y) % 2 + x * y % 3) % 2 == 0]
    base = [row[:] for row in mod]

    def apply(m):
        for y in range(size):
            for x in range(size):
                mod[y][x] = base[y][x] ^ (not fun[y][x] and masks[m](x, y))
        format_bits(m)

    def penalty():
        p = 0
        for lines in (mod, [list(c) for c in zip(*mod)]):
            for row in lines:
                run = 1
                for a, b in zip(row, row[1:]):
                    run = run + 1 if a == b else 1
                    if run == 5:
                        p += 3
                    elif run > 5:
                        p += 1
                s = "".join("1" if c else "0" for c in row)
                p += 40 * (s.count("10111010000") + s.count("00001011101"))
        for y in range(size - 1):
            for x in range(size - 1):
                if mod[y][x] == mod[y][x + 1] == mod[y + 1][x] == mod[y + 1][x + 1]:
                    p += 3
        dark = sum(map(sum, mod))
        p += 10 * (abs(dark * 20 - size * size * 10) // (size * size))
        return p
    best = None
    for m in range(8):
        apply(m)
        score = penalty()
        if best is None or score < best[0]:
            best = (score, m)
    apply(best[1])
    return mod


def qr_svg_group(text, x, y, module):
    """A <g> drawing the QR code (with its 4-module quiet zone) at x, y."""
    mat = qr_matrix(text)
    n = len(mat)
    full = (n + 8) * module
    d = "".join("M%d %dh1v1h-1z" % (c + 4, r + 4) for r in range(n) for c in range(n) if mat[r][c])
    return ('<g transform="translate(%s %s)"><rect width="%s" height="%s" fill="#fff"/>'
            '<path transform="scale(%s)" d="%s" fill="#000"/></g>' % (x, y, full, full, module, d)), full


# ---- Open Know-How manifest ------------------------------------------------------


def _yaml_scalar(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    return '"%s"' % str(v).replace("\\", "\\\\").replace('"', '\\"')


def _yaml(obj, indent=0):
    pad = "  " * indent
    out = []
    for k, v in obj.items():
        if isinstance(v, dict):
            out.append("%s%s:" % (pad, k))
            out += _yaml(v, indent + 1)
        elif isinstance(v, list):
            out.append("%s%s:" % (pad, k))
            for item in v:
                out.append("%s  - %s" % (pad, _yaml_scalar(item)))
        else:
            out.append("%s%s: %s" % (pad, k, _yaml_scalar(v)))
    return out


def okh_yml(fields):
    """fields: an ordered dict of OKH v1 keys (okhv first)."""
    return "# Open Know-How manifest (IoPA OKH v1), generated by tools/build.py\n" + "\n".join(_yaml(fields)) + "\n"
