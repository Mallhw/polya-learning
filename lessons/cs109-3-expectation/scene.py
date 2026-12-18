"""Expectation and variance: a three-payout game, its balance point, indicators, spread."""
from manim import *

from polya.scene import PolyaScene

# the game used through the whole video: payout -> probability
GAME = [(0, 0.5, r"\tfrac{1}{2}"), (2, 0.3, r"\tfrac{3}{10}"), (10, 0.2, r"\tfrac{1}{5}")]
MEAN = 2.6  # 0(1/2) + 2(3/10) + 10(1/5)


def pivot_at(point, size=0.3):
    """A yellow triangle whose tip touches `point` from below (the seesaw's pivot)."""
    tri = Polygon([0, 0, 0], [-size, -1.6 * size, 0], [size, -1.6 * size, 0],
                  color=YELLOW, fill_color=YELLOW, fill_opacity=1, stroke_width=0)
    return tri.shift(point)


def small_plot(x0, y0, bars, unit=0.5, height=2.4):
    """A small PMF on a plank: returns (plank, bars, tick labels, x-coordinate function)."""
    def x(v):
        return x0 + unit * v

    plank = Line([x(0) - 0.35, y0, 0], [x(10) + 0.35, y0, 0], color=GREY_A, stroke_width=4)
    rects = VGroup(*[
        Rectangle(width=0.35, height=height * p, stroke_color=BLUE, stroke_width=2,
                  fill_color=BLUE, fill_opacity=0.6).move_to([x(v), y0 + height * p / 2, 0])
        for v, p in bars])
    ticks = VGroup(*[MathTex(str(v), color=GREY_A).scale(0.55).move_to([x(v), y0 - 0.3, 0])
                     for v in (0, 10)])
    return plank, rects, ticks, x


class Lesson(PolyaScene):
    def construct(self):
        self.hook_and_balance()
        self.lotus()
        self.linearity_and_indicators()
        self.spread_and_variance()

    # ------------------------------------------------------------------ beats 1 and 2
    def hook_and_balance(self):
        title = Tex("One play of a game").scale(0.95).to_edge(UP, buff=0.55)
        cards, payouts, probs, words = VGroup(), VGroup(), VGroup(), VGroup()
        for (value, _, frac), cx in zip(GAME, (-4.2, 0, 4.2)):
            card = RoundedRectangle(width=3.0, height=3.6, corner_radius=0.2, stroke_color=BLUE,
                                    stroke_width=2, fill_color=BLUE, fill_opacity=0.12)
            card.move_to([cx, 0.35, 0])
            payouts.add(MathTex(rf"\${value}").scale(1.8).move_to(card).shift(UP * 0.95))
            words.add(Tex("with probability", color=GREY_A).scale(0.6).move_to(card).shift(DOWN * 0.05))
            probs.add(MathTex(frac.replace("tfrac", "frac"), color=BLUE).scale(0.9)
                      .move_to(card).shift(DOWN * 1.0))
            cards.add(card)
        guess = Tex("Guess: average winnings per play?").scale(0.85).to_edge(DOWN, buff=0.7)

        with self.beat("hook", words=37) as b:
            self.play(Write(title), run_time=b.t(0.06))
            for i, share in enumerate((0.13, 0.17, 0.14)):  # one card per payout as it is named
                self.play(FadeIn(cards[i], shift=UP * 0.2), FadeIn(payouts[i]), FadeIn(words[i]),
                          FadeIn(probs[i]), run_time=b.t(share * 0.5))
                self.wait(b.t(share * 0.5))
            self.wait(b.t(0.08))
            self.play(FadeIn(guess, shift=UP * 0.2), run_time=b.t(0.07))

        # the same three outcomes as bars on a plank: x = payout, height = probability
        x0, unit, py, h = -5.0, 1.0, -1.3, 5.0

        def bx(v):
            return x0 + unit * v

        plank = Line([bx(0) - 0.7, py, 0], [bx(10) + 0.7, py, 0], color=GREY_A, stroke_width=5)
        bars, ticks, tops = VGroup(), VGroup(), VGroup()
        for value, p, frac in GAME:
            bar = Rectangle(width=0.7, height=h * p, stroke_color=BLUE, stroke_width=2,
                            fill_color=BLUE, fill_opacity=0.6)
            bar.move_to([bx(value), py + h * p / 2, 0])
            bars.add(bar)
            ticks.add(MathTex(rf"\${value}").scale(0.7).move_to([bx(value), py - 0.38, 0]))
            tops.add(MathTex(frac, color=BLUE).scale(0.95).next_to(bar, UP, buff=0.15))
        formula = MathTex("0", r"\cdot", r"\tfrac{1}{2}", "+", "2", r"\cdot", r"\tfrac{3}{10}",
                          "+", "10", r"\cdot", r"\tfrac{1}{5}", "=", r"\$2.60").scale(1.15)
        formula.move_to([0.6, 2.9, 0])
        formula[-1].set_color(YELLOW)
        for i in (2, 6, 10):
            formula[i].set_color(BLUE)
        pivot = pivot_at([bx(5), py, 0], 0.24)
        mean_label = MathTex("E[X] = 2.60", color=YELLOW).scale(0.85)
        mean_label.next_to(pivot_at([bx(MEAN), py, 0], 0.24), RIGHT, buff=0.25).shift(DOWN * 0.2)
        seesaw = VGroup(plank, bars, ticks, tops)
        tilt = 0.08  # radians; the left side is heavier when the pivot sits at 5

        with self.beat("balance", words=39) as b:
            self.play(FadeOut(title), FadeOut(guess), FadeOut(cards), FadeOut(words),
                      Create(plank),
                      *[ReplacementTransform(payouts[i], ticks[i]) for i in range(3)],
                      *[ReplacementTransform(probs[i], tops[i]) for i in range(3)],
                      *[GrowFromEdge(bar, DOWN) for bar in bars], run_time=b.t(0.14))
            self.wait(b.t(0.06))
            self.play(Write(formula[0:3]), run_time=b.t(0.09))
            self.play(Write(formula[3:7]), run_time=b.t(0.10))
            self.play(Write(formula[7:11]), run_time=b.t(0.10))
            self.play(Write(formula[11:]), run_time=b.t(0.08))
            self.wait(b.t(0.05))
            self.play(FadeIn(pivot, shift=UP * 0.2), run_time=b.t(0.04))
            self.play(Rotate(seesaw, angle=tilt, about_point=[bx(5), py, 0]), run_time=b.t(0.06))
            self.play(Rotate(seesaw, angle=-tilt, about_point=[bx(5), py, 0]),
                      pivot.animate.shift(LEFT * unit * (5 - MEAN)), run_time=b.t(0.10))
            self.play(FadeIn(mean_label, shift=UP * 0.15), run_time=b.t(0.05))
            self.wait(b.t(0.06))
            self.play(*[FadeOut(m) for m in (seesaw, formula, pivot, mean_label)],
                      run_time=b.t(0.05))

    # ------------------------------------------------------------------ beat 3
    def lotus(self):
        cols = (-0.6, 1.9, 4.4)
        rows = {"x": 2.9, "sq": 1.8, "p": 0.6}
        head_x = MathTex("x").scale(1.1).move_to([-4.0, rows["x"], 0])
        head_sq = MathTex("x^2", color=YELLOW).scale(1.1).move_to([-4.0, rows["sq"], 0])
        head_p = MathTex("P(X = x)", color=BLUE).scale(0.9).move_to([-4.0, rows["p"], 0])
        xs = VGroup(*[MathTex(str(v)).scale(1.1).move_to([c, rows["x"], 0])
                      for (v, _, _), c in zip(GAME, cols)])
        sqs = VGroup(*[MathTex(str(v * v), color=YELLOW).scale(1.1).move_to([c, rows["sq"], 0])
                       for (v, _, _), c in zip(GAME, cols)])
        ps = VGroup(*[MathTex(f.replace("tfrac", "frac"), color=BLUE).scale(0.8)
                      .move_to([c, rows["p"], 0]) for (_, _, f), c in zip(GAME, cols)])
        rule = Line([-5.4, 2.35, 0], [5.4, 2.35, 0], color=GREY_B, stroke_width=1.5)
        total = MathTex("E[X^2]", "=", "0", r"\cdot", r"\tfrac{1}{2}", "+", "4", r"\cdot",
                        r"\tfrac{3}{10}", "+", "100", r"\cdot", r"\tfrac{1}{5}", "=", "21.2")
        total.scale(1.05).move_to([0, -1.2, 0])
        for i in (2, 6, 10, 14):
            total[i].set_color(YELLOW)
        for i in (4, 8, 12):
            total[i].set_color(BLUE)
        wrong = MathTex("E[X^2]", r"\;\neq\;", "(E[X])^2", "=", "2.6^2", "=", "6.76")
        wrong.scale(1.05).move_to([0, -2.7, 0])
        wrong[1].set_color(RED)
        wrong[-1].set_color(RED)

        with self.beat("lotus", words=39) as b:
            self.play(FadeIn(head_x), FadeIn(xs), FadeIn(head_p), FadeIn(ps), Create(rule),
                      run_time=b.t(0.08))
            self.wait(b.t(0.04))
            self.play(FadeIn(head_sq), *[TransformFromCopy(xs[i], sqs[i]) for i in range(3)],
                      run_time=b.t(0.12))
            self.wait(b.t(0.06))
            self.play(Write(total[:13]), run_time=b.t(0.14))
            self.play(Write(total[13:]), run_time=b.t(0.06))
            self.wait(b.t(0.04))
            self.play(Write(wrong), run_time=b.t(0.14))
            self.wait(b.t(0.22))
            self.play(*[FadeOut(m) for m in (head_x, head_sq, head_p, xs, sqs, ps, rule, total,
                                             wrong)], run_time=b.t(0.05))

    # ------------------------------------------------------------------ beats 4 and 5
    def linearity_and_indicators(self):
        law = MathTex("E[X + Y]", "=", "E[X]", "+", "E[Y]").scale(1.5).move_to(UP * 0.9)
        note = Tex("even when $X$ and $Y$ are dependent", color=YELLOW).scale(0.9)
        note.next_to(law, DOWN, buff=0.6)
        top = VGroup(law.copy().scale(0.55), note.copy().scale(0.8)).arrange(RIGHT, buff=0.6)
        top.to_edge(UP, buff=0.45)

        bucket_x = (-3.6, 0.0, 3.6)
        buckets = VGroup()
        for cx in bucket_x:  # open-topped boxes
            box = VMobject(color=BLUE, stroke_width=5)
            box.set_points_as_corners([[cx - 0.8, 1.0, 0], [cx - 0.8, -0.4, 0],
                                       [cx + 0.8, -0.4, 0], [cx + 0.8, 1.0, 0]])
            buckets.add(box)
        keys = VGroup(*[Circle(radius=0.24, color=YELLOW, fill_color=YELLOW, fill_opacity=0.9,
                               stroke_width=0).move_to([kx, 2.0, 0]) for kx in (-0.9, 0, 0.9)])
        question = Tex("How many buckets stay empty, on average?").scale(0.85)
        question.move_to([0, -2.2, 0])

        with self.beat("linearity", words=33) as b:
            self.wait(b.t(0.08))
            self.play(Write(law), run_time=b.t(0.20))
            self.wait(b.t(0.15))
            self.play(FadeIn(note, shift=UP * 0.2), run_time=b.t(0.07))
            self.wait(b.t(0.08))
            self.play(Transform(law, top[0]), Transform(note, top[1]), run_time=b.t(0.08))
            self.play(Create(buckets), FadeIn(keys, shift=DOWN * 0.2), run_time=b.t(0.10))
            self.wait(b.t(0.06))
            self.play(FadeIn(question, shift=UP * 0.2), run_time=b.t(0.07))

        # one possible outcome: two keys share bucket 1, one lands in bucket 3
        landing = ([-3.9, -0.12, 0], [-3.3, -0.12, 0], [3.6, -0.12, 0])
        flags = VGroup(
            MathTex("I_1 = 0").scale(0.95).move_to([bucket_x[0], -1.05, 0]),
            MathTex("I_2 = 1", color=YELLOW).scale(0.95).move_to([bucket_x[1], -1.05, 0]),
            MathTex("I_3 = 0").scale(0.95).move_to([bucket_x[2], -1.05, 0]))
        each = MathTex(r"E[I_j]", "=", r"P(\text{bucket } j \text{ empty})", "=",
                       r"\left(\tfrac{2}{3}\right)^{3}", "=", r"\tfrac{8}{27}").scale(0.95)
        each.move_to([0, -2.15, 0])
        each[-1].set_color(YELLOW)
        total = MathTex(r"E[I_1 + I_2 + I_3]", "=", r"3 \cdot \tfrac{8}{27}", "=",
                        r"\tfrac{8}{9}").scale(1.05)
        total.move_to([0, -3.25, 0])
        total[-1].set_color(YELLOW)

        with self.beat("indicators", words=39) as b:
            self.play(FadeOut(question), *[k.animate.move_to(p) for k, p in zip(keys, landing)],
                      run_time=b.t(0.10))
            self.play(FadeIn(flags, shift=UP * 0.15), run_time=b.t(0.10))
            self.wait(b.t(0.14))
            self.play(Write(each), run_time=b.t(0.20))
            self.wait(b.t(0.16))
            self.play(Write(total), run_time=b.t(0.14))
            self.wait(b.t(0.08))
            self.play(*[FadeOut(m) for m in (law, note, buckets, keys, flags, each, total)],
                      run_time=b.t(0.05))

    # ------------------------------------------------------------------ beats 6 and 7
    def spread_and_variance(self):
        py, h = -0.9, 2.4
        plank_a, bars_a, ticks_a, xa = small_plot(-6.2, py, [(v, p) for v, p, _ in GAME], height=h)
        plank_b, bars_b, ticks_b, xb = small_plot(1.2, py, [(MEAN, 1.0)], height=h)
        name_a = Tex("our game").scale(0.75).move_to([xa(5), 2.3, 0])
        name_b = Tex(r"always \$2.60").scale(0.75).move_to([xb(5), 2.3, 0])
        pivot_a, pivot_b = pivot_at([xa(MEAN), py, 0], 0.2), pivot_at([xb(MEAN), py, 0], 0.2)
        mean_a = Tex("mean 2.6", color=YELLOW).scale(0.6).next_to(pivot_a, DOWN, buff=0.12)
        mean_b = Tex("mean 2.6", color=YELLOW).scale(0.6).next_to(pivot_b, DOWN, buff=0.12)
        plot_a = VGroup(plank_a, bars_a, ticks_a, pivot_a, mean_a, name_a)
        plot_b = VGroup(plank_b, bars_b, ticks_b, pivot_b, mean_b, name_b)

        # distance of each outcome from the mean, drawn just above its bar
        post = DashedLine([xa(MEAN), py, 0], [xa(MEAN), py + 1.75, 0], color=YELLOW,
                          stroke_width=2, dash_length=0.08)
        reaches = VGroup(*[
            Line([xa(MEAN), py + h * p + 0.22, 0], [xa(v), py + h * p + 0.22, 0], color=YELLOW,
                 stroke_width=4) for v, p, _ in GAME])
        define = MathTex(r"\mathrm{Var}(X)", "=", r"E\big[(X - \mu)^2\big]").scale(1.05)
        define.move_to([0, -2.75, 0])
        define[2].set_color(YELLOW)

        with self.beat("spread", words=29) as b:
            self.play(FadeIn(plot_a, shift=UP * 0.2), run_time=b.t(0.12))
            self.wait(b.t(0.08))
            self.play(FadeIn(plot_b, shift=UP * 0.2), run_time=b.t(0.12))
            self.wait(b.t(0.28))
            self.play(Create(post), *[Create(r) for r in reaches], run_time=b.t(0.12))
            self.play(Write(define), run_time=b.t(0.14))

        cx = 3.3
        short = MathTex(r"\mathrm{Var}(X)", "=", "E[X^2]", "-", "(E[X])^2").scale(0.95)
        short.move_to([cx, 1.7, 0])
        nums = MathTex("=", "21.2", "-", "6.76", "=", "14.44").scale(0.95)
        nums.move_to([cx, 0.6, 0])
        nums[-1].set_color(YELLOW)
        sd = MathTex(r"\mathrm{SD}(X)", "=", r"\sqrt{14.44}", "=", r"\$3.80").scale(0.95)
        sd.move_to([cx, -0.7, 0])
        sd[-1].set_color(YELLOW)
        outro = Tex("Now try the problems.").scale(0.9).to_edge(DOWN, buff=0.5)

        with self.beat("variance", words=32) as b:
            self.play(FadeOut(plot_b), FadeOut(define), run_time=b.t(0.06))
            self.play(Write(short), run_time=b.t(0.20))
            self.wait(b.t(0.14))
            self.play(Write(nums), run_time=b.t(0.16))
            self.wait(b.t(0.04))
            self.play(Write(sd), run_time=b.t(0.16))
            self.wait(b.t(0.08))
            self.play(FadeIn(outro, shift=UP * 0.2), run_time=b.t(0.06))
