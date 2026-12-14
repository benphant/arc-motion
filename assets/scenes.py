from studio import *
import studio as s


def ridge(y, amp, freq, off, c, seed=5, tree=0):
    R = Random(seed)
    ps = []
    for x in range(-1000, 1002, 5):
        q = (x + off) / freq + seed * 23
        a = y - amp * (
            sin(q)
            + 0.47 * cos(2.6 * q)
            + 0.29 * sin(4.7 * q)
            + 0.16 * sin(9.2 * q)
            + 0.085 * cos(23 * q)
            + 0.053 * sin(q * 49)
        )
        ps.append((x, a))
    poly(ps + [(1000, 620), (-1000, 620)], c)
    if tree:
        pts = []
        for x, h in ps:
            v = R.uniform(0.15, 1.5) * tree
            pts.extend([(x - 6, h + 8), (x, h - v), (x + 6, h + 8)])
        poly(pts + [(1010, 620), (-1010, 620)], c)


def mountains(u, mode=0, y=0, amp=1):
    cols = [
        ["f7c282", "db8560", "ae5651", "6c3f4b", "322e42"],
        ["9ccac1", "61a4a0", "317c7f", "1b505d", "0c353f"],
        ["ae7383", "795575", "544363", "362e4c", "1d2038"],
        ["c8dee1", "8fb3c2", "5d849c", "345971", "1b3549"],
    ][mode]
    for j, colr in enumerate(cols):
        level = y + 33 + j * 54
        ridge(
            level,
            amp * (72 + j * 7),
            250 - j * 13,
            u * (28 + 24 * j),
            vert(level - 112, level + 118, colr, cols[max(0, j - 2)]),
            10 + j,
            0 if j < 2 else 3 * j,
        )


def pine(x, y, h, c):
    with local(x, y, 0, h / 100):
        poly(
            [
                (0, -102),
                (6, -74),
                (3, -75),
                (12, -57),
                (6, -59),
                (17, -38),
                (9, -41),
                (21, -20),
                (12, -24),
                (25, -3),
                (2, -10),
                (2, 6),
                (-2, 6),
                (-2, -10),
                (-24, -4),
                (-13, -24),
                (-22, -19),
                (-10, -43),
                (-15, -40),
                (-7, -61),
                (-12, -58),
                (-4, -79),
                (-6, -77),
            ],
            c,
        )


def forest(u, y, n, c, h, sign=1):
    R = Random(46)
    for i in range(n):
        x = (R.random() * 2350 + u * sign * 228) % 2350 - 1175
        pine(
            x,
            y - 0.000156 * x * x + 23 * sin(x * 0.012) + R.uniform(-20, 20),
            R.uniform(0.42, 1.45) * h,
            c,
        )


def wall(u):
    sky("60283b", "ed7246", "ffd796", (-566 + u * 66, -182 - 91 * u, 108))
    clouds(u, 16)
    mountains(u, 0, -34)
    # The parapet follows the same crest as the neighbouring landscapes.
    for layer in [0, 1]:
        k = 0.000153
        shift = u * 172
        if layer == 0:
            band(9, 110, "713437")
            band(9, 8, ivory)
            for i in range(-18, 19):
                x = 69 * i - shift
                with local(x, arc(x) - 13, degrees(atan(x * 2 * k))):
                    rect(-21, -10, 42, 36, "8d483e")
                    rect(-23, -12, 46, 4, "ffe498")
            band(38, 96, vert(32, 240, "ea985b", "89413a"))
            for i in range(-21, 22):
                x = i * 63 - shift
                line(x, arc(x) + 38, x * 1.03, arc(x) + 114, "693239", 1.6)
            for j in range(4):
                band(40 + 18 * j, 2, "9c4d3a")
        else:
            band(90, 680, vert(118, 505, "ad5c44", "673136", "321f32"))
            R = Random(17)
            for j in range(17):
                y = 92 + j * 27
                band(y, 2, "512637")
                for i in range(-13, 14):
                    x = i * 95 - shift + (j % 2) * 45
                    with local(x, arc(x) + y, degrees(atan(2 * k * x))):
                        rect(
                            0,
                            1,
                            92,
                            25,
                            fade(
                                R.choice(["ffb074", "1e2030", "55213b"]),
                                R.uniform(0.04, 0.26),
                            ),
                        )
                        line(0, 0, 0, 26, "381e2f", 1.5)
                        line(2, 2, 88, 2, "4aed9964", 1)
            for i in range(-12, 13):
                x = 100 * i - shift
                with local(x, arc(x) + 89, degrees(atan(2 * k * x))):
                    rect(-34, -54, 68, 60, vert(-55, 7, "b56549", "84393b"))
                    rect(-38, -58, 76, 8, "ea9656")
                    rect(-38, -59, 76, 2, ivory)
                    rect(-27, -43, 54, 2, "824034")
                    rect(-16, -33, 32, 27, "e89350")
                    rect(-11, -31, 27, 26, "402130")
                    line(-36, -5, 36, -5, "f6b366", 3)
            band(92, 11, "4d2431")
            band(104, 3, "efa75b")
    # Tower in three-quarter projection
    x = 595 - 172 * u
    with local(x, arc(x) + 38, 0, 1.03):
        poly(
            [(-141, 540), (-114, -138), (79, -138), (124, 540)],
            vert(-134, 220, "ed945c", "773134"),
        )
        poly([(79, -138), (154, -111), (196, 540), (124, 540)], "562638")
        with clip([(-141, 540), (-114, -138), (79, -138), (124, 540)]):
            for j in range(42):
                y = j * 17 - 140
                line(-150, y, 114, y, "8cab4e3c", 1.5)
                for k in range(-4, 4):
                    line(
                        k * 42 + 20 * (j % 2),
                        y,
                        k * 42 + 20 * (j % 2),
                        y + 17,
                        "71954338",
                        1,
                    )
        for i in range(3):
            x0 = -77 + 60 * i
            poly(
                [
                    (x0 - 14, -22),
                    (x0 - 14, -98),
                    (x0, -128, x0 + 14, -98),
                    (x0 + 14, -22),
                ],
                "422335",
            )
            line(x0 + 14, -95, x0 + 14, -23, "fed486", 2)
        for i in range(2):
            rect(96 + 32 * i, -87 + 13 * i, 17, 63, "291c2c")
        rect(-126, -159, 211, 22, "73363a")
        rect(-132, -163, 222, 6, ivory)
        for i in range(6):
            rect(i * 37 - 128, -191, 26, 31, "ba6243")
            rect(i * 37 - 130, -192, 30, 5, "ffdc85")
        poly([(85, -160), (160, -136), (160, -110), (85, -137)], "392033")
        rect(-69, -218, 126, 55, "643135")
        for i in range(7):
            rect(-65 + i * 19, -210, 12, 36, "fcad52")
        poly(
            [
                (-144, -211),
                (-83, -201, -52, -241, -43, -250),
                (21, -250),
                (46, -229, 74, -208, 125, -213),
                (85, -197, -111, -197, -144, -211),
            ],
            "301f2a",
        )
        curve(
            [
                (-144, -214),
                (-83, -205, -52, -244, -43, -252),
                (21, -252),
                (46, -230, 74, -209, 125, -215),
            ],
            gold,
            4,
        )
        for i in range(5):
            dot(-57 + i * 23, -251, 4, gold)
        line(-41, -250, -41, -314, "411f27", 4)
        poly(
            [
                (-39, -312),
                (-12, -320 + sin(10 * u) * 10, 11, -293, 62, -307 + sin(13 * u) * 11),
                (24, -284, 3, -291, -39, -278),
            ],
            "cf2517",
        )
    forest(u, 548, 94, "311f2c", 116)
    forest(u, 642, 74, "1e1926", 160)
    flock(u, -770, -263, 1480, 7, 1.55)
    specks(u, 85)


def terraces(u, night=False):
    sky("184857", "a8cbb6", "fff1b6", (562 - 65 * u, -160 - 96 * u, 105))
    mountains(u, 1, -44, 1.23)
    clouds(u, 13)
    R = Random(24)
    for j in range(17):
        y = j * 34

        def edge(x):
            X = x + u * (91 + 15 * j)
            return (
                arc(x)
                + y
                + j
                * (1.8 * sin(0.0065 * X + j * 0.21) + 1.26 * sin(X * 0.012 - 0.21 * j))
                + 4 * sin(0.019 * X)
            )

        ls = [(x, edge(x)) for x in range(-984, 985, 8)]
        poly(
            ls + [(984, 650), (-984, 650)],
            horiz(-1000, 1000, "134955", "397d77", "9db775", "f6d875", "528c76"),
        )
        for z in range(49):
            x = R.uniform(-950, 950)
            line(
                x,
                edge(x) + R.uniform(8, 28),
                x + R.uniform(5, 48),
                edge(x) + 18,
                fade("fff0ab", 0.14 + 0.13 * sin(z + 7 * u)),
                1.35,
            )
        for offset, w, c in [
            (4, 17, "153f36"),
            (1, 12, "5b852c"),
            (-3, 6, "c6b936"),
            (-6, 2, "ffe591"),
        ]:
            curve([(x, v + offset) for x, v in ls], c, w)
        blades = []
        for z in range(200):
            x = R.uniform(-980, 980)
            y0 = edge(x) - 3
            blades.extend(
                [(x, y0), (x + 6 * sin(x * 0.015 + 8 * u), y0 - R.uniform(2, 10))]
            )
        lines(blades, "d5ca41", 1.5)
        x = 505 + 60 * sin(j * 2 + u * 6)
        if j % 3 == 0:
            sparkle(x, edge(x) + 21, 7 + 5 * sin(j + u * 8))
    flock(u, -420, -160, 1450, 6, 1.3)
    forest(u, 650, 58, "112e2e", 135)
    specks(u, 44)


def dome(u, final=False):
    sky(
        "10162f", "823949", "ffa54f", (540 - 180 * u, -115 - 140 * u, 136)
    ) if final else sky("063657", "408fa3", "ffe09d", (-590, -216, 90))
    clouds(u, 20)
    mountains(u, 2 if final else 3, 160)
    if final:
        for i in range(4):
            x = (-700, 620, -425, 860)[i]
            y = (-231, -232, -186, -110)[i]
            firework(x, y, (u * 2.2 - 0.44 * i) % 2.0, 150 + i * 25)
    with local(0, 32, 0, (0.86 + 0.16 * u) if final else 1.1 + 0.24 * u):
        for j in (0, 1, 2):
            w = 366 + 143 * j
            y = j * 124 + 83
            rect(
                -w * 0.8,
                y,
                w * 1.6,
                350 if j == 2 else 60,
                vert(y, y + 200, "220f20", "a5231e", "611b24"),
            )
            for i in range(-13, 14):
                x = sin(i * 0.108) * w * 0.79
                rect(
                    x,
                    y,
                    w * 0.032,
                    257 if j == 2 else 63,
                    horiz(x, x + w * 0.032, "601827", "f45a27", "9c1a13", "351522"),
                )
                if final and j == 2:
                    rect(
                        x + w * 0.033,
                        y + 62,
                        w * 0.024,
                        109,
                        fade("ffad40", 0.52 + 0.41 * sin(i * 1.3 + u * 7)),
                    )
                    for q in range(4):
                        rect(x + w * 0.033, y + 77 + q * 21, w * 0.024, 3, "751415")
                    rect(x + w * 0.044, y + 62, 2, 107, "671717")
                if final and j == 2 and i % 4 == 0:
                    with local(x, y + 83, 10 * sin(i + 8 * u), 0.28):
                        lantern(u)
            for i, (h, c) in enumerate(
                [
                    (54, "142135"),
                    (46, gold),
                    (43, "16827c"),
                    (37, "043443"),
                    (11, "297e8b"),
                    (6, "fbb951"),
                ]
            ):
                rect(-w * 0.86, y, 1.72 * w, h, c)
            for i in range(-22, 23):
                x = i * w * 0.038
                poly(
                    [(x, y + 13), (x + 9, y + 25), (x, y + 35), (x - 9, y + 25)],
                    gold,
                    1.45,
                )
                dot(x, y + 24, 3, "ff6934")
            H = 74 if j else 110
            a = w * 0.32 if not j else (w - 143) * 0.97
            ps = [
                (-w, y - 17),
                (-0.58 * w, y - 21, -a, y - H * 0.66, -a * 0.79, y - H),
                (0.79 * a, y - H),
                (a, y - H * 0.66, w * 0.58, y - 21, w, y - 17),
                (0.97 * w, y + 8, -0.97 * w, y + 8, -w, y - 17),
            ]
            poly(ps, vert(y - H, y, "042437", "14628e", "02233b"))
            with clip(ps):
                for i in range(-58, 59):
                    x = i * w / 58
                    curve(
                        [(x * a / w * 0.7, y - H), (x * 0.62, y - 28, x, y - 4)],
                        "61bad3",
                        2.4,
                    )
                    curve(
                        [
                            (x * a / w * 0.7 + 2.6, y - H),
                            (x * 0.62 + 3, y - 28, x + 4, y - 4),
                        ],
                        "082942",
                        2.6,
                    )
                for i in range(10):
                    yy = y - i * 10
                    curve([(-w, yy - 28), (0, yy + 9, w, yy - 28)], "b5002a43", 1.4)
                ray(-w * 0.8 + u * w * 1.6, y - 40, w * 0.37, "ffcc6e", 0.51)
            curve(ps[:4], gold, 3)
            curve(
                [(-w, y - 17), (-0.97 * w, y + 8, 0.97 * w, y + 8, w, y - 17)],
                ivory,
                3.6,
            )
            for i in range(-53, 54):
                x = i * w / 53
                dot(x, y + 1 - 16 * (x / w) ** 4, 2.6, gold)
        for i in range(5):
            rect(
                -100 + i * 15,
                -32 - 6 * i,
                200 - i * 30,
                6,
                horiz(-100, 98, "8b3615", gold, ivory, bronze),
            )
        oval(0, -78, 21, 30, radial(-6, -92, 34, ivory, gold, "bc5020"))
        line(0, -112, 0, -141, gold, 5)
        dot(0, -130, 7, ivory)
        sparkle(-9, -95, 16 * (1 + 0.65 * sin(9 * u)))
    if final:
        for j in range(17):
            a = (j * 0.379 + u * 0.92) % 1
            with local(
                (-1) ** j * (395 + (j * 119) % 537 + sin(u * 6 + j) * 64),
                672 - a * 1240,
                7 * sin(j + u * 6),
                0.16 + (j % 4) * 0.11,
            ):
                lantern(u, True)
    else:
        flock(u, -650, -329, 1390, 5, 1.15)
    specks(u, 139, ivory, 82, 540)


def firework(x, y, t, r):
    if t > 1:
        return
    R = Random(7)
    for j in range(65):
        a = 2 * pi * j / 65
        l = r * R.uniform(0.61, 1.05)

        def pos(f):
            return (
                x + cos(a) * l * (1 - (1 - f) ** 3),
                y + sin(a) * l * (1 - (1 - f) ** 3) + 54 * f * f,
            )

        curve(
            [pos(max(t - 0.13, 0)), pos(max(t - 0.05, 0)), pos(t)],
            fade("ffc15e", 0.75 * (1 - t)),
            1.55,
        )
        dot(*pos(t), 1.8, fade(ivory, 1 - t))
        if j % 8 == 0:
            ray(*pos(t), 15, gold, 0.9 * (1 - t))
    ray(x, y, 2 * r, "ff7430", 0.28 * (1 - t))


def lantern(u, small=False):
    ray(0, 0, 179, "ff6920", 0.55)
    poly(
        [
            (-48, -73),
            (48, -73),
            (91, -51, 91, 46, 43, 75),
            (-43, 75),
            (-91, 46, -91, -51, -48, -73),
        ],
        radial(-12, 4, 99, "ffde67", "ff5816", "9e0a1c"),
    )
    for i in range(-3, 4):
        curve([(i * 14, -72), (i * 31, 0, i * 14, 72)], "a63516", 1.8)
    rect(-47, -80, 94, 12, gold)
    rect(-46, 72, 92, 12, gold)
    for i in range(-3, 4):
        curve([(i * 3, 84), (i * 5, 120, i * 5 + sin(9 * u) * 22, 141)], "ed7021", 3)


# Village, palace, wind and rain bridge
def eave(w, y, h, tiles=46, c="152834", rim="ecb065", slope=0.67):
    a = w * slope
    edge = [
        (-w, y - 22),
        (-w * 0.79, y - 4, -a * 0.97, y - h + 18, -a, y - h),
        (a, y - h),
        (a * 0.97, y - h + 18, w * 0.79, y - 4, w, y - 22),
    ]
    lower = [(-w, y - 22), (-w * 0.83, y + 10, w * 0.83, y + 10, w, y - 22)]
    shape = edge + [(w * 0.83, y + 10, -w * 0.83, y + 10, -w, y - 22)]
    poly(shape, vert(y - h, y, c, "364555", c))
    with clip(shape):
        for j in range(-tiles, tiles + 1):
            x = j * w / tiles
            curve([(x * slope, y - h), (x * slope, y - h * 0.55, x, y)], rim, 1.1)
        for j in range(max(1, int(h / 13))):
            curve(
                [(-w, y - 24 - 12 * j), (0, y + 8 - 12 * j, w, y - 24 - 12 * j)],
                "97132330",
                2,
            )
    curve(edge, rim, 2.5)
    curve(lower, rim, 2.3)
    for d in (-1, 1):
        curve(
            [(d * a, y - h), (d * (a + 13), y - h - 2, d * (a + 16), y - h - 13)],
            rim,
            3,
        )


def house(x, y, z, u, seed, night=True):
    with local(x, y, 0, z):
        R = Random(seed)
        for i in range(-3, 4):
            rect(i * 33, 0, 7, 179, "251827")
        rect(-102, -17, 212, 131, vert(-13, 110, "181824", "703831", "211929"))
        for j in range(-5, 6):
            glow = R.random()
            rect(
                j * 18 - 6,
                13,
                13,
                46,
                vert(
                    8,
                    61,
                    "76251d",
                    fade(
                        "ffb337",
                        max(
                            0.04,
                            0.64
                            + glow * 0.9
                            - abs(j) * 0.09
                            + 0.45 * sin(4 * u + seed),
                        )
                        if night
                        else 0.22,
                    ),
                ),
            )
            rect(j * 18 - 6, 25, 13, 2, "2a171e")
            line(j * 18 - 1, 12, j * 18 - 1, 60, "39212b", 1.5)
        for j in range(-3, 4):
            rect(j * 34 - 2, -4, 5, 113, "ac542a")
        for j in range(-12, 13):
            rect(j * 9, 56, 2, 24, "c57941")
        for j in [56, 78, 108]:
            rect(-110, j, 222, 4, "c28559")
        eave(151, 0, 65, 21, "151627", "b67d57", 0.56)
        if night:
            for i in (-1, 1):
                with local(i * 101, 24, 9 * sin(i + u * 8), 0.125):
                    lantern(u)
                ray(i * 101, 20, 59, "ff7129", 0.36)
        if seed % 3 == 0:
            for j in range(3):
                curve(
                    [
                        (-67, -66),
                        (
                            -82 + 34 * sin(u * 6),
                            -99,
                            -18 + u * 63,
                            -135,
                            -85 + u * 38,
                            -184 - j * 17,
                        ),
                    ],
                    fade("fff6d9", 0.12 - j * 0.03),
                    7 + j * 5,
                )


def village(u, end=False):
    sky(
        "050e25", "213363", "ec7c53", (587 - 94 * u, -160 - 174 * u, 95)
    ) if end else sky("114254", "85beb0", "ffebca", None)
    mountains(u, 2 if end else 1, -17, 0.92)
    clouds(u, 7)
    if end:
        specks(u, 135, ivory, 28, 11)
        for j in range(4):
            firework(
                [-640, 674, -356, 310][j],
                [-220, -152, -280, -260][j],
                (u * 1.87 - 0.42 * j) % 2,
                155 if j % 2 else 220,
            )
    for j in range(3):
        w = [166, 258, 404][j]
        v = u * (42 + 92 * j)
        for i in range(-8, 9):
            x = i * w + (-1) ** j * w * 0.33 - v
            if abs(x) > 1000 + w:
                continue
            y = arc(x) + 50 + [0, 91, 235][j] + 22 * sin(i * 67 + j * 345)
            pine(x + w * 0.4, y + 33, w * 0.76, "142734" if end else "1a4e48")
            house(x, y, w / 213, u, i + j * 123, end)
    if end:
        water(u, 425, "0d1933", "ff9445", True)
        for j in range(25):
            x = (-1) ** j * (462 + ((j * 221) % 600) + 38 * sin(j + 6 * u))
            h = 650 - 1230 * ((j * 0.381 + u * 0.83) % 1)
            with local(x, h, 11 * sin(j + u * 6), 0.12 + 0.07 * (j % 6)):
                lantern(u)
    else:
        flock(u, -820, -255, 1570, 6, 1.55)
    specks(u, 72, "ffe1a0", 73, 220)


def water(u, y, c, r, lights=False):
    rect(-990, y, 1980, 600 - y, vert(y, 570, c, "07192a" if lights else "126072"))
    R = Random(99)
    for i in range(680):
        a = R.random()
        h = y + (552 - y) * a
        x = R.uniform(-1020, 1020) + sin(i + u * 7) * (12 + a * 41)
        alpha = (
            (0.36 + 0.54 * cos(x * 0.019 + h * 0.009))
            if lights
            else 0.14 + 0.64 * exp(-(((x + 427) / 180) ** 2))
        )
        alpha = max(0.04, alpha * (0.56 + 0.48 * sin(9 * u + i)))
        line(
            x,
            h,
            x + R.uniform(4, 45) * (1 + 0.66 * a),
            h,
            fade(r, alpha),
            R.uniform(1, 3.5),
        )


def bridge(u, m=False):
    sky("20334d", "cc7b5a", "ffcf80", None if m else (-475, -206, 131))
    mountains(u, 0, 23)
    clouds(u, 9)
    water(u, 292, "b97044", "ffe5ab", False)
    for i in range(-4, 5):
        x = i * 292 - 132 * u
        with local(x, arc(x), 0):
            if m:
                rect(-42, 112, 84, 480, "4f3132")
                for j in range(3):
                    line(-42, 123 + j * 38, 42, 123 + j * 38, "aa6350", 2)
                for d in [-1, 1]:
                    line(0, 203, d * 128, 96, "472630", 22)
                    line(0, 152, d * 70, 96, "a35f40", 7)
                rect(-157, 0, 314, 118, "50222b")
                for j in range(-4, 5):
                    rect(
                        j * 34 - 8,
                        12,
                        25,
                        70,
                        vert(0, 80, "b33a22", "fdaa37", "ffe695"),
                    )
                    rect(j * 34 + 3, 12, 2, 70, "542237")
                for j in range(-19, 20):
                    rect(j * 8, 57, 2, 38, "b26c38")
                for j in [56, 89, 101]:
                    rect(-158, j, 316, 4, gold)
                eave(190, 9, 53, 32, "342739", "ffb658")
                if abs(i) == 2:
                    for j in range(1, 4):
                        rect(-112 + j * 18, -80 * j, 224 - 36 * j, 80, "863924")
                        eave(192 - 28 * j, -74 * j, 64, 25, "282034", "ffc269", 0.35)
            else:
                shape = [
                    (-154, 540),
                    (-154, 36),
                    (154, 36),
                    (154, 540),
                    (121, 540),
                    (121, 195),
                    (121, 25, -121, 25, -121, 195),
                    (-121, 540),
                ]
                poly(shape, vert(30, 347, "fff0ca", "c38162", "583745"))
                curve(
                    [
                        (122, 386),
                        (122, 195),
                        (122, 23, -122, 23, -122, 195),
                        (-122, 386),
                    ],
                    "653743",
                    9,
                )
                for j in range(16):
                    a = pi * j / 15
                    line(
                        cos(a) * 128,
                        196 - sin(a) * 131,
                        cos(a) * 149,
                        196 - sin(a) * 153,
                        "8c5343",
                        2,
                    )
                rect(-154, 35, 308, 9, "efb37a")
                rect(-154, 8, 308, 8, ivory)
                for j in range(-3, 4):
                    x = j * 42
                    rect(x - 4, 2, 9, 37, "ffe2ab")
                    dot(x, -1, 7, ivory)
    if not m:
        with local(559 - u * 110, 49, 0, 0.72):
            rect(-76, -136, 152, 151, "882917")
            eave(159, -123, 123, 26, "573322", gold, 0.14)
            dot(0, -249, 10, ivory)
    water(u, 351, "a56341", "fedf91", False)
    flock(u, -982, -287, 1754, 7, 1.55)
    boat(-850 + u * 1150, 434, 0.87, u, m)


def boat(x, y, z, u, raft=False):
    with local(x, y + 5 * sin(6 * u), sin(6 * u) * 2, z):
        for j in range(7):
            oval(
                -35,
                j * 5,
                210 + j * 9 + 17 * sin(j + u * 7),
                5,
                fade(ivory, 0.39 - j * 0.04),
                1.5,
            )
        if raft:
            for j in range(4):
                curve(
                    [
                        (-210, -29 + 8 * j),
                        (-138, 6 + 6 * j, 98, 6 + 6 * j, 221, -37 + 8 * j),
                    ],
                    "392435",
                    8,
                )
                curve(
                    [
                        (-210, -31 + 8 * j),
                        (-138, 4 + 6 * j, 98, 4 + 6 * j, 221, -39 + 8 * j),
                    ],
                    gold,
                    1.7,
                )
        else:
            poly(
                [
                    (-198, -45),
                    (-64, -17, 136, -17, 192, -63),
                    (170, -13, 97, 0),
                    (-127, 0),
                ],
                "2d1e2c",
            )
            poly([(-130, -20), (-107, -128, 16, -123, 51, -20)], "6e3732")
            for i in range(8):
                curve(
                    [(-121 + i * 21, -27), (-101 + i * 19, -105, -78 + i * 15, -68)],
                    gold,
                    1.7,
                )
        with local(91, -6, 8 * sin(u * 6)):
            line(-13, 0, -6, -51, ink, 10)
            line(12, 0, -7, -50, ink, 9)
            poly([(-26, -37), (-9, -98), (8, -92), (17, -32)], ink)
            dot(1, -104, 11, ink)
            poly([(-29, -106), (2, -126), (32, -106)], ink)
            a = sin(6 * u) * 0.46
            line(-5, -82, 33, -64, ink, 9)
            line(33 - 87 * sin(a), -152, 33 + 121 * sin(a), 50, ink, 4)


def palace(u, kind):
    tiles = kind == 1
    hut = kind == 2
    sky("1b293f", "567994", "ffd5a1", None) if hut else sky(
        "102a49", "277999", "fbda90", (670, -183 - 46 * u, 128) if not tiles else None
    )
    clouds(u, 15)
    flock(u, -650, -222, 1520, 6, 1.3)
    if hut:
        for j in range(4):
            for i in range(-3, 4):
                x = 450 * i + (j % 2) * 190 - 265 * u
                with local(
                    x, arc(x) + 135 * j + 83 + 28 * sin(i + j), 0, 0.87 + j * 0.12
                ):
                    rect(-220, 0, 440, 166, "485365")
                    for k in range(10):
                        rect(-214 + k * 44, 19, 40, 94, "152235")
                        rect(-208 + k * 44, 24, 29, 84, "ca7e47")
                        rect(-195 + k * 44, 28, 4, 78, ink)
                    eave(275, 0, 88, 37, "17283b", "c1c8c2", 0.8)
                    if (i + j) % 2:
                        with local(-145, 64, 16 * sin(u * 7), 0.49):
                            lantern(u)
        return
    if tiles:
        band(0, 640, "763221")
        for j in range(8):
            for i in range(-14, 15):
                x = i * 92 - u * 149
                with local(x, arc(x) + j * 70, degrees(atan(x * 0.0003))):
                    rect(
                        -49,
                        0,
                        98,
                        73,
                        horiz(
                            -49, 49, "8f310d", "d86209", "ffd257", "fda31a", "78210c"
                        ),
                    )
                    oval(0, 64, 47, 19, "8c3213")
                    oval(0, 61, 46, 18, gold, 3.5)
                    curve([(-47, 7), (0, -12, 47, 7)], ivory, 3)
                    oval(0, 59, 24, 9, "f6a223", 3)
        return
    band(0, 600, vert(0, 540, "5a1821", "bb281a", "661c21"))
    for i in range(-19, 20):
        x = i * 65 - 145 * u
        with local(x, arc(x), degrees(atan(x * 0.000304))):
            rect(
                -34,
                0,
                68,
                113,
                horiz(-34, 34, "702718", "ff8d19", "ffdc69", "ee8612", "7a2716"),
            )
            oval(0, 101, 33, 25, "b65312")
            oval(0, 99, 30, 22, gold, 3)
            for j in range(6):
                dot(16 * cos(j * pi / 3), 99 + 13 * sin(j * pi / 3), 6, gold)
    band(119, 54, "143b46")
    for j in [0, 114, 122, 164, 170]:
        band(j, 4, gold)
    for i in range(-10, 11):
        x = i * 117 - u * 145
        with local(x, arc(x) + 144, degrees(atan(x * 0.000304))):
            poly([(-50, 0), (0, -16), (50, 0), (0, 16)], "1a8384")
            dot(0, 0, 12, gold)
            dot(0, 0, 7, "b5381c")
        if i % 4 == 0:
            line(x, arc(x) + 168, x, arc(x) + 268, ink, 4)
            with local(x, arc(x) + 304, 14 * sin(i + u * 7), 1.1):
                lantern(u)


def lake(u, kind):
    sky("0c3553", "4e9499", "fad59d", None)
    mountains(u, 1 if kind else 3, -15, 1)
    clouds(u, 12)
    band(0, 320, "143844")
    for i in range(-36, 37):
        x = i * 35 - 82 * u
        pine(x, arc(x) + 20, 28 + 26 * sin(i * 318) ** 2, "11383b")
    if kind == 0:
        with local(554 - 95 * u, 39, 0, 0.96):
            rect(-120, -23, 240, 71, "c94926")
            for i in range(4):
                rect(-113 + i * 11, -68 + 14 * i, 226 - i * 22, 14, ivory)
            poly(
                [
                    (-83, -59),
                    (-66, -115, -119, -133, -21, -191),
                    (21, -191),
                    (119, -133, 66, -115, 83, -59),
                ],
                horiz(-100, 81, "ea9f65", "fff0ce", "fff8da", "c58664"),
            )
            for j in range(12):
                w = 29 - 1.5 * j
                rect(-w, -197 - 8 * j, 2 * w, 7, "fffadc")
            eave(42, -296, 23, 8, "732017", gold)
            dot(0, -322, 6, ivory)
    water(u, 156, "6baca4", ivory)
    boat(-543 + u * 925, 378, 1.18, u, kind == 1)
    flock(u, -917, -239, 1337, 6, 1.46)
    specks(u, 50)


ruby = ("210915", "760f23", "ef5521")
indigo = ("050f2a", "0c3c61", "158997")
plum = ("180d29", "54214a", "bd3e4e")
tea = ("051a25", "0c4940", "679436")
umber = ("290e17", "693121", "dd8b34")
ice = ("1c4160", "7eb0b8", "f3dcad")
pearl = ("667689", "e8f7ff", "879caf", "455168", "dceafb")
brass = ("782a0d", "fcbd47", "fff4a5", "ad501a", "efb73c")


def ball(x, y, r, cs=brass):
    dot(x + 1, y + r * 0.17, r * 1.02, "990f0d1f")
    dot(
        x,
        y,
        r,
        radial(
            x - r * 0.27, y - r * 0.38, r * 1.37, cs[2], cs[1], cs[0], cs[3], cs[-1]
        ),
    )
    dot(x - r * 0.31, y - r * 0.37, r * 0.14, "bdfffbe6")


def flower(x, y, r, N, u, cs, gilt=gold):
    with local(x, y, u, r / 100):
        for j in range(N):
            with local(0, 0, j * 360 / N):
                poly(
                    [
                        (0, -9),
                        (-74 / N * 3, -52, -22, -70, 0, -100),
                        (22, -70, 74 / N * 3, -52, 0, -9),
                    ],
                    vert(-96, -9, *cs),
                )
                curve(
                    [
                        (0, -9),
                        (-74 / N * 3, -52, -22, -70, 0, -100),
                        (22, -70, 74 / N * 3, -52, 0, -9),
                    ],
                    gilt,
                    1.6,
                )
                curve([(0, -20), (-5, -41, 2, -83)], gilt, 1.5)
                dot(0, -54, 4, gilt)
        ball(0, 0, 19, brass if gilt == gold else pearl)


def fan(u, mode):
    studio(u, [plum, indigo, tea][mode])
    with local(0, 1540, (u - 0.5) * 14 if mode != 0 else 0):
        R = 1518
        a = 0.48 + 0.54 * drift(u) if not mode else 1.15
        for i in range(-19, 19):
            step = 3.3 * a
            with local(0, 0, (i + 0.5) * step):
                w = tan(radians(step * 0.5)) * R
                hues = [
                    ("891221", "ef4025", "ff9040", "af141a"),
                    ("061e38", "12577a", "258480", "06243b"),
                    ("190f28", "862040", "e6493e", "290f37"),
                ][mode]
                ps = [(-w, -R), (w, -R), (0.55 * w, -R * 0.55), (-0.55 * w, -R * 0.55)]
                poly(ps, horiz(-w, w, *hues))
                for j in [2, 9, 36, 46, 224, 232, 427, 436]:
                    line(
                        -w,
                        -R + j,
                        w,
                        -R + j,
                        ivory if j == 2 else gold,
                        3 if j % 2 == 0 else 1,
                    )
                for j in range(-2, 3):
                    x = w * j * 0.38
                    line(x, -R + 16, x * 0.62, -R * 0.61, "55fff2ac", 1)
                if not mode:
                    for j in range(4):
                        y = -R + 96 + 92 * j
                        line(-w, y, w, y + 35 * (-1) ** i, "6ffeb553", 2)
                        if i % 2 == 0:
                            flower(
                                0,
                                y,
                                w * 0.86,
                                6,
                                i * 17 + u * 160,
                                ("ffba46", "c4371c"),
                            )
                elif mode == 1:
                    for j in range(6):
                        y = -R + 72 + 65 * j
                        for l in range(4):
                            curve(
                                [(-w, y + l * 6), (0, y - 37 + l * 6, w, y + l * 6)],
                                ivory,
                                1.7,
                            )
                else:
                    for j in range(7):
                        y = -R + 69 + j * 54
                        for k in range(4):
                            b = 28 - k * 6
                            poly(
                                [(-b, y), (0, y - b), (b, y), (0, y + b)],
                                ["fee8a9", "1fcebd", "ef4231", "ffb64b"][k],
                                3,
                            )
                line(-w, -R, -w * 0.61, -R * 0.61, "480f0a1a", 3)
    specks(u, 44)


def metal(u, kind):
    # rotating drum, tuned bronze, Miao bronze sun, silk gong
    studio(u, [indigo, ruby, tea, plum][kind])
    colr = [
        ("b92c19", "7d1419"),
        ("ed9629", "b0461c"),
        ("447568", "223932"),
        ("dfa557", "50687c"),
    ][kind]
    with local(0, 2310, (-1) ** kind * (u - 0.5) * 12):
        R = 2290 + sin(u * 14) * 9 * (1 - u)
        dot(0, 0, R, radial(0, 0, R, colr[0], colr[1], colr[0], colr[1], colr[0]))
        cs = pearl if kind == 3 else brass
        for i in range(51):
            z = 10 * i
            v = 0.25 + 0.23 * cos(i * 1.26 + 15 * u)
            dot(0, 0, R - z, fade(cs[2], v), 3.2 if i % 5 else 6.2)
        for j in [2, 9, 16, 33, 119, 126, 148, 153, 378, 391, 403, 469]:
            dot(0, 0, R - j, cs[j % 5], 6 if j % 3 else 3)
        for i in range(-17, 18):
            with local(0, 0, i * 3.15):
                if kind in (0, 3):
                    ball(0, -R + 76, 32, cs)
                else:
                    for k in range(3):
                        ball(k * 35 - 35, -R + 72, 11, cs)
                if not kind:
                    poly([(-54, -R + 166), (0, -R + 352), (54, -R + 166)], "620f19", 5)
                    curve([(-45, -R + 168), (0, -R + 310, 45, -R + 168)], gold, 4)
                    ball(0, -R + 429, 21, cs)
                if kind == 2:
                    for j in range(6):
                        y = -R + 258
                        w = 52 - j * 8
                        poly(
                            [(-w, y), (0, y - 1.7 * w), (w, y), (0, y + 1.7 * w)],
                            cs[j % 5],
                            4,
                        )
                    for j in range(7):
                        line(-52 + j * 16, -R + 403, -43 + j * 16, -R + 466, gold, 3)
                if kind == 3:
                    flower(0, -R + 252, 55, 8, 0, pearl, "dbe6ed")
        if kind in (1, 2):
            for i in range(-57, 58):
                with local(0, 0, i * 0.81):
                    for j in [185, 287, 405]:
                        line(-17, -R + j, 14, -R + j - 35, cs[i % 5], 1.75)
    if kind in (0, 1):
        for side in [-1, 1]:
            t = abs(cos(pi * (u + 0.28 * side)))
            with local(
                side * (342 + 90 * t),
                (arc(342 + 90 * t) - 28) - 321 * t,
                side * (32 + 17 * t),
                1,
            ):
                rect(-18, -873, 36, 875, horiz(-18, 18, "722218", "f7ba66", "8a3216"))
                if kind:
                    ball(0, 0, 65, ("702237", "ff6937", "ffe6c3", "450c17", "c6322a"))
                else:
                    oval(0, 0, 28, 43, horiz(-29, 28, "a4501e", "ffdc8f", "64251c"))
                if t < 0.26:
                    ray(0, 44, 185, "ffb546", 0.72)


def music(u, kind):
    studio(u, [ruby, indigo, tea, umber][kind])
    if kind == 0:
        # Hexagonal erhu resonator, scales clipped to the face.
        with local(0, 35 + 14 * sin(u * 6)):
            ps = [
                (-1100, 472),
                (-563, 0),
                (563, 0),
                (1100, 472),
                (1100, 720),
                (-1100, 720),
            ]
            poly(ps, horiz(-990, 990, "2f1017", "bb6034", "5c2320", "45131d"))
            for j in range(6):
                curve(
                    [
                        (-1030, 450 + j * 10),
                        (-550, j * 10),
                        (550, j * 10),
                        (1030, 450 + j * 10),
                    ],
                    brass[j % 5],
                    3,
                )
            R = Random(8)
            with clip(ps):
                for j in range(13):
                    for i in range(-22, 23):
                        x = i * 54 + 27 * (j % 2)
                        y = 80 + j * 41
                        poly(
                            [
                                (x - 26, y),
                                (x, y - 20),
                                (x + 26, y),
                                (x + 22, y + 22),
                                (x, y + 31),
                                (x - 23, y + 19),
                            ],
                            R.choice(["b7733e", "d4a967", "763b25", "51201f"])
                            if (i + j // 2) % 6 < 3
                            else R.choice(["3c191c", "592c1b", "1f1720"]),
                        )
                        curve([(x - 21, y + 1), (x, y - 10, x + 21, y)], "bdf8ba68", 2)
            for d in [-1, 1]:
                x = d * 133
                curve([(x, -681), (x + 33 * sin(24 * u), -35, x, 620)], "552116", 10)
                curve([(x, -681), (x + 33 * sin(24 * u), -35, x, 620)], ivory, 4)
            with local(820 * u - 440, 240 + 112 * sin(6 * u), -8):
                rect(-1700, -18, 3300, 35, vert(-18, 17, "ffdd98", "fffbcc", "93531f"))
                rect(-1700, 50, 3300, 43, vert(50, 93, "542024", "ae532d", "2a101a"))
                for j in range(12):
                    line(-1690, -17 + 3 * j, 1670, -17 + 3 * j, "7ac88533", 0.8)
    else:
        for i in range(-9, 10):
            w = 168 if kind == 1 else 147
            x = i * w + (u - 0.5) * 128
            a = sin(u * 7 + i * 0.8)
            with local(
                x,
                arc(x) + 29 + 22 * a,
                (i * 0.95 + 6 * a if kind == 1 else -i * 1.2),
                1,
            ):
                cs = ("692b12", "c6711c", "ffcd68", "f9af3a", "854114", "4c2312")
                if kind == 1:
                    poly(
                        [
                            (-68, 620),
                            (-68, 25),
                            (-68, 0, -45, 0),
                            (45, 0),
                            (68, 0, 68, 25),
                            (68, 620),
                        ],
                        horiz(-68, 68, *cs),
                    )
                    for j in range(-5, 6):
                        line(j * 10, 8, j * 10 + 3, 612, "65883a12", 1.8)
                    for d in [-1, 1]:
                        dot(d * 36, 105, 16, "30141d")
                else:
                    rect(-72, 0, 144, 662, horiz(-72, 72, *cs))
                    for j in range(-13, 14):
                        line(j * 5, 5, j * 5, 610, "6a8d441c", 1)
                    oval(0, 0, 72, 22, gold)
                    oval(0, 0, 61, 15, "36171b")
                    for j in range(4):
                        rect(
                            -72,
                            71 + j * 6,
                            144,
                            4,
                            ["6d2917", "af4720", gold, "652014"][j],
                        )
                    if kind == 3:
                        for j in range(2):
                            oval(0, 193 + 228 * j, 29, 49, gold)
                            oval(0, 190 + 228 * j, 27, 46, "301319")
                    else:
                        for j in range(4):
                            rect(
                                -74,
                                208 + j * 15,
                                148,
                                15,
                                horiz(-75, 75, "461423", "e43216", "740e17"),
                            )
        if kind == 1:
            for i in range(-9, 9):
                x = i * w + (u - 0.5) * 128
                curve(
                    [
                        (x + 36, arc(x) + 130 + 22 * sin(7 * u + 0.8 * i)),
                        (
                            x + 99,
                            arc(x) + 141 + 61 * sin(u * 9 + i),
                            x + 132,
                            arc(x + w) + 130 + 23 * sin(7 * u + 0.8 * i + 0.8),
                        ),
                    ],
                    "740716",
                    23,
                )
                curve(
                    [
                        (x + 36, arc(x) + 127 + 22 * sin(7 * u + 0.8 * i)),
                        (
                            x + 99,
                            arc(x) + 138 + 61 * sin(u * 9 + i),
                            x + 132,
                            arc(x + w) + 127 + 23 * sin(7 * u + 0.8 * i + 0.8),
                        ),
                    ],
                    "ff4a16",
                    11,
                )
        if kind == 2:
            with local(-311 + 180 * u, 205, 32 * sin(u * 9), 1.26):
                for i in range(-14, 15):
                    curve(
                        [(0, 0), (i * 4, 101, i * 3 + 102 * sin(u * 7), 260)],
                        "f74619" if i % 2 else "a90915",
                        4,
                    )
                ball(0, 0, 42)


def ornament(u, k):
    studio(u, [ruby, indigo, plum, tea, umber][k % 5])
    silver = k >= 4
    cs = pearl if silver else brass
    g = "d9edff" if silver else gold
    with local(0, 2980, (-1) ** k * (u - 0.5) * 7):
        R = 2956
        if k in (0, 5):
            dot(
                0,
                0,
                R - 126,
                radial(
                    0,
                    0,
                    R,
                    "140b22",
                    "310c2a",
                    "120f25",
                    "630e2c" if k == 0 else "0d3643",
                ),
            )
        else:
            dot(
                0,
                0,
                R,
                radial(
                    0,
                    0,
                    R,
                    *[
                        ("104156", "0b5666", "00878b", "02385b", "0d6e89"),
                        ("fff5dc", "96cdd5", "d2e7e4", "fff5db", "d0d7ba"),
                        ("a31012", "671123", "ef3a1a", "871915", "c63019"),
                        pearl,
                    ][(k - 1) % 4],
                ),
            )
        for i in range(-10, 11):
            with local(0, 0, i * 3.9):
                if k in (0, 5):
                    a = sin(7 * u + i * 0.74)
                    line(0, -R + 155, 0, -R + 55, g, 6)
                    flower(0, -R + 61 + a * 12, 82, 9, a * 27, cs, g)
                    ball(
                        0,
                        -R + 63 + a * 12,
                        21,
                        pearl
                        if k
                        else ("941826", "ff4112", "ffe1a6", "6d0718", "ff9b23"),
                    )
                    for d in [-1, 1]:
                        curve(
                            [
                                (0, -R + 146),
                                (d * 95, -R + 132, d * 112, -R + 26, d * 95, -R + 25),
                            ],
                            g,
                            4,
                        )
                        ball(d * 94, -R + 28, 15, cs)
                    with local(0, -R + 207, 17 * a):
                        for j in range(6):
                            oval(0, 31 * j, 10, 21, g, 4)
                        ball(0, 174, 30, cs)
                        for j in range(-3, 4):
                            line(j * 3, 195, j * 6, 318, cs[(j + 3) % 5], 3)
                elif k == 4:
                    for j in range(3):
                        with local(0, -R + 72 + 153 * j, 17 * sin(j + i + 7 * u)):
                            oval(0, 0, 114, 50, horiz(-120, 120, *cs), 22)
                            oval(0, 0, 114, 50, ivory, 1)
                else:
                    g2 = [gold, "095085", "f66638"][k - 1]
                    a = [
                        ("fbb938", "db3e26", "9f1a23"),
                        ("9dd7df", "0e71a2", "082e6a"),
                        ("731722", "f54a20", "ae0b10"),
                    ][k - 1]
                    for j in range(2):
                        y = -R + 146 + 242 * j
                        for d in [-1, 1]:
                            curve([(-91, y), (0, y - d * 169, 91, y)], g2, 4)
                            curve(
                                [
                                    (0, y - 32),
                                    (d * 55, y - 126, d * 133, y - 67, d * 67, y + 75),
                                ],
                                g2,
                                3,
                            )
                        flower(0, y, 90, 10, u * 119 * (-1) ** i, a, g2)
                        for d in [-1, 1]:
                            flower(d * 93, y + 106, 46, 7, -u * 96, a, g2)
        for off in [132, 189] if k in (0, 5) else [0, 468]:
            for i in range(6):
                dot(0, 0, R - off - i * 4, cs[i % 5], 4)
            for i in range(-53, 54):
                with local(0, 0, i * 0.75):
                    ball(0, -R + off + 35, 11, cs)
    for j in range(7):
        sparkle(
            798 * sin(j * 16),
            arc(798 * sin(j * 16)) + 38 + j * 41,
            2 + 22 * (0.5 + 0.49 * sin(10 * u + j * 3)) ** 3,
        )


def surface(u, k):
    studio(u, [indigo, umber, plum, ruby, tea, ruby, indigo, tea, umber][k])
    R = Random(94)
    band(
        0,
        674,
        vert(
            0,
            540,
            *[
                ("df4421", "590b21"),
                ("a93418", "5a1219"),
                ("cc5721", "730c19"),
                ("6b260e", "df960f"),
                ("bd7536", "ffbb54"),
                ("260d20", "772638"),
                ("0a3653", "080e26"),
                ("fca343", "7b1716"),
                ("ffdd83", "93251a"),
            ][k],
        ),
    )
    if k in (0, 1):
        for i in range(-9, 10):
            x = i * 172 + u * 172
            with local(x, arc(x), degrees(atan(x * 0.0003))):
                if not k:
                    for j in range(4):
                        ball(0, 94 + 162 * j, 42, brass)
                        if i % 4 == 0 and j == 1:
                            with local(0, 264, 18 * sin(u * 6)):
                                dot(0, 126, 106, horiz(-120, 118, *brass), 22)
                                ball(0, 29, 45)
                else:
                    for j in range(3):
                        with local(0, 86 + j * 172, 90 * drift(u)):
                            for l in range(4):
                                with local(0, 0, 90 * l):
                                    poly(
                                        [
                                            (-80, 80),
                                            (-80, -80),
                                            (-10, -80),
                                            (-10, -13),
                                            (-49, -13),
                                            (-49, -44),
                                        ],
                                        gold,
                                        6,
                                        False,
                                    )
                            dot(0, 0, 25, gold, 4)
                            ball(0, 0, 13)
    if k == 2:
        for i in range(-6, 7):
            x = i * 194 + u * 131
            y = arc(x) + 55
            with local(x, y, 12 * sin(u * 6 + i), 1.36):
                line(0, -695, 0, -74, "ffb74e", 3)
                lantern(u)
        for i in range(-2, 3):
            with local(
                i * 545 + 100 * sin(u * 4 + i),
                arc(i * 545) + 422,
                10 * sin(u * 6 + i),
                2.85,
            ):
                lantern(u)
    if k == 3:
        for j in range(30):
            for i in range(-26, 27):
                with local(
                    46 * i + u * 122,
                    arc(46 * i + u * 122) + 14 + 20 * j,
                    (-1) ** (i + j) * 27,
                    0.91,
                ):
                    rect(
                        -21,
                        -10,
                        42,
                        21,
                        vert(-10, 10, "6a2912", "eeb458", "c68237", "773312"),
                    )
                    line(-19, -4, 18, -4, "80ffe7a9", 1)
    if k in (4, 5, 7):
        for j in range(20):
            for i in range(-26, 24):
                x = i * 52 + u * 131 + R.uniform(-22, 22)
                y = (
                    arc(x)
                    + 18
                    + 30 * j
                    + R.uniform(-13, 13)
                    + 13 * sin(u * 7 + i * 0.3 + j * 0.6)
                )
                with local(x, y, R.uniform(-45, 45) + 19 * sin(8 * u + i)):
                    cs = [
                        ("934017", "ffe196", "efbe69"),
                        ("381327", "ae6268", "512345"),
                        ("ad5319", "ffdc6e", "ea9c35"),
                    ][[4, 5, 7].index(k)]
                    oval(0, 4, 31, 14, cs[0])
                    oval(0, 0, 30, 13, vert(-10, 12, *cs))
                    curve([(-24, 0), (-8, -11, 15, -5)], fade(ivory, 0.72), 1.5)
    if k == 6:
        for j in range(5):
            for i in range(-12, 13):
                x = i * 109 - u * 162
                with local(
                    x, arc(x) + 47 + 110 * j, 45 + 15 * sin(6 * u + j + i * 0.43)
                ):
                    for l in range(6):
                        rect(
                            -45 + l * 7,
                            -45 + l * 7,
                            91 - 14 * l,
                            91 - 14 * l,
                            [ivory, "0c3556", "e94228", "081c3d", "8dcac8", red][l],
                        )
    if k == 8:
        for i in range(45):
            ps = []
            for x in range(-980, 990, 12):
                ps.append(
                    (
                        x,
                        arc(x)
                        + 29
                        + 13 * i
                        + 21 * cos(x * 0.017 + i * 2 + u * 2.7)
                        + 8 * sin(x * 0.024 + i + u * 3),
                    )
                )
            curve(ps, "722f17", 18)
            curve(ps, "e89638", 14)
            curve([(x, y - 3) for x, y in ps], "ffe28d", 5)
        for i in range(48):
            x = R.uniform(-969, 963) + u * 95
            y = arc(x) + R.uniform(77, 410)
            with local(x, y, R.uniform(-50, 50) + u * 29):
                rect(
                    -12,
                    -98,
                    26,
                    195,
                    horiz(-12, 14, "294417", "a4bf42", "e7e19a", "78a127"),
                )
                line(0, -95, 0, 90, "326622", 2)
    band(0, 4, ivory)


def fruits(u):
    studio(u, indigo)
    for j in range(2):
        for i in range(-4, 5):
            x = i * 309 + (j * 2 - 1) * (u - 0.5) * 188
            with local(x, arc(x) + 164 + 294 * j, 14 * sin(i + u * 4)):
                ball(0, 0, 156, ("c5200b", "ff6030", "ffbc60", "7c0316", "ff9920"))
                dot(0, 0, 156, "ffcf7e", 4)
                curve([(-132, -42), (-110, -119, -27, -147, 6, -136)], ivory, 7)
                for k in range(9):
                    t = i + k + sin(u * 5) * 0.33
                    dot(126 * sin(t), 126 * cos(t), 4 + 2 * sin(t * 13), ivory)
                    dot(120 * sin(t), 120 * cos(t), 3, "a94513")
                sparkle(113 * cos(2 + u * 3), 113 * sin(2 + u * 3), 26)


def bowl(u, k):
    studio(u, [ruby, umber, tea, indigo][k])
    band(
        0,
        683,
        vert(
            0,
            502,
            *[
                ("ffb540", "831210"),
                ("dc9127", "5c1e11"),
                ("c48631", "612707"),
                ("3d8794", "08152c"),
            ][k],
        ),
    )
    for i in range(31):
        t = (u + i * 0.133) % 1
        oval(
            279 * sin(i * 11),
            arc(279 * sin(i * 11)) + 293 + 170 * cos(i * 16),
            250 * t,
            83 * t,
            fade("ffda7c", 0.61 * (1 - t)),
            3,
        )
    if k == 0:
        poly(
            [(-193, 296), (-114, -21), (114, -21), (193, 296)],
            horiz(-190, 190, "80250e", "ffcb67", "a83513", "f99b22", "602217"),
        )
        oval(0, -21, 114, 16, ink)
        oval(0, -21, 114, 16, gold, 6)
        for i in range(57):
            x = sin(i + u) * 751
            y = arc(x) + 440 + 91 * cos(i * 69 + u * 4)
            with local(x, y, 18 * sin(i + u * 6)):
                oval(0, 0, 122, 49, "fff0c8")
                oval(0, -2, 111, 42, "ad2731")
                curve([(-90, 5), (-32, -62, 20, 39, 95, -9)], "ffb599", 7)
    if k == 2:
        for i in range(210):
            x = 857 * sin(i * 62.2 + u * 0.27)
            y = arc(x) + 260 + 218 * cos(i * 43 + u * 1.27)
            with local(x, y, i * 79 + u * 100):
                if i % 4:
                    oval(0, 1, 20, 11, vert(-10, 11, "ffffaf", "eda533", "843612"))
                else:
                    rect(-16, -13, 37, 25, "8ea72a")
                    line(-13, -6, 17, -6, "d6e788", 4)
    if k in (1, 3):
        # Refracting wave fronts propagate outwards from a falling drop
        for i in range(8):
            a = (u * 0.77 + i / 8) % 1
            oval(-311, 273, 1270 * a, 336 * a, fade(ivory, 0.91 * (1 - a)), 4)
        y = -700 + 970 * min(1, u * 1.55) ** 2
        if u < 0.65:
            oval(-311, y, 32, 55, vert(y - 54, y + 54, "ffffff", "b04c1f", "fff9cb"))
        else:
            for i in range(22):
                a = u - 0.65
                dot(
                    -311 + sin(i) * 1021 * a,
                    248 - 1600 * a + 4250 * a * a + 94 * sin(7 * i),
                    8,
                    ivory,
                )
    for j in range(6):
        band(j * 6, 7, (brass if k != 1 else pearl)[j % 5])
    if k != 3:
        for j in range(8):
            x = 640 * sin(j * 24.4)
            t = (u + j * 0.31) % 1
            curve(
                [
                    (x, arc(x) + 160),
                    (
                        x + 186 * sin(t * 7),
                        -16,
                        x - 91,
                        -107,
                        x + 93 * sin(j + u * 6),
                        -478 * t,
                    ),
                ],
                fade("fff1cd", 0.14 * (1 - t)),
                16 + j * 5,
            )


def mask(u):
    studio(u, umber)
    with local(0, 2240, 4.6 * sin(3.14 * u - 1.57)):
        dot(0, 0, 2230, radial(0, -1900, 970, "f53920", "bb1014", "60091b"))
        with local(0, -2229, 0):
            for d in [-1, 1]:
                with local(0, 0, 0, d, 1):
                    poly(
                        [
                            (0, 416),
                            (198, 158, 308, 81, 729, 129),
                            (593, 131, 566, 195, 444, 248),
                            (203, 298, 200, 429, 0, 632),
                        ],
                        "fff1ca",
                    )
                    poly(
                        [
                            (13, 477),
                            (201, 185, 400, 109, 652, 135),
                            (418, 145, 490, 305, 282, 286),
                            (144, 332, 175, 458, 13, 567),
                        ],
                        "11101b",
                    )
                    poly(
                        [
                            (86, 557),
                            (212, 357, 243, 365, 532, 325),
                            (332, 452, 242, 569, 86, 557),
                        ],
                        ink,
                    )
                    poly(
                        [
                            (151, 505),
                            (221, 418, 286, 382, 421, 380),
                            (295, 502, 233, 493, 151, 505),
                        ],
                        ivory,
                    )
                    dot(256 + 24 * sin(u * 7), 449, 42, ink)
                    dot(269 + 24 * sin(u * 7), 433, 8, ivory)
                    curve(
                        [
                            (476, 499),
                            (779, 269, 663, 257, 524, 311),
                            (819, 161, 987, 304, 782, 545),
                        ],
                        "fff4d7",
                        44,
                    )
            poly(
                [(0, 17), (-12, 98, -193, 141, 0, 280), (193, 141, 12, 98, 0, 17)], ink
            )
            poly(
                [(0, 83), (-14, 132, -80, 163, 0, 218), (80, 163, 14, 132, 0, 83)],
                ivory,
            )


def wheel(u, k):
    studio(u, [ice, plum, indigo][k])
    with local(0, 1172 if k else 1890, (-1) ** k * u * (42 if k else 12)):
        r = 1155 if k else 1875
        if not k:
            for i in range(66):
                with local(0, 0, i * 360 / 66):
                    line(0, -r, 211, 0, ivory, 5)
                    line(0, -r, -211, 0, "92b3c1", 5)
            for j in range(10):
                dot(
                    0,
                    0,
                    r - j * 13,
                    [ink, ink, "374657", ink, ink, "344758", *pearl][j],
                    15,
                )
        else:
            for i in range(15 if k == 1 else 28):
                with local(0, 0, i * 360 / (15 if k == 1 else 28)):
                    if k == 1:
                        ps = [
                            (0, 0),
                            (-27, -676, 62, -1135, 354, -1102),
                            (540, -863, 181, -822, 0, 0),
                        ]
                        poly(
                            ps,
                            horiz(
                                0,
                                396,
                                *[
                                    ("aa0023", "ff5c25", "bb0e21"),
                                    ("bb4a0a", "ffdf4a", "e46709"),
                                    ("06384a", "1ac1bd", "0c6069"),
                                ][i % 3],
                            ),
                        )
                        curve(ps, ivory, 4)
                        curve([(354, -1102), (191, -1044, 176, -747, 0, 0)], gold, 7)
                    else:
                        poly(
                            [
                                (0, -1145),
                                (-96, -892, -323, -689, 0, -240),
                                (323, -689, 96, -892, 0, -1145),
                            ],
                            vert(-1145, -270, "06556b", "1592a3", "13234b"),
                        )
                        for j in range(14):
                            y = -1090 + j * 29
                            curve([(-j * 9, y + 52), (0, y), (j * 9, y + 52)], gold, 3)
                        oval(0, -869, 66, 117, "df8a34")
                        oval(0, -848, 53, 87, "105468")
                        oval(0, -819, 34, 48, ink)


def butterfly(u, k):
    studio(u, [plum, tea, indigo][k])
    band(0, 630, vert(0, 440, "132b4a", "070d23"))
    for i in range(-5, 6):
        x = i * 273 + 113 * u
        flower(
            x,
            arc(x) + 142,
            117,
            9,
            u * 78 + i * 3,
            ("ffcd55", "db2144", "9c234e")
            if k == 0
            else ("e8f1e8", "5095b6", "06356f"),
            ivory,
        )
        flower(
            x - 134,
            arc(x - 134) + 410,
            146,
            10,
            -u * 55,
            ("108b8f", "0ec9c2", "fcdb85"),
            gold,
        )
    with local(386 * sin(4 * u - 2), 212 + 65 * sin(7 * u), 14 * sin(7 * u), 1.12):
        for d in [-1, 1]:
            with local(0, 27, 0, d * (0.36 + 0.74 * abs(sin(u * 6 + 0.38))), 1):
                for j in range(2):
                    with local(0, 0, 68 * j, 1 - 0.36 * j):
                        p = [
                            (0, 54),
                            (-7, -139, 236, -273, 350, -231),
                            (357, -25, 208, 100, 0, 54),
                        ]
                        poly(
                            p,
                            grad(
                                0,
                                60,
                                200,
                                -170,
                                *[
                                    ("bc480c", "f44120", "8b0f2a"),
                                    pearl,
                                    ("112f4d", "0b877b", "1883a4"),
                                ][k],
                            ),
                        )
                        curve(p, ivory, 7)
                        for i in range(6):
                            curve(
                                [(12, 45), (122 + i * 33, -183 + i * 41, 329, -204)],
                                ivory,
                                1.75,
                            )
                            ball(
                                144 + i * 34, -168 + i**2 * 6, 11, pearl if k else brass
                            )
                        flower(
                            163,
                            -56,
                            78,
                            8,
                            u * 112,
                            pearl if k else ("ffcc4d", "ed4624"),
                            ivory,
                        )
                curve([(0, -52), (8, -144, 116, -228, 81, -113)], gold, 5)
        for i in range(8):
            ball(0, 25 * i - 49, 25 - i * 1.9, pearl if k else brass)


def leaves(u, k):
    if k in [0, 1]:
        sky(*([ice, ("42121f", "b0381e", "ffc574")][k]), (565, -159, 110))
        mountains(u, 0 if k else 3, 85)
    else:
        studio(u, [tea, indigo, plum, umber][k - 2])
    R = Random(101)
    for j in range(4 if k != 3 else 1):
        for i in range(25 if k != 3 else 56):
            x = (
                -1220
                + i * (110 if k != 3 else 48)
                + R.uniform(-30, 30)
                + (50 + 40 * j) * u
            )
            y = arc(x) + 35 + j * 166 + R.uniform(-42, 42)
            a = sin(6 * u + x * 0.01 + j * 0.74)
            with local(
                x,
                y + (45 if k in (1, 2) else 13),
                20 * a + R.uniform(-25, 25),
                R.uniform(0.79, 1.24),
            ):
                if k in (0, 1):
                    colors = (
                        [
                            ("ffda37", "f1910c", "bd5411"),
                            ("ffe662", "e6830e", "9a3b12"),
                        ],
                        [
                            ("ff8e28", "dc1714", "641221"),
                            ("ffbd39", "e72c0a", "9c1320"),
                        ],
                    )[k][R.randint(0, 1)]
                    line(0, 133, 3, 264, bronze, 5)
                    if k:
                        p = [
                            (0, 154),
                            (-104, 122),
                            (-61, 106),
                            (-137, 29),
                            (-54, 54),
                            (-51, 4),
                            (-34, 29),
                            (0, -79),
                            (34, 29),
                            (51, 4),
                            (54, 54),
                            (137, 29),
                            (61, 106),
                            (104, 122),
                        ]
                        poly(p, vert(-51, 152, *colors))
                        curve(p, gold, 1)
                        for X, Y in p[1::2]:
                            line(0, 145, X, Y, gold, 2)
                    else:
                        poly(
                            [
                                (0, 153),
                                (-43, 61, -176, 89, -114, -14),
                                (-72, -36, -14, -21, 0, 17),
                                (21, -15, 58, -33, 103, -21),
                                (191, 64, 53, 69, 0, 153),
                            ],
                            vert(-24, 149, *colors),
                        )
                        for d in range(-8, 9):
                            curve(
                                [(0, 153), (d * 3, 72, d * 13, -15 + abs(d) * 1.5)],
                                "a6ffe476",
                                1.3,
                            )
                if k == 2:
                    poly(
                        [
                            (0, -74),
                            (-128, 72, -62, 99, 0, 237),
                            (102, 61, 52, 12, 0, -74),
                        ],
                        horiz(-63, 67, "06271d", "769d25", "124323"),
                    )
                    for l in range(9):
                        line(
                            0,
                            32 + l * 17,
                            sin((l + 1) * pi / 10) * 48,
                            l * 17,
                            "a8dbdb64",
                            1.5,
                        )
                    line(0, -63, 0, 224, "cad752", 3)
                if k == 3:
                    rect(-7, 45, 14, 896, horiz(-7, 7, "7c4c0b", "ffca5e", "7d4111"))
                    for l in range(13):
                        for d in (-1, 1):
                            with local(d * 16, 16 * l, 27 * d):
                                oval(
                                    0,
                                    0,
                                    12,
                                    30,
                                    horiz(-13, 14, "b66614", "ffe275", "ea9213"),
                                )
                                line(0, -31, 2, -59, "ffdf82", 1)
                if k == 4:
                    with local(0, 87, 0, 1.4, 0.72):
                        for m in range(7):
                            with local(0, 0, (m - 3) * 22):
                                poly(
                                    [
                                        (0, 102),
                                        (-76, 53, -29, -34, 0, -91),
                                        (37, -44, 61, 78, 0, 102),
                                    ],
                                    vert(-91, 106, "fff9dd", "ffa4aa", "c91e45"),
                                )
                                curve([(0, 87), (8, -18, 0, -72)], "f78194", 1.6)
                        flower(0, 69, 34, 8, u * 62, brass)
                if k == 5:
                    with local(0, 88, 0, 1.42, 0.83):
                        flower(
                            0,
                            0,
                            112,
                            10,
                            u * 82 + i * 24,
                            ("fff5ae", "ff7718", "8e2427"),
                        )
    if k < 2:
        for i in range(22):
            x = (R.uniform(-1200, 1000) + 398 * u) % 2200 - 1100
            y = -618 + (R.random() * 1200 + u * 568) % 1200
            with local(x, y, i * 32 + 241 * u, R.uniform(0.13, 0.4), 0.3):
                poly(
                    [(0, 0), (-92, -12, -58, -139, 0, -111), (90, -147, 89, -42, 0, 0)],
                    vert(-120, 0, "ffb33c", "d32912" if k else "fa7c0a"),
                )


def wild(u, k):
    sky(
        *[
            ice,
            tea,
            indigo,
            plum,
            ("0a142a", "123c54", "2a7565"),
            ("14102a", "483066", "df6f59"),
        ][k],
        (620, -191 - 65 * u, 107) if k == 4 else None,
    )
    if k == 0:
        mountains(u, 1, 73, 1.22)
        clouds(u * 2.5, 26)
        for i in range(6):
            ridge(
                109 + i * 106,
                44,
                171,
                u * 301 + i * 63,
                vert(90 + i * 106, 274 + i * 106, "469991", "11404a"),
                i + 31,
                9,
            )
        forest(u, 490, 156, "082736", 158)
        flock(u, -654, -232, 1494, 7, 1.5)
    if k == 1:
        for i in range(4):
            forest(
                u,
                arc(0) + 233 + i * 146,
                134,
                ["55965a", "286940", "0a4736", "082821"][i],
                154 + i * 8,
            )
        R = Random(124)
        for i in range(22):
            x = (R.random() * 2400 + 165 * u) % 2400 - 1200
            with local(x, arc(x) + 28, 5 * sin(i + 5 * u), 1):
                rect(-28, 0, 56, 920, horiz(-28, 28, "0d3720", "86b03e", "27462b"))
                for j in range(3):
                    rect(-31, j * 272 + 25, 62, 8, "b5c76c")
                    with local(0, j * 272 + 25, 27 * sin(i + j + 5 * u)):
                        for p in range(7):
                            with local(0, 0, 41 * p + 23):
                                poly(
                                    [
                                        (0, 0),
                                        (67, -62, 141, -24, 221, -18),
                                        (125, -4, 69, 14, 0, 0),
                                    ],
                                    vert(-33, 12, "568939", "103724"),
                                )
                                curve([(0, 0), (85, -27, 210, -18)], "82b352", 1)
    if k == 2:
        mountains(u, 1, 17)
        band(0, 630, vert(0, 600, "fffee0", "50babc", "0e4962"))
        R = Random(19)
        for i in range(640):
            x = R.uniform(-970, 970)
            start = R.random()
            d = (start + u * 0.97) % 1
            y = arc(x) + d * d * 575
            curve(
                [(x, y), (x + 1, y + 77 * d, x + 21 * sin(x) * d, y + 213 * d + 3)],
                fade("eefdf7", 0.33 + 0.24 * sin(i)),
                R.uniform(1.4, 10),
            )
        for i in range(107):
            x = sin(131 * i) * 980
            ray(x, 556 + 81 * sin(i + u * 11), 148, "ebfff6", 0.38)
    if k >= 3:
        mountains(u, 2 if k != 4 else 1, 32)
        band(0, 680, vert(0, 540, "154356", "091927"))
        R = Random(581)
        for i in range(220):
            x = R.uniform(-994, 994) + 66 * sin(u * 4 + i)
            y = arc(x) + R.uniform(0, 458) + 56 * sin(i * 45 + 6 * u)
            if k == 3:
                h = (R.random() + u * 1.91) % 1
                oval(x, y, 111 * h, 29 * h, fade("7ec9db", 1 - h), 2)
                if h > 0.64:
                    line(
                        x + 88 * (1 - h),
                        y - 1811 * (1 - h),
                        x + 88 * (1 - h) + 8,
                        y - 1811 * (1 - h) - 58,
                        "88c3e4e8",
                        1.6,
                    )
            elif k == 4:
                a = 0.5 + 0.48 * sin(8 * u + i)
                if i % 4 == 0:
                    pine(x, y + 114, 179, "071e24")
                ray(x, y, 18 + 35 * a, "e5ff45", a * 0.65)
                dot(x, y, 3.2, "fffa8a")
            else:
                oval(
                    x,
                    y,
                    62,
                    21,
                    radial(x - 28, y - 4, 64, "8bbccc", "235367", "102339"),
                )
                curve([(x - 60, y), (x - 46, y - 24, x + 49, y - 14)], ivory, 1.5)
        if k == 5:
            water(u, 270, "2e6b7b", "bfeae4")


def night(u, k):
    sky(
        "070c29", "22204c", "ba472f", (694 - 74 * u, -250, 100) if k in (0, 3) else None
    )
    specks(u, 191, ivory, 36, 16)
    mountains(u, 2, 148)
    if k == 0:
        for j in range(4):
            for i in range(-21, 22):
                x = i * 69 + u * (j + 1) * 28
                w = 58 + 23 * sin(139 * i * j)
                y = arc(x) + 155 * j + 74 * sin(41 * i)
                rect(x, y, w, 796, vert(y, 550, "081535", "243250"))
                for l in range(3):
                    for q in range(11):
                        if sin(i * 19 + l * 13 + q * j + 3 * u) > 0.035:
                            rect(
                                x + 6 + l * w * 0.3,
                                y + 14 + q * 31,
                                w * 0.23,
                                17,
                                gold if i % 2 else "64a8cb",
                            )
        with local(504 + u * 89, 356):
            poly(
                [
                    (-135, 253),
                    (-69, 0, -66, -252, -102, -547),
                    (102, -547),
                    (66, -263, 72, 0, 135, 253),
                ],
                horiz(-130, 135, "131732", "4991a0", "171835", "4b77a5"),
            )
            for i in range(49):
                line(-84, -528 + i * 16, 84, -528 + i * 16, "7fd9f1", 1.45)
            rect(-104, -550, 208, 9, ivory)
    if k == 1:
        band(0, 688, vert(0, 480, "a5080b", "ff6b1d", "921525"))
        ps = [
            (-1100, arc(1100)),
            (0, 8 - 0.000152 * 1100**2, 1100, arc(1100)),
            (1100, 620),
            (-1100, 620),
        ]
        with clip(ps):
            for i in range(-40, 41):
                x = i * 58 + u * 211
                slope = 1.3 * cos(i * 43.3)
                line(x, -53, x + slope * 680, 651, "1c2331", 27)
                line(
                    x,
                    -53,
                    x + slope * 680,
                    651,
                    horiz(-950, 960, "444856", "f4dab1", "64636e"),
                    18,
                )
        band(0, 12, gold)
    if k >= 2:
        band(0, 675, vert(0, 368, "172443", "061021"))
        forest(u, 267, 146, "131b30", 127)
        if k == 2:
            for j in range(5):
                firework(
                    [-789, -384, 101, 467, 815][j],
                    [-73, 82, 197, -61, 137][j],
                    (0.95 * u + 0.372 * j) % 1,
                    437,
                )
            water(u, 339, "27233e", "ffaf51", True)
        if k == 3:
            for i in range(27):
                with local(
                    sin(i * 19) * 956,
                    786 - 1210 * ((i * 0.429 + 0.55 * u) % 1),
                    9 * sin(i + u * 6),
                    0.25 + (i % 6) * 0.14,
                ):
                    lantern(u)
        if k == 4:
            dot(
                0,
                485 - u * 219,
                331,
                radial(-97, 253, 473, "fffbd8", "ffe997", "e27830"),
            )
            ray(0, 452 - u * 219, 645, "f3b344", 0.36)
            clouds(u * 2, 26)
            flock(u, -614, 205, 1183, 9, 2.95)
        if k == 5:
            R = Random(6)
            for i in range(66):
                x = R.uniform(-916, 918)
                y = arc(x) + R.uniform(-65, 275) + 67 * sin(u * 7 + i)
                w = R.uniform(72, 171)
                poly(
                    [
                        (x - w, 606),
                        (x - w, y + 160, x + 80 * sin(u * 5 + i), y + 73, x, y),
                        (x + 77, y + 124, x + w, 570),
                    ],
                    vert(y, 590, "cccb2514", "ff8515", "fff458"),
                )
            specks(u, 226, gold, 255, 760)


def snow(u):
    palace(u, 2)
    R = Random(89)
    for i in range(608):
        x = R.uniform(-991, 967) + 150 * u
        y = (R.uniform(0, 1180) + u * (210 + R.uniform(0, 610))) % 1180 - 590
        dot(x, y, R.uniform(1.1, 6), fade("fffdf4", R.uniform(0.45, 0.93)))


def stardust(u, k):
    sky("060a21", "162857", "b45042")
    for j in range(4):
        ridge(
            75 + j * 81,
            106,
            235,
            u * (94 + j * 52),
            ["1b3450", "142135", "0f1d30", "091422"][j],
            j * 7 + 4,
            12 + j * 6,
        )
    R = Random(9251)
    for i in range(512):
        a = R.uniform(-1200, 1200)
        b = R.uniform(-550, 60)
        x = a - 147 * u
        y = b + arc(x) * 0.36
        v = 0.5 + 0.48 * sin(i + u * 10)
        if i % 25 == 0:
            sparkle(x, y, v * 10)
        dot(x, y, 0.7 + R.random() * 1.2, fade("dfecff", v))
    if k == 0:
        water(u, 290, "193552", "96bee2")
        for i in range(4):
            f = (u + i * 0.25) % 1
            x = 1200 - f * 2323
            y = -672 + 751 * f + 200 * sin(17 * i)
            line(
                x,
                y,
                x + 420,
                y - 135,
                grad(x, y, x + 420, y - 135, ivory, "00fffcde"),
                2.5,
            )
            sparkle(x, y, 16)
    else:
        for j in range(29):
            x = -1274 + j * 89 + u * 283
            h = arc(x) + 85 + 98 * sin(j * 47)
            with local(x, h + 425, 6 * sin(u * 6 + x * 0.006)):
                pine(0, 0, 478, "050e16")
                curve([(0, -471), (-29, -227, -54, -93)], "304652", 2)
        for i in range(74):
            x = -985 + ((i * 121.7 + u * 287) % 2000)
            y = arc(x) + 133 + 222 * sin(i * 719 + u * 2)
            ray(x, y, 14 + 17 * sin(i + u * 6) ** 2, "f9d24c", 0.5)
            dot(x, y, 2.3, ivory)


def needle(u):
    studio(u, indigo)
    band(0, 646, vert(0, 550, "0d1e33", "0b3852"))
    for i in range(-10, 11):
        x = i * 174 + 127 * u
        with local(x, arc(x) + 163, degrees(atan(x * 0.0003))):
            flower(0, 0, 127, 8, 4 * i, ("e72e30", "f27629", "9d142c"), ivory)
            for j in range(19):
                with local(0, 0, 360 * j / 19):
                    line(0, 104, 0, 141, gold, 4)
                    line(-4, 103, -4, 141, "e93e39", 3)
            flower(87, 276, 128, 8, 4 * i, ("d8bb4c", "2bbaa7", "1b6d79"), gold)
    t = sin(5 * u)
    x = -451 + 886 * u
    y = 284 * t + 106
    curve(
        [(-1006, arc(1006) + 86), (-118, -323, -422, -452 + 236 * t, x + 152, y - 280)],
        "f4473a",
        6,
    )
    line(x, y, x + 152, y - 280, horiz(x, x + 151, *pearl), 11)
    oval(x + 154, y - 282, 10, 15, ivory, 4)


def kite(u):
    sky("123b65", "51aaba", "ffe699")
    clouds(u * 2, 26)
    mountains(u, 3, 121)
    band(148, 540, vert(96, 460, "284e5b", "102239"))
    for j in range(3):
        x = -894 + j * 656 + 516 * u
        y = arc(x) + 53 + 55 * sin(u * 7 + j)
        with local(x, y, 15 * sin(6 * u + j), 1.03 if j == 1 else 0.68):
            for d in [-1, 1]:
                with local(0, 0, 0, d, 1):
                    curve(
                        [(66, 254), (112, 358, 277 * sin(6 * u), 460, 121, 784)],
                        "ffcd52",
                        7,
                    )
                    poly(
                        [
                            (0, 36),
                            (70, -15, 214, -69, 329, -106),
                            (227, -31, 300, 81, 172, 177),
                            (16, 227),
                            (130, 306),
                            (57, 312),
                            (0, 259),
                        ],
                        "141a2d",
                    )
                    poly(
                        [
                            (28, 68),
                            (96, 14, 236, -47, 292, -81),
                            (207, -14, 268, 62, 152, 152),
                            (39, 185),
                        ],
                        red,
                    )
                    for i in range(5):
                        line(
                            97 + i * 38, 42 - i * 21, 54 + i * 31, 169 - i * 17, gold, 5
                        )
                    flower(156, 58, 67, 7, 0, ("15a0af", "0d424e"), ivory)
            oval(0, 111, 61, 134, ink)
            oval(0, 132, 47, 92, ivory)
            for d in [-1, 1]:
                ball(25 * d, 20, 15)
            poly([(-12, 21), (0, 54), (12, 21)], gold)
            curve([(0, 144), (-100, 420, -347, 439, -295, 756)], ivory, 2.6)


def ring(u):
    studio(u, indigo)
    band(0, 614, vert(0, 514, "56291f", "921812", "3b0e14"))
    for j in range(-2, 3):
        x = j * 615 + 131 * u
        with local(x, arc(x) + 219, 17 * sin(6 * u + j)):
            for i in range(16):
                with local(0, 0, i * 22.5):
                    oval(0, -130, 34, 82, radial(-14, -126, 91, *brass))
            ball(0, 0, 139)
            for d in [-1, 1]:
                with local(0, 0, 0, d, 1):
                    poly(
                        [
                            (0, 13),
                            (20, -87, 107, -15, 109, -69),
                            (106, -26, 89, 27, 14, 28),
                        ],
                        "562b17",
                    )
                    ball(59, 3, 22)
                    curve([(9, 61), (108, 91, 87, 39, 119, 51)], ink, 7)
            with local(0, 81, 26 * sin(7 * u + j)):
                oval(0, 135, 145, 146, vert(-11, 277, *brass), 38)
                oval(0, 135, 145, 146, ivory, 3)
            ball(0, 91, 51)
