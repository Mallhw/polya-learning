"""Estimation: a likelihood curve and its peak, a prior that pulls it, then prediction."""
import math

from manim import *

from polya.scene import PolyaScene

AXIS = {"color": GREY_B, "include_ticks": False, "tip_length": 0.2}


def unit_axes():
    """Axes for a curve over p in [0, 1] whose height has been scaled to peak at 1."""
    axes = Axes(x_range=[0, 1.06, 0.5], y_range=[0, 1.2, 1], x_length=8.4, y_length=3.7,
                axis_config=AXIS)
    axes.shift(DOWN * 0.75)
    ticks = VGroup()
    for value, text in ((0, "0"), (0.5, "0.5"), (1, "1")):
        mark = Line(axes.c2p(value, 0) + UP * 0.08, axes.c2p(value, 0) + DOWN * 0.08,
                    color=GREY_B, stroke_width=2)
        ticks.add(mark, MathTex(text, color=GREY_A).scale(0.6).next_to(mark, DOWN, buff=0.12))
    p_label = MathTex("p", color=GREY_A).scale(0.75).next_to(axes.x_axis, RIGHT, buff=0.15)
    return axes, ticks, p_label


class Lesson(PolyaScene):
    def construct(self):
        self.coin_likelihood()
        self.prior()
        self.naive_bayes()
        self.sigmoid()
        self.ascent()

    # ------------------------------------------------------------------ beats 1 to 3
    def coin_likelihood(self):
        title = Tex("7 heads in 10 flips").scale(0.95).to_edge(UP, buff=0.5)
        coins = VGroup()
        for face in "HHTHHTHHTH":
            colour = YELLOW if face == "H" else BLUE
            coin = VGroup(Circle(radius=0.42, color=colour, stroke_width=3,
                                 fill_color=colour, fill_opacity=0.18),
                          Tex(face, color=colour).scale(0.8))
            coins.add(coin)
        coins.arrange(RIGHT, buff=0.22).shift(UP * 0.9)
        question = Tex("Which bias $p$ makes this data most likely?").scale(0.85)
        question.next_to(coins, DOWN, buff=0.9)
        guess = Tex("Guess: a number between 0 and 1", color=YELLOW).scale(0.8)
        guess.to_edge(DOWN, buff=0.7)

        with self.beat("hook", words=34) as b:
            self.play(Write(title), run_time=b.t(0.10))
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.2) for c in coins], lag_ratio=0.15),
                      run_time=b.t(0.20))
            self.wait(b.t(0.12))
            self.play(FadeIn(question, shift=UP * 0.2), run_time=b.t(0.10))
            self.wait(b.t(0.20))
            self.play(FadeIn(guess, shift=UP * 0.2), run_time=b.t(0.08))

        axes, ticks, p_label = unit_axes()
        peak = 0.7 ** 7 * 0.3 ** 3

        def like(p):
            return p ** 7 * (1 - p) ** 3 / peak

        log_peak = 7 * math.log(0.7) + 3 * math.log(0.3)

        def loglike(p):  # shifted and squeezed so its peak also sits at height 1
            return 1 + (7 * math.log(p) + 3 * math.log(1 - p) - log_peak) / 14

        curve = axes.plot(like, x_range=[0, 1, 0.005], color=BLUE, stroke_width=5)
        log_curve = axes.plot(loglike, x_range=[0.06, 0.985, 0.005], color=GREEN, stroke_width=5)
        formula = MathTex("L(p)", "=", "p^{7}", r"\,(1-p)^{3}").scale(0.95)
        formula.next_to(title, DOWN, buff=0.35)
        formula[0].set_color(BLUE)
        log_formula = MathTex(r"\log L(p)", "=", r"7\log p", r"\;+\;3\log(1-p)").scale(0.95)
        log_formula.move_to(formula)
        log_formula[0].set_color(GREEN)
        y_label = Tex("likelihood", color=BLUE).scale(0.6)
        y_label.next_to(axes.y_axis, UP, buff=0.12).shift(RIGHT * 0.5)
        log_label = Tex("log likelihood", color=GREEN).scale(0.6).move_to(y_label, aligned_edge=LEFT)

        p = ValueTracker(0.12)
        dot = always_redraw(lambda: Dot(axes.c2p(p.get_value(), like(p.get_value())),
                                        color=YELLOW, radius=0.1))
        drop = DashedLine(axes.c2p(0.7, 1), axes.c2p(0.7, 0), color=YELLOW, stroke_width=3)
        best = MathTex(r"\hat{p} = 0.7", color=YELLOW).scale(0.9)
        best.next_to(axes.c2p(0.7, 1), UP, buff=0.2)
        mark = MathTex("0.7", color=YELLOW).scale(0.6).next_to(axes.c2p(0.7, 0), DOWN, buff=0.2)

        with self.beat("likelihood", words=45) as b:
            self.play(FadeOut(coins), FadeOut(question), FadeOut(guess), run_time=b.t(0.05))
            self.play(Create(axes), FadeIn(ticks), FadeIn(p_label), run_time=b.t(0.08))
            # "p to the seventh, times one minus p, cubed"
            self.play(Write(formula), run_time=b.t(0.16))
            self.wait(b.t(0.06))
            # "That is the likelihood, a function of p"
            self.play(Create(curve), FadeIn(y_label), run_time=b.t(0.14))
            self.add(dot)
            # "It peaks at zero point seven"
            self.play(p.animate.set_value(0.7), run_time=b.t(0.12))
            self.play(Create(drop), FadeIn(mark), run_time=b.t(0.07))
            self.wait(b.t(0.08))
            self.play(FadeIn(best, shift=UP * 0.2), run_time=b.t(0.07))
        dot.clear_updaters()

        same = Tex("same peak", color=YELLOW).scale(0.7).next_to(best, RIGHT, buff=0.5)

        with self.beat("log", words=28) as b:
            self.wait(b.t(0.22))
            # "so take the log": the product becomes a sum
            self.play(TransformMatchingTex(formula, log_formula), run_time=b.t(0.20))
            self.wait(b.t(0.06))
            self.play(Transform(curve, log_curve), ReplacementTransform(y_label, log_label),
                      run_time=b.t(0.20))
            self.play(FadeIn(same, shift=LEFT * 0.2), Indicate(drop, color=YELLOW),
                      run_time=b.t(0.10))
            self.wait(b.t(0.10))
            self.play(*[FadeOut(m) for m in (title, axes, ticks, p_label, log_formula, curve,
                                             log_label, dot, drop, best, mark, same)],
                      run_time=b.t(0.07))

    # ------------------------------------------------------------------ beat 4
    def prior(self):
        title = Tex("3 heads in 3 flips").scale(0.95).to_edge(UP, buff=0.5)
        axes, ticks, p_label = unit_axes()
        map_peak = 0.8 ** 4 * 0.2

        curve = axes.plot(lambda p: p ** 3, x_range=[0, 1, 0.005], color=BLUE, stroke_width=5)
        pulled = axes.plot(lambda p: p ** 4 * (1 - p) / map_peak, x_range=[0, 1, 0.005],
                           color=GREEN, stroke_width=5)
        dot = Dot(axes.c2p(1, 1), color=YELLOW, radius=0.1)
        drop = DashedLine(axes.c2p(1, 1), axes.c2p(1, 0), color=YELLOW, stroke_width=3)
        mle = MathTex(r"\hat{p} = 1", color=YELLOW).scale(0.9).next_to(axes.c2p(1, 1), UP, buff=0.2)
        map_ = MathTex(r"\hat{p} = 0.8", color=YELLOW).scale(0.9)
        map_.next_to(axes.c2p(0.8, 1), UP, buff=0.2)
        never = Tex("tails never?", color=RED).scale(0.75).next_to(mle, LEFT, buff=0.6)
        prior = Tex("prior: $+1$ head, $+1$ tail", color=GREEN).scale(0.8)
        prior.move_to(axes.c2p(0.3, 0.75))

        with self.beat("map", words=42) as b:
            self.play(Write(title), run_time=b.t(0.07))
            self.play(Create(axes), FadeIn(ticks), FadeIn(p_label), run_time=b.t(0.07))
            self.play(Create(curve), run_time=b.t(0.09))
            self.play(FadeIn(dot), Create(drop), FadeIn(mle, shift=UP * 0.2), run_time=b.t(0.06))
            self.play(FadeIn(never, shift=RIGHT * 0.2), run_time=b.t(0.06))
            self.wait(b.t(0.06))
            # "A beta prior acts like imaginary flips"
            self.play(FadeIn(prior, shift=UP * 0.2), FadeOut(never), run_time=b.t(0.08))
            self.wait(b.t(0.20))
            # "The peak moves from one, down to zero point eight"
            self.play(Transform(curve, pulled),
                      dot.animate.move_to(axes.c2p(0.8, 1)),
                      drop.animate.shift(axes.c2p(0.8, 0) - axes.c2p(1, 0)),
                      ReplacementTransform(mle, map_), run_time=b.t(0.14))
            self.wait(b.t(0.08))
            self.play(*[FadeOut(m) for m in (title, axes, ticks, p_label, curve, dot, drop,
                                             map_, prior)], run_time=b.t(0.05))

    # ------------------------------------------------------------------ beat 5
    def naive_bayes(self):
        title = Tex("Naive Bayes").scale(0.95).to_edge(UP, buff=0.5)
        rule = MathTex(r"P(y)", r"\times", r"P(x_1 \mid y)", r"\times", r"P(x_2 \mid y)")
        rule.scale(0.95).next_to(title, DOWN, buff=0.55)
        rule[0].set_color(BLUE)
        rule[2].set_color(GREEN)
        rule[4].set_color(GREEN)

        def row(name, prior, like1, like2, total):
            label = Tex(name).scale(0.85)
            maths = MathTex(prior, r"\times", like1, r"\times", like2, "=", total).scale(1.1)
            maths[0].set_color(BLUE)
            maths[2].set_color(GREEN)
            maths[4].set_color(GREEN)
            return label, maths

        spam_label, spam = row("spam", "0.4", "0.6", "0.9", "0.216")
        ham_label, ham = row("not spam", "0.6", "0.1", "0.5", "0.030")
        spam.move_to(RIGHT * 1.2 + DOWN * 0.5)
        ham.move_to(RIGHT * 1.2 + DOWN * 1.9)
        for i in range(len(ham)):  # line the columns up under each other
            ham[i].set_x(spam[i].get_x())
        spam_label.next_to(spam, LEFT, buff=0.9)
        ham_label.next_to(ham, LEFT, buff=0.9)
        ham_label.align_to(spam_label, RIGHT)
        box = SurroundingRectangle(VGroup(spam_label, spam), color=YELLOW, buff=0.25)

        with self.beat("bayes", words=32) as b:
            self.play(Write(title), run_time=b.t(0.08))
            self.wait(b.t(0.22))
            # "multiply the prior by one likelihood per feature"
            self.play(FadeIn(rule[0]), FadeIn(spam_label), FadeIn(ham_label), run_time=b.t(0.08))
            self.play(FadeIn(rule[1:]), run_time=b.t(0.10))
            self.play(FadeIn(spam[:5], shift=UP * 0.2), FadeIn(ham[:5], shift=UP * 0.2),
                      run_time=b.t(0.10))
            self.wait(b.t(0.08))
            self.play(FadeIn(spam[5:]), FadeIn(ham[5:]), run_time=b.t(0.07))
            # "pick the class with the bigger product"
            self.play(Create(box), ham.animate.set_opacity(0.45),
                      ham_label.animate.set_opacity(0.45), run_time=b.t(0.09))
            self.wait(b.t(0.08))
            self.play(*[FadeOut(m) for m in (title, rule, spam_label, spam, ham_label, ham, box)],
                      run_time=b.t(0.05))

    # ------------------------------------------------------------------ beat 6
    def sigmoid(self):
        def sigma(z):
            return 1 / (1 + math.exp(-z))

        formula = MathTex(r"P(Y = 1 \mid x)", "=", r"\sigma(", r"\theta \cdot x", ")").scale(0.95)
        formula.to_edge(UP, buff=0.55)
        formula[3].set_color(BLUE)
        axes = Axes(x_range=[-6, 6.4, 2], y_range=[0, 1.25, 1], x_length=9.5, y_length=3.6,
                    axis_config=AXIS)
        axes.shift(DOWN * 0.7)
        ceiling = DashedLine(axes.c2p(-6, 1), axes.c2p(6, 1), color=GREY_B, stroke_width=2)
        one = MathTex("1", color=GREY_A).scale(0.65).next_to(axes.c2p(-6, 1), LEFT, buff=0.15)
        zero = MathTex("0", color=GREY_A).scale(0.65).next_to(axes.c2p(-6, 0), LEFT, buff=0.15)
        x_label = Tex(r"weighted sum $\theta \cdot x$", color=BLUE).scale(0.65)
        x_label.next_to(axes.x_axis, DOWN, buff=0.25)
        curve = axes.plot(sigma, x_range=[-6, 6, 0.05], color=YELLOW, stroke_width=5)

        z = ValueTracker(-4.0)
        dot = always_redraw(lambda: Dot(axes.c2p(z.get_value(), sigma(z.get_value())),
                                        color=WHITE, radius=0.1))
        up = always_redraw(lambda: DashedLine(
            axes.c2p(z.get_value(), 0), axes.c2p(z.get_value(), sigma(z.get_value())),
            color=BLUE, stroke_width=3))
        across = always_redraw(lambda: DashedLine(
            axes.c2p(z.get_value(), sigma(z.get_value())),
            axes.c2p(-6, sigma(z.get_value())), color=YELLOW, stroke_width=3))

        with self.beat("sigmoid", words=30) as b:
            self.play(Create(axes), FadeIn(x_label), FadeIn(zero), run_time=b.t(0.12))
            self.wait(b.t(0.12))
            # "squashes it through the sigmoid, an S shaped curve"
            self.play(Create(curve), Create(ceiling), FadeIn(one), run_time=b.t(0.20))
            self.add(up, across, dot)
            self.play(z.animate.set_value(3.0), run_time=b.t(0.22))
            # "The output is the probability that the label is one"
            self.play(Write(formula), run_time=b.t(0.14))
            self.wait(b.t(0.10))
            for m in (dot, up, across):
                m.clear_updaters()
            self.play(*[FadeOut(m) for m in (formula, axes, ceiling, one, zero, x_label, curve,
                                             dot, up, across)], run_time=b.t(0.05))

    # ------------------------------------------------------------------ beat 7
    def ascent(self):
        def hill(t):
            return 1.05 - 0.028 * (t - 6.5) ** 2

        rule = MathTex(r"\theta_j \;\leftarrow\; \theta_j + \eta\,", r"\bigl(y - \sigma(\theta \cdot x)\bigr)",
                       r"\,x_j").scale(0.95).to_edge(UP, buff=0.55)
        rule[1].set_color(YELLOW)
        rule[2].set_color(BLUE)
        error = Tex("error", color=YELLOW).scale(0.65).next_to(rule[1], DOWN, buff=0.15)
        feature = Tex("feature", color=BLUE).scale(0.65).next_to(rule[2], DOWN, buff=0.15)
        feature.align_to(error, DOWN).shift(RIGHT * 0.35)
        axes = Axes(x_range=[0, 10.4, 2], y_range=[0, 1.25, 1], x_length=9.0, y_length=3.4,
                    axis_config=AXIS)
        axes.shift(DOWN * 1.0)
        y_label = Tex("log likelihood", color=GREEN).scale(0.6)
        y_label.next_to(axes.y_axis, UP, buff=0.12).shift(RIGHT * 0.7)
        t_label = MathTex(r"\theta", color=GREY_A).scale(0.8).next_to(axes.x_axis, RIGHT, buff=0.15)
        curve = axes.plot(hill, x_range=[0.5, 10, 0.05], color=GREEN, stroke_width=5)

        theta = ValueTracker(1.2)
        dot = always_redraw(lambda: Dot(axes.c2p(theta.get_value(), hill(theta.get_value())),
                                        color=YELLOW, radius=0.11))
        outro = Tex("Now try the problems.").scale(0.9).to_edge(DOWN, buff=0.4)

        with self.beat("ascent", words=36) as b:
            self.play(Create(axes), FadeIn(y_label), FadeIn(t_label), run_time=b.t(0.07))
            self.play(Create(curve), run_time=b.t(0.08))
            self.play(FadeIn(dot), run_time=b.t(0.03))
            # "Each step nudges every weight by the error ... times its feature"
            self.play(Write(rule), run_time=b.t(0.14))
            self.play(FadeIn(error, shift=UP * 0.1), run_time=b.t(0.05))
            trail = VGroup()
            value = 1.2
            for share in (0.07, 0.06, 0.05, 0.04, 0.04):  # each step is 40% of the way to the top
                ghost = Dot(axes.c2p(value, hill(value)), color=YELLOW, radius=0.06)
                ghost.set_opacity(0.45)
                trail.add(ghost)
                self.add(ghost)
                value += 0.4 * (6.5 - value)
                self.play(theta.animate.set_value(value), run_time=b.t(share))
                if share == 0.07:
                    self.play(FadeIn(feature, shift=UP * 0.1), run_time=b.t(0.04))
            self.wait(b.t(0.10))
            self.play(FadeIn(outro, shift=UP * 0.2), run_time=b.t(0.06))
