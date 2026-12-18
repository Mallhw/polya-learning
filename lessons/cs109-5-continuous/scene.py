"""Continuous distributions: bars that thin into a density, area as probability,
the CDF, the exponential wait, and sliding any normal onto the standard one."""
import math

from manim import *

from polya.scene import PolyaScene

AXIS = {"color": GREY_B, "include_ticks": False, "tip_length": 0.2}


# Response-time density used in beats 1 to 3: a gamma with shape 3 and scale 0.6.
def resp_pdf(x):
    u = x / 0.6
    return u * u * math.exp(-u) / (2 * 0.6)


def resp_cdf(x):
    u = x / 0.6
    return 1 - math.exp(-u) * (1 + u + u * u / 2)


def normal_pdf(x, mu=0.0, sigma=1.0):
    z = (x - mu) / sigma
    return math.exp(-z * z / 2) / (sigma * math.sqrt(2 * math.pi))


class Lesson(PolyaScene):
    def construct(self):
        self.hook_bars_area()
        self.expo()
        self.normal()
        self.approx()

    # ------------------------------------------------------------ beats 1, 2 and 3
    def hook_bars_area(self):
        title = Tex("Response time $X$, in seconds").scale(0.9).to_edge(UP, buff=0.5)
        axes = Axes(x_range=[0, 5, 1], y_range=[0, 0.55, 0.1], x_length=10, y_length=4.0,
                    axis_config=AXIS)
        axes.shift(DOWN * 0.75)
        numbers = VGroup(*[
            MathTex(str(k)).scale(0.65).next_to(axes.c2p(k, 0), DOWN, buff=0.2)
            for k in range(0, 5)])
        samples = [0.7, 1.05, 1.3, 1.45, 1.7, 1.95, 2.2, 2.6, 3.1, 3.8, 0.95, 1.55]
        dots = VGroup(*[Dot(axes.c2p(x, 0) + UP * 0.22, radius=0.07, color=BLUE)
                        for x in samples])
        marker = Arrow(axes.c2p(2, 0) + UP * 1.2, axes.c2p(2, 0) + UP * 0.05, buff=0,
                       color=YELLOW, stroke_width=5, max_tip_length_to_length_ratio=0.2)
        question = MathTex("P(X = 2)", "=", "\\,?").scale(1.2).move_to(UP * 2.1)
        question[2].set_color(YELLOW)
        guess = Tex("Exactly 2. Guess.").scale(0.85).move_to(UP * 1.1)

        with self.beat("hook", words=41) as b:
            self.play(Write(title), run_time=b.t(0.10))
            self.play(Create(axes.x_axis), FadeIn(numbers), run_time=b.t(0.08))
            self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.3) for d in dots], lag_ratio=0.3),
                      run_time=b.t(0.16))
            self.wait(b.t(0.04))
            self.play(Write(question), GrowArrow(marker), run_time=b.t(0.14))
            self.wait(b.t(0.28))
            self.play(FadeIn(guess, shift=UP * 0.2), run_time=b.t(0.06))

        def bars(width):
            group = VGroup()
            for i in range(round(5 / width)):
                lo = i * width
                h = (resp_cdf(lo + width) - resp_cdf(lo)) / width
                p0, p1 = axes.c2p(lo, 0), axes.c2p(lo + width, h)
                group.add(Rectangle(width=p1[0] - p0[0], height=max(p1[1] - p0[1], 0.01),
                                    stroke_color=BLUE, stroke_width=1.5, fill_color=BLUE,
                                    fill_opacity=0.45).move_to([(p0[0] + p1[0]) / 2,
                                                                (p0[1] + p1[1]) / 2, 0]))
            return group

        answer = MathTex("P(X = 2)", "=", "0").scale(1.2).move_to(question)
        answer[2].set_color(YELLOW)
        hist = bars(1.0)
        area_note = Tex("area = probability", color=BLUE).scale(0.75)
        area_note.move_to(axes.c2p(4.0, 0.36))
        curve = axes.plot(resp_pdf, x_range=[0, 5], color=BLUE, stroke_width=5)
        fill = axes.get_area(curve, x_range=[0, 5], color=BLUE, opacity=0.2)
        f_label = Tex("density $f(x)$", color=BLUE).scale(0.75)
        f_label.next_to(axes.c2p(1.9, resp_pdf(1.9)), UR, buff=0.15)
        point = Line(axes.c2p(2, 0), axes.c2p(2, resp_pdf(2)), color=YELLOW, stroke_width=4)
        no_width = Tex("width 0, so area 0", color=YELLOW).scale(0.75)
        no_width.move_to(axes.c2p(3.9, 0.2))

        with self.beat("bars", words=46) as b:
            self.play(FadeOut(guess), FadeOut(dots), FadeOut(marker),
                      ReplacementTransform(question, answer), run_time=b.t(0.07))
            self.wait(b.t(0.03))
            self.play(Create(axes.y_axis), FadeIn(hist, shift=UP * 0.2), run_time=b.t(0.10))
            self.play(hist[1].animate.set_fill(YELLOW, 0.7), FadeIn(area_note),
                      run_time=b.t(0.08))
            self.wait(b.t(0.07))
            for width in (0.5, 0.25, 0.125):
                self.play(Transform(hist, bars(width)), run_time=b.t(0.07))
            self.play(FadeOut(hist), FadeIn(fill), Create(curve), FadeOut(area_note),
                      run_time=b.t(0.08))
            self.play(FadeIn(f_label), run_time=b.t(0.05))
            self.wait(b.t(0.05))
            self.play(Create(point), run_time=b.t(0.06))
            self.play(FadeIn(no_width, shift=UP * 0.2), run_time=b.t(0.06))
            self.wait(b.t(0.05))
            self.play(FadeOut(point), FadeOut(no_width), FadeOut(answer), FadeOut(title),
                      FadeOut(numbers), FadeOut(fill), run_time=b.t(0.05))

        a, c = 1.0, 2.6
        between = axes.get_area(curve, x_range=[a, c], color=BLUE, opacity=0.65)
        a_label = MathTex("a").scale(0.85).next_to(axes.c2p(a, 0), DOWN, buff=0.2)
        b_label = MathTex("b").scale(0.85).next_to(axes.c2p(c, 0), DOWN, buff=0.2)
        b_label.align_to(a_label, DOWN)
        prob = MathTex("P(a < X < b)", color=BLUE).scale(1.05).move_to(UP * 2.75)
        formula = MathTex("P(a < X < b)", "=", "F(b)", "-", "F(a)").scale(1.05)
        formula.move_to(UP * 2.75)
        formula[0].set_color(BLUE)
        formula[2].set_color(GREEN)
        formula[4].set_color(RED)

        x = ValueTracker(0.02)
        left_area = always_redraw(lambda: axes.get_area(
            curve, x_range=[0, x.get_value()], color=GREEN, opacity=0.4))
        sweep = always_redraw(lambda: Line(
            axes.c2p(x.get_value(), 0), axes.c2p(x.get_value(), resp_pdf(x.get_value())),
            color=GREEN, stroke_width=4))
        cdf_label = Tex("$F(x)$ = area to the left of $x$", color=GREEN).scale(0.75)
        cdf_label.move_to(axes.c2p(3.9, 0.36))
        minus = axes.get_area(curve, x_range=[0, a], color=RED, opacity=0.6)

        with self.beat("area", words=48) as b:
            self.play(FadeIn(between), FadeIn(a_label), FadeIn(b_label), FadeOut(f_label),
                      run_time=b.t(0.08))
            self.wait(b.t(0.07))
            self.play(Write(prob), run_time=b.t(0.10))
            self.wait(b.t(0.14))
            self.add(left_area, sweep)
            self.play(FadeIn(cdf_label), run_time=b.t(0.06))
            self.play(x.animate.set_value(4.2), run_time=b.t(0.14))
            self.play(x.animate.set_value(c), run_time=b.t(0.08))
            self.wait(b.t(0.05))
            self.play(ReplacementTransform(prob, formula[0]), FadeIn(formula[1:3]),
                      run_time=b.t(0.07))
            self.play(FadeIn(minus), FadeIn(formula[3:]), run_time=b.t(0.07))
            self.wait(b.t(0.06))
            left_area.clear_updaters()
            sweep.clear_updaters()
            self.play(*[FadeOut(m) for m in (axes, curve, between, a_label, b_label, formula,
                                             left_area, sweep, cdf_label, minus)],
                      run_time=b.t(0.05))

    # ------------------------------------------------------------ beat 4
    def expo(self):
        title = Tex("Exponential: the wait for the next event").scale(0.9)
        title.to_edge(UP, buff=0.5)
        axes = Axes(x_range=[0, 5, 1], y_range=[0, 1.1, 0.5], x_length=9, y_length=4.0,
                    axis_config=AXIS)
        axes.shift(DOWN * 0.7 + LEFT * 0.8)
        x_label = Tex("wait").scale(0.65).next_to(axes.x_axis, DOWN, buff=0.2)

        def f(t):
            return math.exp(-t)

        curve = axes.plot(f, x_range=[0, 5], color=BLUE, stroke_width=5)
        t0 = 1.2
        tail = axes.get_area(curve, x_range=[t0, 5], color=BLUE, opacity=0.6)
        t_label = MathTex("t").scale(0.85).next_to(axes.c2p(t0, 0), DOWN, buff=0.2)
        rule = MathTex(r"P(T > t)", "=", r"e^{-\lambda t}").scale(1.1)
        rule.move_to(axes.c2p(3.5, 0.82))
        rule[0].set_color(BLUE)

        s = 1.5
        waited = DashedLine(axes.c2p(s, 0), axes.c2p(s, 1.0), color=GREY_A, stroke_width=3)
        waited_label = Tex("already waited", color=GREY_A).scale(0.65)
        waited_label.next_to(axes.c2p(s, 0), DOWN, buff=0.2)
        rest = axes.plot(f, x_range=[s, 5], color=YELLOW, stroke_width=7)
        same = axes.plot(f, x_range=[0, 5 - s], color=YELLOW, stroke_width=7)
        memory = Tex("memoryless: the same curve again", color=YELLOW).scale(0.75)
        memory.move_to(axes.c2p(3.5, 0.5))

        with self.beat("expo", words=48) as b:
            self.play(Write(title), run_time=b.t(0.08))
            self.play(Create(axes), FadeIn(x_label), Create(curve), run_time=b.t(0.12))
            self.wait(b.t(0.08))
            self.play(FadeIn(tail), FadeIn(t_label), FadeOut(x_label), run_time=b.t(0.07))
            self.play(Write(rule), run_time=b.t(0.12))
            self.wait(b.t(0.09))
            self.play(FadeOut(tail), FadeOut(t_label), Create(waited), FadeIn(waited_label),
                      run_time=b.t(0.07))
            self.play(Create(rest), run_time=b.t(0.07))
            self.play(Transform(rest, same), FadeIn(memory), run_time=b.t(0.12))
            self.wait(b.t(0.10))
            self.play(*[FadeOut(m) for m in (title, axes, curve, rule, waited, waited_label,
                                             rest, memory)], run_time=b.t(0.05))

    # ------------------------------------------------------------ beat 5
    def normal(self):
        axes = Axes(x_range=[-4, 10, 1], y_range=[0, 0.5, 0.1], x_length=11.5, y_length=4.4,
                    axis_config=AXIS)
        axes.shift(DOWN * 0.7)
        mu, sigma = ValueTracker(6.0), ValueTracker(1.5)
        colour = [BLUE]

        def bell():
            m, sd = mu.get_value(), sigma.get_value()
            return axes.plot(lambda v: normal_pdf(v, m, sd),
                             x_range=[max(-4, m - 4 * sd), min(10, m + 4 * sd), 0.05],
                             color=colour[0], stroke_width=5)

        def centre():
            m, sd = mu.get_value(), sigma.get_value()
            return DashedLine(axes.c2p(m, 0), axes.c2p(m, normal_pdf(m, m, sd)),
                              color=GREY_A, stroke_width=3)

        def spread():
            m, sd = mu.get_value(), sigma.get_value()
            h = normal_pdf(m + sd, m, sd)
            return Line(axes.c2p(m, h), axes.c2p(m + sd, h), color=YELLOW, stroke_width=5)

        curve, mid, arm = always_redraw(bell), always_redraw(centre), always_redraw(spread)
        mu_label = MathTex(r"\mu").scale(0.9)
        mu_label.add_updater(lambda m: m.next_to(axes.c2p(mu.get_value(), 0), DOWN, buff=0.2))
        sigma_label = MathTex(r"\sigma", color=YELLOW).scale(0.9)
        sigma_label.add_updater(lambda m: m.next_to(arm, UP, buff=0.12))
        name = MathTex(r"N(\mu, \sigma^2)", color=BLUE).scale(0.95).move_to(UP * 2.7 + LEFT * 3.6)

        zero = MathTex("0").scale(0.8).next_to(axes.c2p(0, 0), DOWN, buff=0.2)
        std_name = MathTex(r"Z \sim N(0, 1)", color=YELLOW).scale(0.95).move_to(name)
        formula = MathTex("z", "=", r"\frac{x - \mu}{\sigma}").scale(1.15)
        formula.move_to(UP * 2.55 + RIGHT * 3.4)
        formula[0].set_color(YELLOW)

        z0 = 1.0
        std = axes.plot(normal_pdf, x_range=[-4, 4, 0.05], color=YELLOW, stroke_width=5)
        phi_area = axes.get_area(std, x_range=[-4, z0], color=YELLOW, opacity=0.45)
        z_label = MathTex("z", color=YELLOW).scale(0.85).next_to(axes.c2p(z0, 0), DOWN, buff=0.2)
        phi = MathTex(r"\Phi(z)", "=", r"P(Z \le z)").scale(0.95)
        phi.move_to(axes.c2p(6.2, 0.3))
        phi[0].set_color(YELLOW)

        with self.beat("normal", words=49) as b:
            self.play(Create(axes.x_axis), FadeIn(name), run_time=b.t(0.05))
            self.add(curve)
            self.play(Create(curve.copy().clear_updaters().set_opacity(0)), run_time=b.t(0.01))
            self.add(mid, arm)
            self.play(FadeIn(mu_label), FadeIn(sigma_label), run_time=b.t(0.06))
            self.wait(b.t(0.12))
            # "the same shape, moved and stretched"
            self.play(mu.animate.set_value(2.0), sigma.animate.set_value(0.7),
                      run_time=b.t(0.08))
            self.play(mu.animate.set_value(6.0), sigma.animate.set_value(1.5),
                      run_time=b.t(0.08))
            self.wait(b.t(0.02))
            # "slide it and scale it onto the standard one"
            colour[0] = YELLOW
            self.play(mu.animate.set_value(0.0), sigma.animate.set_value(1.0),
                      ReplacementTransform(name, std_name), run_time=b.t(0.14))
            for m in (curve, mid, arm, mu_label, sigma_label):
                m.clear_updaters()
            self.play(FadeOut(mu_label), FadeOut(sigma_label), FadeOut(arm), FadeOut(mid),
                      FadeIn(zero), Write(formula), run_time=b.t(0.12))
            self.wait(b.t(0.07))
            self.play(FadeIn(phi_area), FadeIn(z_label), FadeIn(phi), run_time=b.t(0.08))
            self.wait(b.t(0.09))
            self.play(*[FadeOut(m) for m in (axes.x_axis, curve, zero, std_name, formula,
                                             phi_area, z_label, phi)], run_time=b.t(0.05))

    # ------------------------------------------------------------ beat 6
    def approx(self):
        n, p = 20, 0.5
        mean, sd = n * p, math.sqrt(n * p * (1 - p))
        axes = Axes(x_range=[2, 18, 1], y_range=[0, 0.2, 0.05], x_length=10.5, y_length=4.0,
                    axis_config=AXIS)
        axes.shift(DOWN * 0.6)
        title = Tex("Binomial counts look normal").scale(0.9).to_edge(UP, buff=0.5)
        unit = axes.c2p(1, 0)[0] - axes.c2p(0, 0)[0]
        bars = VGroup()
        for k in range(3, 18):
            top = axes.c2p(k, math.comb(n, k) * p ** n)[1]
            base = axes.c2p(k, 0)[1]
            bars.add(Rectangle(width=unit, height=top - base, stroke_color=BLUE,
                               stroke_width=1.5, fill_color=BLUE, fill_opacity=0.4)
                     .move_to([axes.c2p(k, 0)[0], (top + base) / 2, 0]))
        curve = axes.plot(lambda v: normal_pdf(v, mean, sd), x_range=[2, 18, 0.05],
                          color=YELLOW, stroke_width=5)
        k0 = 13
        chosen = bars[k0 - 3]
        k_label = MathTex(str(k0)).scale(0.7).next_to(chosen, DOWN, buff=0.2)
        lo = MathTex("12.5", color=YELLOW).scale(0.65)
        lo.next_to(chosen.get_corner(DL), DOWN, buff=0.6).shift(LEFT * 0.25)
        hi = MathTex("13.5", color=YELLOW).scale(0.65)
        hi.next_to(chosen.get_corner(DR), DOWN, buff=0.6).shift(RIGHT * 0.25)
        outro = Tex("Now try the problems.").scale(0.9).move_to(title)

        with self.beat("approx", words=25) as b:
            self.play(FadeIn(title), Create(axes.x_axis),
                      LaggedStart(*[GrowFromEdge(r, DOWN) for r in bars], lag_ratio=0.05),
                      run_time=b.t(0.16))
            self.play(Create(curve), run_time=b.t(0.14))
            self.wait(b.t(0.10))
            self.play(chosen.animate.set_fill(YELLOW, 0.75).set_stroke(YELLOW, 3),
                      FadeIn(k_label), run_time=b.t(0.08))
            self.play(FadeIn(lo, shift=LEFT * 0.2), FadeIn(hi, shift=RIGHT * 0.2),
                      run_time=b.t(0.10))
            self.wait(b.t(0.12))
            self.play(FadeOut(title), FadeIn(outro, shift=UP * 0.2), run_time=b.t(0.08))
