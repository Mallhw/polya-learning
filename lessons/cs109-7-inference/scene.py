"""Inference and sampling: averages turn into a bell, the bell narrows like one over
root n, a belief about a coin sharpens with each flip, and the bootstrap."""
import math

import numpy as np
from manim import *
from scipy import stats

from polya.scene import PolyaScene

# the dice pictures share one number line: face value v sits at x = (v - 3.5) * UNIT
UNIT, Y0, H = 1.5, -2.3, 3.2
DIE_SD = math.sqrt(35 / 12)  # standard deviation of one fair die roll


def average_pmf(n):
    """Exact distribution of the average of n fair dice: (values, heights scaled to 1)."""
    pmf = np.ones(1)
    for _ in range(n):
        pmf = np.convolve(pmf, np.ones(6) / 6)
    return np.arange(n, 6 * n + 1) / n, pmf / pmf.max()


def histogram(n):
    """The distribution of the average of n dice as one filled step outline."""
    values, heights = average_pmf(n)
    keep = heights > 0.004
    values, heights = values[keep], heights[keep]
    half = 0.5 / n
    points = [[(values[0] - half - 3.5) * UNIT, Y0, 0]]
    for v, h in zip(values, heights):
        points.append([(v - half - 3.5) * UNIT, Y0 + h * H, 0])
        points.append([(v + half - 3.5) * UNIT, Y0 + h * H, 0])
    points.append([(values[-1] + half - 3.5) * UNIT, Y0, 0])
    return Polygon(*points, stroke_color=BLUE, stroke_width=2, fill_color=BLUE,
                   fill_opacity=0.4)


def bell(n, colour):
    """Normal curve with the mean and standard error of the average of n dice."""
    width = DIE_SD / math.sqrt(n) * UNIT
    return FunctionGraph(lambda x: Y0 + H * math.exp(-0.5 * (x / width) ** 2),
                         x_range=[-3.6 * width, 3.6 * width, width / 12],
                         color=colour, stroke_width=4)


class Lesson(PolyaScene):
    def construct(self):
        self.dice()
        self.beta()
        self.bootstrap()
        self.pvalue()

    # ------------------------------------------------------------- beats 1, 2 and 3
    def dice(self):
        title = Tex("Average of 100 dice rolls").scale(0.95).to_edge(UP, buff=0.5)
        line = NumberLine(x_range=[1, 6, 1], length=5 * UNIT, color=GREY_B,
                          include_numbers=True, font_size=30)
        line.shift([0, Y0, 0] - line.n2p(3.5))  # put the line itself, not its numbers, at Y0
        bars = VGroup(*[
            Rectangle(width=UNIT * 0.9, height=H, stroke_color=BLUE, stroke_width=2,
                      fill_color=BLUE, fill_opacity=0.4)
            .move_to([(v - 3.5) * UNIT, Y0 + H / 2, 0]) for v in range(1, 7)])
        formula = MathTex(r"\bar{X} = \frac{X_1 + X_2 + \cdots + X_{100}}{100}").scale(0.8)
        formula.move_to(UP * 2.0)
        question = Tex("?", color=YELLOW).scale(4).move_to([0, Y0 + H / 2, 0])
        guess = Tex("Guess: what shape do the averages make?").scale(0.8)
        guess.to_edge(DOWN, buff=0.35)

        with self.beat("hook", words=40) as b:
            self.play(FadeIn(line), FadeIn(bars, shift=UP * 0.2, lag_ratio=0.1),
                      run_time=b.t(0.12))
            self.wait(b.t(0.10))
            self.play(Write(title), run_time=b.t(0.10))
            self.play(Write(formula), run_time=b.t(0.14))
            self.wait(b.t(0.22))
            self.play(bars.animate.set_opacity(0.12), FadeIn(question, scale=0.6),
                      FadeIn(guess, shift=UP * 0.2), run_time=b.t(0.10))

        def n_label(text):
            return MathTex(text).scale(1.0).move_to(UP * 2.0)

        label = n_label("n = 1")
        clt_title = Tex("Central limit theorem", color=YELLOW).scale(0.95)
        clt_title.to_edge(UP, buff=0.5)
        hist = histogram(2)
        curve = bell(30, YELLOW)
        normal = Tex(r"$\approx$ normal", color=YELLOW).scale(0.8).move_to([2.6, 0.2, 0])

        with self.beat("clt", words=48) as b:
            # "It is not flat. One roll is flat."
            self.play(FadeOut(question), FadeOut(guess), FadeOut(formula),
                      bars.animate.set_fill(opacity=0.4).set_stroke(opacity=1),
                      FadeIn(label), run_time=b.t(0.07))
            self.wait(b.t(0.10))
            # two rolls: a triangle
            self.play(ReplacementTransform(bars, hist), Transform(label, n_label("n = 2")),
                      run_time=b.t(0.08))
            self.wait(b.t(0.07))
            # five rolls: a rounded hill; thirty rolls: a bell
            self.play(Transform(hist, histogram(5)), Transform(label, n_label("n = 5")),
                      run_time=b.t(0.08))
            self.wait(b.t(0.04))
            self.play(Transform(hist, histogram(30)), Transform(label, n_label("n = 30")),
                      run_time=b.t(0.08))
            self.wait(b.t(0.04))
            self.play(Transform(title, clt_title), run_time=b.t(0.08))
            self.wait(b.t(0.10))
            self.play(Create(curve), FadeIn(normal), run_time=b.t(0.10))

        se_title = Tex("Standard error").scale(0.95).to_edge(UP, buff=0.5)
        se = MathTex(r"\frac{\sigma}{\sqrt{n}}", color=YELLOW).scale(1.5).move_to([4.6, 0.4, 0])
        wide = bell(25, GREY_B)
        wide_label = MathTex("n = 25", color=GREY_B).scale(0.75).move_to([-1.6, -0.6, 0])
        narrow_label = MathTex("n = 100", color=YELLOW).scale(0.75).move_to([1.35, 0.9, 0])
        rule = VGroup(MathTex(r"4 \times", r"\text{ the data}"),
                      MathTex(r"\tfrac{1}{2} \times", r"\text{ the error}"))
        rule.scale(0.8).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([-4.7, 0.6, 0])
        rule[0][0].set_color(BLUE)
        rule[1][0].set_color(YELLOW)

        with self.beat("stderr", words=38) as b:
            # "The bell also gets narrower."
            self.play(Transform(hist, histogram(100)), Transform(curve, bell(100, YELLOW)),
                      Transform(label, n_label("n = 100")), FadeOut(normal),
                      run_time=b.t(0.12))
            self.wait(b.t(0.03))
            self.play(Transform(title, se_title), run_time=b.t(0.10))
            self.wait(b.t(0.14))
            # "sigma, over the square root of n"
            self.play(Write(se), run_time=b.t(0.14))
            self.wait(b.t(0.12))
            # "to cut your error in half, you need four times as much data"
            self.play(Create(wide), FadeIn(wide_label), FadeOut(label), FadeIn(narrow_label),
                      run_time=b.t(0.10))
            self.play(FadeIn(rule, shift=UP * 0.2), run_time=b.t(0.08))
            self.wait(b.t(0.08))
            self.play(*[FadeOut(m) for m in (title, line, hist, curve, se, wide, wide_label,
                                             narrow_label, rule)], run_time=b.t(0.06))

    # ------------------------------------------------------------- beat 4
    def beta(self):
        axes = Axes(x_range=[0, 1, 0.5], y_range=[0, 9, 3], x_length=8, y_length=4.0,
                    axis_config={"color": GREY_B, "include_ticks": False, "tip_length": 0.2})
        axes.shift(DOWN * 0.9)
        ends = VGroup(MathTex("0").scale(0.7).next_to(axes.c2p(0, 0), DOWN, buff=0.2),
                      MathTex("1").scale(0.7).next_to(axes.c2p(1, 0), DOWN, buff=0.2))
        x_label = Tex("chance of heads").scale(0.65).next_to(axes.c2p(0.5, 0), DOWN, buff=0.25)
        y_label = Tex("belief").scale(0.65).next_to(axes.y_axis, UP, buff=0.15)

        def belief(h, t):
            dist = stats.beta(h + 1, t + 1)
            return axes.plot(lambda p: float(dist.pdf(p)), x_range=[0, 1, 0.004],
                             color=BLUE, stroke_width=5, use_smoothing=False)

        def counts(h, t):
            return Tex(f"{h} heads, {t} tails").scale(0.8).move_to([-3.4, 3.2, 0])

        curve, count = belief(0, 0), counts(0, 0)
        name = MathTex(r"\mathrm{Beta}(", "h + 1", ",\\ ", "t + 1", ")", color=YELLOW)
        name.scale(0.95).move_to([3.0, 3.2, 0])
        truth = DashedLine(axes.c2p(0.7, 0), axes.c2p(0.7, 9), color=GREY_A, stroke_width=2)

        with self.beat("beta", words=44) as b:
            self.play(Create(axes), FadeIn(ends), FadeIn(x_label), FadeIn(y_label),
                      run_time=b.t(0.10))
            self.wait(b.t(0.10))
            # "Start with a flat belief."
            self.play(Create(curve), FadeIn(count), run_time=b.t(0.08))
            self.wait(b.t(0.04))
            # the first few flips, one at a time
            for h, t in ((1, 0), (1, 1), (2, 1), (3, 1)):
                self.play(Transform(curve, belief(h, t)), Transform(count, counts(h, t)),
                          run_time=b.t(0.04))
            self.play(Write(name), run_time=b.t(0.10))
            self.wait(b.t(0.10))
            # "Every flip sharpens the curve around the truth."
            self.play(FadeIn(truth), run_time=b.t(0.03))
            for h, t in ((7, 3), (21, 9), (70, 30)):
                self.play(Transform(curve, belief(h, t)), Transform(count, counts(h, t)),
                          run_time=b.t(0.045))
            self.wait(b.t(0.05))
            self.play(*[FadeOut(m) for m in (axes, ends, x_label, y_label, curve, count,
                                             name, truth)], run_time=b.t(0.05))

    # ------------------------------------------------------------- beat 5
    def bootstrap(self):
        rng = np.random.default_rng(109)  # seeded so every render draws the same resamples
        data = [3, 7, 4, 9, 5, 8]
        size = 0.62

        def box(value, colour):
            square = Square(size, stroke_color=colour, stroke_width=2, fill_color=colour,
                            fill_opacity=0.2)
            return VGroup(square, MathTex(str(value)).scale(0.75).move_to(square))

        def row(values, colour, y):
            return VGroup(*[box(v, colour) for v in values]).arrange(RIGHT, buff=0.14).move_to(
                [0, y, 0])

        sample = row(data, BLUE, 2.9)
        sample_label = Tex("your data", color=BLUE).scale(0.7).next_to(sample, LEFT, buff=0.4)
        line = NumberLine(x_range=[4, 8, 1], length=8, color=GREY_B, include_numbers=True,
                          font_size=28)
        line.shift([0, -2.75, 0] - line.n2p(6))
        line_label = Tex("mean of each resample").scale(0.65).next_to(line, DOWN, buff=0.15)

        heights = {}

        def dot_for(mean):
            """A dot for one resample mean, stacked on the dots already at that value."""
            key = round(mean * 6)
            heights[key] = heights.get(key, 0) + 1
            return Dot(line.n2p(mean) + UP * (0.02 + 0.135 * heights[key]), radius=0.06,
                       color=YELLOW)

        def draw():
            picks = rng.integers(0, len(data), len(data))
            values = [data[i] for i in picks]
            return picks, values, float(np.mean(values))

        shown = []
        for _ in range(2):
            picks, values, mean = draw()
            resample = row(values, YELLOW, 1.55)
            mean_tex = MathTex(rf"\text{{mean }} {mean:.2f}", color=YELLOW).scale(0.7)
            mean_tex.next_to(resample, RIGHT, buff=0.4)
            shown.append((picks, resample, mean_tex, dot_for(mean)))
        resample_label = Tex("resample", color=YELLOW).scale(0.7)
        resample_label.next_to(shown[0][1], LEFT, buff=0.4)
        pile = VGroup()
        for _ in range(170):
            mean = draw()[2]
            if 4 <= mean <= 8:
                pile.add(dot_for(mean))

        with self.beat("bootstrap", words=29) as b:
            self.play(FadeIn(sample, shift=DOWN * 0.2), FadeIn(sample_label), run_time=b.t(0.09))
            self.wait(b.t(0.16))
            picks, first, first_mean, first_dot = shown[0]
            self.play(FadeIn(resample_label), FadeIn(line), FadeIn(line_label),
                      LaggedStart(*[TransformFromCopy(sample[i], first[k])
                                    for k, i in enumerate(picks)], lag_ratio=0.15),
                      run_time=b.t(0.14))
            self.play(FadeIn(first_mean), FadeIn(first_dot, shift=DOWN * 0.5), run_time=b.t(0.05))
            picks, second, second_mean, second_dot = shown[1]
            self.play(FadeOut(first), FadeOut(first_mean),
                      LaggedStart(*[TransformFromCopy(sample[i], second[k])
                                    for k, i in enumerate(picks)], lag_ratio=0.15),
                      run_time=b.t(0.10))
            self.play(FadeIn(second_mean), FadeIn(second_dot, shift=DOWN * 0.5),
                      run_time=b.t(0.05))
            self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.3) for d in pile], lag_ratio=0.03),
                      run_time=b.t(0.22))
            self.wait(b.t(0.10))
            self.play(*[FadeOut(m) for m in (sample, sample_label, resample_label, second,
                                             second_mean, line, line_label, first_dot,
                                             second_dot, pile)], run_time=b.t(0.06))

    # ------------------------------------------------------------- beat 6
    def pvalue(self):
        axes = Axes(x_range=[-3.6, 3.6, 1], y_range=[0, 0.45, 0.1], x_length=9.5, y_length=3.3,
                    axis_config={"color": GREY_B, "include_ticks": False, "tip_length": 0.2},
                    y_axis_config={"stroke_opacity": 0, "include_tip": False})
        axes.shift(UP * 0.7)
        curve = axes.plot(lambda x: float(stats.norm.pdf(x)), x_range=[-3.5, 3.5], color=BLUE,
                          stroke_width=5)
        null_label = Tex("chance alone", color=BLUE).scale(0.75)
        null_label.next_to(axes.c2p(-1.1, 0.33), LEFT, buff=0.3)
        zero = MathTex("0").scale(0.7).next_to(axes.c2p(0, 0), DOWN, buff=0.2)
        observed = Line(axes.c2p(2, 0), axes.c2p(2, 0.27), color=WHITE, stroke_width=3)
        observed_label = Tex("your difference").scale(0.65).next_to(observed, UP, buff=0.12)
        tail = axes.get_area(curve, x_range=[2, 3.5], color=RED, opacity=0.85)
        tail_label = Tex("p-value", color=RED).scale(0.8)
        tail_label.next_to(axes.c2p(2.75, 0), DOWN, buff=0.25)
        warning = MathTex(r"p\text{-value}", r"\;\neq\;",
                          r"P(\text{hypothesis is true})").scale(0.9).move_to(DOWN * 2.35)
        warning[0].set_color(RED)
        warning[1].set_color(YELLOW)
        outro = Tex("Now try the problems.").scale(0.9).to_edge(DOWN, buff=0.4)

        with self.beat("pvalue", words=38) as b:
            self.play(Create(axes), FadeIn(zero), run_time=b.t(0.08))
            self.wait(b.t(0.08))
            # "If nothing real were going on"
            self.play(Create(curve), FadeIn(null_label), run_time=b.t(0.12))
            self.wait(b.t(0.06))
            # "a difference at least this large"
            self.play(Create(observed), FadeIn(observed_label), run_time=b.t(0.08))
            self.play(FadeIn(tail), FadeIn(tail_label, shift=UP * 0.2), run_time=b.t(0.10))
            self.wait(b.t(0.12))
            # "It is not the probability that your hypothesis is true."
            self.play(Write(warning), run_time=b.t(0.12))
            self.wait(b.t(0.13))
            self.play(FadeIn(outro, shift=UP * 0.2), run_time=b.t(0.05))
