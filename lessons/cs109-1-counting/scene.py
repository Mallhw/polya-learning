"""Counting: the step rule, n factorial, n choose k, and stars with dividers."""
from manim import *

from polya.scene import PolyaScene


def slot_row(n, size=1.0, buff=0.3, color=GREY_B):
    row = VGroup(*[Square(side_length=size, stroke_color=color, stroke_width=3)
                   for _ in range(n)])
    return row.arrange(RIGHT, buff=buff)


class Lesson(PolyaScene):
    def construct(self):
        self.hook_and_step()
        self.perms()
        self.choose()
        self.dividers()
        self.outro()

    # ------------------------------------------------------------------ beats 1 and 2
    def hook_and_step(self):
        title = Tex("A password: 4 lowercase letters").scale(0.95).to_edge(UP, buff=0.55)
        slots = slot_row(4, size=1.25, buff=0.35).shift(UP * 0.9)
        letters = VGroup(*[Tex(r"\texttt{" + c + "}", color=BLUE).scale(1.7).move_to(s)
                           for c, s in zip("java", slots)])
        ask = Tex("How many passwords?").scale(0.9).shift(DOWN * 0.75)
        options = VGroup(*[Tex(t, color=YELLOW).scale(0.95)
                           for t in ("10,000", "100,000", "500,000")])
        options.arrange(RIGHT, buff=1.1).shift(DOWN * 2.0)
        guess = Tex("Guess first.", color=GREY_A).scale(0.7).to_edge(DOWN, buff=0.55)

        with self.beat("hook", words=30) as b:
            self.play(Write(title), run_time=b.t(0.10))
            self.play(LaggedStart(*[Create(s) for s in slots], lag_ratio=0.2),
                      run_time=b.t(0.10))
            self.play(LaggedStart(*[FadeIn(l, shift=DOWN * 0.2) for l in letters],
                                  lag_ratio=0.25), run_time=b.t(0.10))
            self.play(FadeIn(ask, shift=UP * 0.2), run_time=b.t(0.08))
            self.wait(b.t(0.20))
            for o in options:
                self.play(FadeIn(o, shift=UP * 0.2), run_time=b.t(0.07))
                self.wait(b.t(0.03))
            self.play(FadeIn(guess), run_time=b.t(0.05))

        # the slots shrink to the top; a tree of choices grows underneath
        top = VGroup(slots, letters)
        root = Dot([0, 1.45, 0], radius=0.08, color=WHITE)
        xs1 = (-4.2, 0.0, 4.2)
        level1 = VGroup(*[Dot([x, 0.1, 0], radius=0.08, color=BLUE) for x in xs1])
        edges1 = VGroup(*[Line(root.get_center(), d.get_center(), color=BLUE, stroke_width=3,
                               buff=0.1) for d in level1])
        tags1 = VGroup(*[Tex(r"\texttt{" + c + "}", color=BLUE).scale(0.8).next_to(d, side, buff=0.18)
                         for c, d, side in zip("amz", level1, (LEFT, LEFT, RIGHT))])
        dots1 = VGroup(*[MathTex(r"\cdots", color=GREY_B).scale(0.9).move_to([x, 0.1, 0])
                         for x in (-2.1, 2.1)])
        n1 = MathTex("26", color=BLUE).scale(0.9).move_to([-5.9, 0.75, 0])
        level2, edges2 = VGroup(), VGroup()
        for x in xs1:
            for dx in (-1.0, 0.0, 1.0):
                d = Dot([x + dx, -1.2, 0], radius=0.06, color=YELLOW)
                level2.add(d)
                edges2.add(Line([x, 0.1, 0], d.get_center(), color=YELLOW, stroke_width=2.5,
                                buff=0.1))
        n2 = MathTex(r"\times\, 26", color=YELLOW).scale(0.9).move_to([-5.9, -0.6, 0])
        product = MathTex("26", r"\times", "26", r"\times", "26", r"\times", "26", "=",
                          "456{,}976").scale(1.15).move_to(DOWN * 2.55)
        product[0].set_color(BLUE)
        product[2].set_color(YELLOW)
        product[-1].set_color(GREEN)
        rule = Tex("step rule: multiply", color=GREY_A).scale(0.7)
        rule.next_to(product, DOWN, buff=0.3)

        with self.beat("step", words=52) as b:
            self.play(FadeOut(ask), FadeOut(options), FadeOut(guess), FadeOut(title),
                      top.animate.scale(0.5).move_to(UP * 3.0), run_time=b.t(0.07))
            self.wait(b.t(0.06))
            # "the first letter has twenty six options"
            self.play(FadeIn(root), LaggedStart(*[Create(e) for e in edges1], lag_ratio=0.2),
                      FadeIn(level1), FadeIn(tags1), FadeIn(dots1), FadeIn(n1),
                      run_time=b.t(0.12))
            self.wait(b.t(0.08))
            # "for each of those, twenty six more"
            self.play(LaggedStart(*[Create(e) for e in edges2], lag_ratio=0.08),
                      FadeIn(level2), FadeIn(n2), run_time=b.t(0.14))
            self.wait(b.t(0.16))
            # "multiply the options at every step"
            self.play(Write(product[:-2]), FadeIn(rule), run_time=b.t(0.12))
            self.wait(b.t(0.04))
            self.play(FadeIn(product[-2:], shift=LEFT * 0.2), run_time=b.t(0.06))
            self.wait(b.t(0.07))
            self.play(*[FadeOut(m) for m in (top, root, level1, edges1, tags1, dots1, n1,
                                             level2, edges2, n2, product, rule)],
                      run_time=b.t(0.05))

    # ------------------------------------------------------------------ beat 3
    def perms(self):
        title = Tex("Order 4 different letters").scale(0.95).to_edge(UP, buff=0.55)
        slots = slot_row(4, size=1.2, buff=0.9).shift(UP * 0.2)
        tiles = VGroup(*[Tex(c, color=BLUE).scale(1.5) for c in "ABCD"])
        tiles.arrange(RIGHT, buff=0.7).shift(UP * 1.9)
        order = (2, 0, 3, 1)  # which tile lands in each slot: C A D B
        counts = VGroup(*[MathTex(str(k), color=YELLOW).scale(1.3).next_to(s, DOWN, buff=0.35)
                          for k, s in zip((4, 3, 2, 1), slots)])
        times = VGroup(*[MathTex(r"\times").scale(1.0).move_to(
            (counts[i].get_center() + counts[i + 1].get_center()) / 2) for i in range(3)])
        total = MathTex("= 24", color=GREEN).scale(1.3).next_to(counts[-1], RIGHT, buff=0.55)
        general = Tex("$n$ different things:\\quad ", "$n!$", " orders").scale(0.95)
        general[1].set_color(YELLOW)
        general.shift(DOWN * 2.7)

        with self.beat("perms", words=38) as b:
            self.play(Write(title), FadeIn(tiles, shift=DOWN * 0.2),
                      LaggedStart(*[Create(s) for s in slots], lag_ratio=0.15),
                      run_time=b.t(0.12))
            self.wait(b.t(0.06))
            # "four choices for the first spot, then three, then two, then one"
            for i, share in zip(range(4), (0.12, 0.06, 0.05, 0.05)):
                anims = [tiles[order[i]].animate.move_to(slots[i]), FadeIn(counts[i])]
                if i:
                    anims.append(FadeIn(times[i - 1]))
                self.play(*anims, run_time=b.t(share))
            self.wait(b.t(0.05))
            self.play(FadeIn(total, shift=LEFT * 0.2), run_time=b.t(0.07))
            self.wait(b.t(0.12))
            self.play(Write(general), run_time=b.t(0.12))
            self.wait(b.t(0.10))
            self.play(*[FadeOut(m) for m in (title, slots, tiles, counts, times, total,
                                             general)], run_time=b.t(0.05))

    # ------------------------------------------------------------------ beat 4
    def choose(self):
        title = Tex("Pick 2 of 4: order does not matter").scale(0.95).to_edge(UP, buff=0.55)
        teams = ("AB", "AC", "AD", "BC", "BD", "CD")
        top = VGroup(*[Tex(t, color=BLUE).scale(1.2) for t in teams])
        top.arrange(RIGHT, buff=0.85).shift(UP * 1.35)
        bottom = VGroup(*[Tex(t[::-1], color=RED).scale(1.2).move_to(m).shift(DOWN * 1.1)
                          for t, m in zip(teams, top)])
        count12 = MathTex(r"4 \times 3 = 12").scale(1.15).shift(DOWN * 1.3)
        boxes = VGroup(*[SurroundingRectangle(VGroup(a, c), color=YELLOW, buff=0.18,
                                              stroke_width=2.5, corner_radius=0.12)
                         for a, c in zip(top, bottom)])
        count6 = MathTex(r"12 \div 2 = 6", color=GREEN).scale(1.15).move_to(count12)
        formula = MathTex(r"\binom{4}{2}", "=", r"\frac{4!}{2!\,2!}", "= 6").scale(1.05)
        formula[0].set_color(YELLOW)
        formula.shift(DOWN * 2.6)

        with self.beat("choose", words=52) as b:
            self.play(Write(title), run_time=b.t(0.08))
            self.wait(b.t(0.08))
            # "ordered picks give four times three, which is twelve"
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.15) for m in [*top, *bottom]],
                                  lag_ratio=0.1), run_time=b.t(0.14))
            self.play(Write(count12), run_time=b.t(0.08))
            self.wait(b.t(0.04))
            # "A B and B A are the same team"
            self.play(Create(boxes[0]), run_time=b.t(0.06))
            self.wait(b.t(0.06))
            self.play(LaggedStart(*[Create(x) for x in boxes[1:]], lag_ratio=0.15),
                      run_time=b.t(0.08))
            self.wait(b.t(0.04))
            # "divide by two, and you get six"
            self.play(bottom.animate.set_opacity(0.25),
                      ReplacementTransform(count12, count6), run_time=b.t(0.10))
            self.wait(b.t(0.05))
            self.play(Write(formula), run_time=b.t(0.10))
            self.wait(b.t(0.04))
            self.play(*[FadeOut(m) for m in (title, top, bottom, boxes, count6, formula)],
                      run_time=b.t(0.05))

    # ------------------------------------------------------------------ beat 5
    def dividers(self):
        title = Tex("3 identical requests, 3 servers").scale(0.95).to_edge(UP, buff=0.55)
        xs = [-3.2, -1.6, 0.0, 1.6, 3.2]
        y = 0.9

        def at(i):
            return [xs[i], y, 0]

        stars = VGroup(*[Star(outer_radius=0.42, color=YELLOW, fill_opacity=1, stroke_width=0)
                         for _ in range(3)])
        bars = VGroup(*[Line(UP * 0.62, DOWN * 0.62, color=BLUE, stroke_width=9)
                        for _ in range(2)])
        # first row:  * * | * |   (loads 2, 1, 0)
        for s, i in zip(stars, (0, 1, 3)):
            s.move_to(at(i))
        for d, i in zip(bars, (2, 4)):
            d.move_to(at(i))
        loads = MathTex("2", ",", "1", ",", "0").scale(1.2).move_to([0, y - 1.35, 0])
        loads2 = MathTex("1", ",", "1", ",", "1").scale(1.2).move_to(loads)
        loads_tag = Tex("requests per server:", color=GREY_A).scale(0.7)
        loads_tag.next_to(loads, LEFT, buff=0.5)
        marks = VGroup(*[Square(side_length=1.3, stroke_color=GREY_B, stroke_width=2)
                         .move_to(at(i)) for i in range(5)])
        formula = MathTex(r"\binom{5}{2}", "= 10").scale(1.25).move_to(DOWN * 2.45)
        formula[0].set_color(BLUE)
        formula[1].set_color(GREEN)

        with self.beat("dividers", words=51) as b:
            self.play(Write(title), run_time=b.t(0.08))
            self.wait(b.t(0.12))
            # "draw the requests as stars"
            self.play(LaggedStart(*[FadeIn(s, scale=0.5) for s in stars], lag_ratio=0.2),
                      run_time=b.t(0.08))
            self.wait(b.t(0.03))
            # "split the servers with two dividers"
            self.play(LaggedStart(*[Create(d) for d in bars], lag_ratio=0.3),
                      FadeIn(loads_tag), FadeIn(loads), run_time=b.t(0.10))
            self.wait(b.t(0.04))
            # "every row of those five symbols is one outcome":  * | * | *
            self.play(stars[1].animate.move_to(at(2)), stars[2].animate.move_to(at(4)),
                      bars[0].animate.move_to(at(1)), bars[1].animate.move_to(at(3)),
                      ReplacementTransform(loads, loads2), run_time=b.t(0.10))
            self.wait(b.t(0.06))
            # "choose which two of the five positions hold dividers"
            self.play(LaggedStart(*[Create(m) for m in marks], lag_ratio=0.1),
                      run_time=b.t(0.08))
            self.play(marks[1].animate.set_stroke(BLUE, width=5),
                      marks[3].animate.set_stroke(BLUE, width=5), run_time=b.t(0.06))
            self.wait(b.t(0.04))
            self.play(Write(formula), run_time=b.t(0.10))
            self.wait(b.t(0.05))
            self.play(*[FadeOut(m) for m in (title, stars, bars, loads2, loads_tag, marks,
                                             formula)], run_time=b.t(0.05))

    # ------------------------------------------------------------------ beat 6
    def outro(self):
        rows = VGroup(
            VGroup(Tex("multiply the steps").scale(0.85),
                   MathTex(r"n_1 \times n_2 \times \cdots", color=BLUE).scale(0.95)),
            VGroup(Tex("divide out order you don't need").scale(0.85),
                   MathTex(r"\binom{n}{k} = \frac{n!}{k!\,(n-k)!}", color=YELLOW).scale(0.85)),
            VGroup(Tex("subtract the overlap").scale(0.85),
                   MathTex(r"|A| + |B| - |A \cap B|", color=RED).scale(0.95)),
        )
        for row in rows:
            row.arrange(RIGHT, buff=0.6)
        rows.arrange(DOWN, buff=0.75, aligned_edge=LEFT).shift(UP * 0.6)
        for row in rows:  # line the formula column up
            row[1].set_x(rows.get_left()[0] + 6.6, direction=LEFT)
        rows.move_to(UP * 0.6)
        end = Tex("Now try the problems.").scale(0.9).to_edge(DOWN, buff=0.6)

        with self.beat("outro", words=28) as b:
            self.play(FadeIn(rows[0], shift=LEFT * 0.2), run_time=b.t(0.10))
            self.wait(b.t(0.08))
            self.play(FadeIn(rows[1], shift=LEFT * 0.2), run_time=b.t(0.10))
            self.wait(b.t(0.20))
            self.play(FadeIn(rows[2], shift=LEFT * 0.2), run_time=b.t(0.10))
            self.wait(b.t(0.20))
            self.play(FadeIn(end, shift=UP * 0.2), run_time=b.t(0.08))
