"""Discrete distributions: one dropped request, then counting drops and waiting for one."""
from math import comb, exp, factorial

from manim import *

from polya.scene import PolyaScene

P_DROP, N_REQ = 0.1, 20


def binom_pmf(k, n, p):
    return comb(n, k) * p**k * (1 - p) ** (n - k)


def poisson_pmf(k, lam):
    return exp(-lam) * lam**k / factorial(k)


def geom_pmf(k, p):
    return (1 - p) ** (k - 1) * p


def make_bars(axes, xs, values, colour, opacity=0.75):
    """One rectangle per value, standing on the x axis of `axes`."""
    width = 0.72 * axes.x_axis.unit_size
    group = VGroup()
    for x, v in zip(xs, values):
        bar = Rectangle(width=width, height=max(0.01, v * axes.y_axis.unit_size),
                        stroke_color=colour, stroke_width=2, fill_color=colour,
                        fill_opacity=opacity)
        bar.move_to(axes.c2p(x, 0), aligned_edge=DOWN)
        group.add(bar)
    return group


def tick_labels(axes, xs):
    return VGroup(*[MathTex(str(x), color=GREY_B).scale(0.55).next_to(axes.c2p(x, 0), DOWN, buff=0.15)
                    for x in xs])


class Lesson(PolyaScene):
    def construct(self):
        self.hook_and_bernoulli()
        self.binomial_and_poisson()
        self.geometric()
        self.decide()

    # ------------------------------------------------------------------ beats 1 and 2
    def hook_and_bernoulli(self):
        title = Tex(r"Each request is dropped with probability $\tfrac{1}{10}$").scale(0.9)
        title.to_edge(UP, buff=0.6)
        squares = VGroup(*[Square(side_length=0.42, stroke_color=GREY_A, stroke_width=2,
                                  fill_color=GREY_B, fill_opacity=0.25) for _ in range(N_REQ)])
        squares.arrange(RIGHT, buff=0.12).shift(UP * 1.2)
        brace = Brace(squares, DOWN, buff=0.15, color=GREY_B)
        brace_label = Tex("20 requests", color=GREY_A).scale(0.65).next_to(brace, DOWN, buff=0.12)
        q1 = Tex("How many are dropped?", color=BLUE).scale(0.9).shift(DOWN * 0.9)
        q2 = Tex("How long until the first drop?", color=YELLOW).scale(0.9).shift(DOWN * 1.8)
        guess = Tex("Guess both numbers.").scale(0.8).to_edge(DOWN, buff=0.55)

        with self.beat("hook", words=41) as b:
            self.play(Write(title), run_time=b.t(0.12))
            self.wait(b.t(0.20))
            self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.15) for s in squares], lag_ratio=0.08),
                      run_time=b.t(0.10))
            self.play(FadeIn(brace), FadeIn(brace_label), run_time=b.t(0.04))
            self.play(FadeIn(q1, shift=UP * 0.2), run_time=b.t(0.06))
            self.wait(b.t(0.10))
            self.play(FadeIn(q2, shift=UP * 0.2), run_time=b.t(0.06))
            self.wait(b.t(0.16))
            self.play(FadeIn(guess, shift=UP * 0.2), run_time=b.t(0.06))

        # one request, two outcomes
        one = squares[0]
        home = LEFT * 4.2 + DOWN * 0.3
        name = Tex("Bernoulli$(p)$").scale(1.1).to_edge(UP, buff=0.6)
        drop_box = Square(side_length=1.0, stroke_color=RED, stroke_width=3, fill_color=RED,
                          fill_opacity=0.6).move_to(RIGHT * 0.2 + UP * 1.0)
        ok_box = Square(side_length=1.0, stroke_color=BLUE, stroke_width=3, fill_color=BLUE,
                        fill_opacity=0.6).move_to(RIGHT * 0.2 + DOWN * 1.6)
        start = home + RIGHT * 0.85
        arrow_drop = Arrow(start, drop_box.get_left(), buff=0.15, color=RED, stroke_width=4)
        arrow_ok = Arrow(start, ok_box.get_left(), buff=0.15, color=BLUE, stroke_width=4)
        p_drop = MathTex("p", color=RED).scale(0.95).next_to(arrow_drop.get_center(), UL, buff=0.12)
        p_ok = MathTex("1-p", color=BLUE).scale(0.95).next_to(arrow_ok.get_center(), DL, buff=0.12)
        drop_label = Tex("dropped:\\ \\ $X = 1$").scale(0.8).next_to(drop_box, RIGHT, buff=0.4)
        ok_label = Tex("gets through:\\ \\ $X = 0$").scale(0.8).next_to(ok_box, RIGHT, buff=0.4)

        with self.beat("bernoulli", words=25) as b:
            self.play(*[FadeOut(m) for m in (title, brace, brace_label, q1, q2, guess)],
                      *[FadeOut(s) for s in squares[1:]],
                      one.animate.scale(3).move_to(home), run_time=b.t(0.14))
            self.wait(b.t(0.06))
            self.play(GrowArrow(arrow_drop), FadeIn(p_drop), FadeIn(drop_box),
                      FadeIn(drop_label), run_time=b.t(0.12))
            self.wait(b.t(0.10))
            self.play(GrowArrow(arrow_ok), FadeIn(p_ok), FadeIn(ok_box), FadeIn(ok_label),
                      run_time=b.t(0.12))
            self.wait(b.t(0.14))
            self.play(Write(name), run_time=b.t(0.12))
            self.wait(b.t(0.10))
            self.play(*[FadeOut(m) for m in (one, name, drop_box, ok_box, arrow_drop, arrow_ok,
                                             p_drop, p_ok, drop_label, ok_label)],
                      run_time=b.t(0.07))

    # ------------------------------------------------------------------ beats 3 and 4
    def binomial_and_poisson(self):
        ks = list(range(9))
        axes = Axes(x_range=[-0.7, 8.7, 1], y_range=[0, 0.32, 0.1], x_length=8, y_length=3.6,
                    tips=False, axis_config={"color": GREY_B, "include_ticks": False})
        axes.move_to(LEFT * 1.9 + DOWN * 1.0)
        x_nums = tick_labels(axes, ks)
        x_name = MathTex("k", color=GREY_B).scale(0.65).next_to(axes.x_axis, RIGHT, buff=0.15)
        y_nums = VGroup(*[MathTex(f"{v:.1f}", color=GREY_B).scale(0.5)
                          .next_to(axes.c2p(-0.7, v), LEFT, buff=0.12) for v in (0.1, 0.2, 0.3)])

        bars = make_bars(axes, ks, [binom_pmf(k, N_REQ, P_DROP) for k in ks], BLUE)
        ghost = make_bars(axes, ks, [binom_pmf(k, N_REQ, P_DROP) for k in ks], WHITE, opacity=0)
        ghost.set_stroke(WHITE, width=1.5, opacity=0.55)
        bars_200 = make_bars(axes, ks, [binom_pmf(k, 200, 0.01) for k in ks], BLUE)
        bars_poi = make_bars(axes, ks, [poisson_pmf(k, 2) for k in ks], GREEN)

        formula = MathTex(r"P(X = k) = \binom{n}{k}\, p^{k} (1-p)^{n-k}").scale(0.95)
        formula.to_edge(UP, buff=0.5)
        formula_poi = MathTex(r"P(X = k) = e^{-\lambda}\, \frac{\lambda^{k}}{k!}").scale(0.95)
        formula_poi.to_edge(UP, buff=0.5)

        panel = RIGHT * 4.7
        name = Tex("Binomial", color=BLUE).scale(1.05).move_to(panel + UP * 0.6)
        params = MathTex(r"n = 20,\quad p = 0.1").scale(0.75).move_to(panel + DOWN * 0.1)
        params_200 = MathTex(r"n = 200,\quad p = 0.01").scale(0.75).move_to(params)
        params_lim = MathTex(r"n \to \infty,\quad np = 2").scale(0.75).move_to(params)
        name_poi = Tex("Poisson", color=GREEN).scale(1.05).move_to(name)
        params_poi = MathTex(r"\lambda = 2").scale(0.75).move_to(params)
        moments = VGroup(MathTex(r"\text{mean} = \lambda", color=GREEN).scale(0.75),
                         MathTex(r"\text{variance} = \lambda", color=GREEN).scale(0.75))
        moments.arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to(panel + DOWN * 1.45)

        top2 = bars[2].get_top()
        mean_arrow = Arrow(top2 + UP * 1.0, top2 + UP * 0.1, buff=0, color=YELLOW, stroke_width=4,
                           max_tip_length_to_length_ratio=0.25)
        mean_label = MathTex(r"\text{mean} = np = 2", color=YELLOW).scale(0.7)
        mean_label.next_to(mean_arrow, UP, buff=0.1)

        with self.beat("binomial", words=48) as b:
            self.play(Create(axes), FadeIn(x_nums), FadeIn(y_nums), FadeIn(x_name),
                      run_time=b.t(0.08))
            self.play(LaggedStart(*[GrowFromEdge(bar, DOWN) for bar in bars], lag_ratio=0.1),
                      FadeIn(name), FadeIn(params), run_time=b.t(0.14))
            self.wait(b.t(0.06))
            self.play(Write(formula), run_time=b.t(0.30))
            self.wait(b.t(0.12))
            self.play(GrowArrow(mean_arrow), FadeIn(mean_label), run_time=b.t(0.08))

        with self.beat("poisson", words=47) as b:
            self.add(ghost)
            self.play(Transform(bars, bars_200), ReplacementTransform(params, params_200),
                      FadeOut(mean_arrow), FadeOut(mean_label), formula.animate.set_opacity(0.35),
                      run_time=b.t(0.14))
            self.wait(b.t(0.04))
            self.play(Transform(bars, bars_poi.copy().set_color(BLUE)),
                      ReplacementTransform(params_200, params_lim), run_time=b.t(0.10))
            self.wait(b.t(0.10))
            self.play(bars.animate.set_color(GREEN), ReplacementTransform(name, name_poi),
                      ReplacementTransform(params_lim, params_poi), FadeOut(ghost),
                      run_time=b.t(0.08))
            self.play(FadeOut(formula), run_time=b.t(0.03))
            self.play(Write(formula_poi), run_time=b.t(0.12))
            self.wait(b.t(0.13))
            self.play(FadeIn(moments[0], shift=UP * 0.2), run_time=b.t(0.06))
            self.play(FadeIn(moments[1], shift=UP * 0.2), run_time=b.t(0.06))
            self.wait(b.t(0.06))
            self.play(*[FadeOut(m) for m in (axes, x_nums, y_nums, x_name, bars, formula_poi,
                                             name_poi, params_poi, moments)], run_time=b.t(0.05))

    # ------------------------------------------------------------------ beat 5
    def geometric(self):
        ks = list(range(1, 15))
        axes = Axes(x_range=[0.3, 14.7, 1], y_range=[0, 0.11, 0.05], x_length=9.5, y_length=3.3,
                    tips=False, axis_config={"color": GREY_B, "include_ticks": False})
        axes.move_to(DOWN * 1.1)
        x_nums = tick_labels(axes, ks)
        x_name = Tex("trial $k$", color=GREY_B).scale(0.6).next_to(axes.x_axis, RIGHT, buff=0.15)
        y_nums = VGroup(*[MathTex(f"{v:.2f}", color=GREY_B).scale(0.5)
                          .next_to(axes.c2p(0.3, v), LEFT, buff=0.12) for v in (0.05, 0.10)])
        bars = make_bars(axes, ks, [geom_pmf(k, P_DROP) for k in ks], YELLOW)

        name = Tex("Geometric", color=YELLOW).scale(1.05)
        formula = MathTex(r"P(X = k) = (1-p)^{k-1}\, p").scale(0.95)
        header = VGroup(name, formula).arrange(RIGHT, buff=0.8).to_edge(UP, buff=0.55)

        hop = CurvedArrow(bars[0].get_top() + UP * 0.1, bars[1].get_top() + UP * 0.1,
                          angle=-PI / 2, color=WHITE, stroke_width=3, tip_length=0.16)
        hop_label = MathTex(r"\times\, 0.9").scale(0.75).next_to(hop, UP, buff=0.1)

        top10 = bars[9].get_top()
        mean_arrow = Arrow(top10 + UP * 1.0, top10 + UP * 0.1, buff=0, color=RED, stroke_width=4,
                           max_tip_length_to_length_ratio=0.25)
        mean_label = MathTex(r"\text{mean} = \frac{1}{p} = 10", color=RED).scale(0.7)
        mean_label.next_to(mean_arrow, UP, buff=0.1)

        negbin = Tex("until the 3rd drop: ", "negative binomial").scale(0.75)
        negbin[1].set_color(GREEN)
        negbin.move_to(RIGHT * 2.6 + UP * 1.65)

        with self.beat("geometric", words=48) as b:
            self.play(Create(axes), FadeIn(x_nums), FadeIn(y_nums), FadeIn(x_name),
                      run_time=b.t(0.10))
            self.wait(b.t(0.03))
            self.play(LaggedStart(*[GrowFromEdge(bar, DOWN) for bar in bars], lag_ratio=0.1),
                      run_time=b.t(0.12))
            self.play(FadeIn(name), Write(formula), run_time=b.t(0.10))
            self.wait(b.t(0.02))
            self.play(Create(hop), FadeIn(hop_label), run_time=b.t(0.08))
            self.wait(b.t(0.10))
            self.play(GrowArrow(mean_arrow), FadeIn(mean_label), run_time=b.t(0.08))
            self.wait(b.t(0.14))
            self.play(FadeIn(negbin, shift=UP * 0.2), run_time=b.t(0.07))
            self.wait(b.t(0.09))
            self.play(*[FadeOut(m) for m in (axes, x_nums, y_nums, x_name, bars, name, formula,
                                             hop, hop_label, mean_arrow, mean_label, negbin)],
                      run_time=b.t(0.05))

    # ------------------------------------------------------------------ beat 6
    def decide(self):
        heading = Tex("What does the question count?").scale(0.95).to_edge(UP, buff=0.6)
        table = [("successes in $n$ trials", "Binomial", BLUE),
                 ("events in an interval", "Poisson", GREEN),
                 ("trials until a success", "Geometric", YELLOW)]
        rows = VGroup()
        for question, answer, colour in table:
            q = Tex(question).scale(0.85)
            arrow = Arrow(ORIGIN, RIGHT * 1.3, buff=0, color=colour, stroke_width=4)
            a = Tex(answer, color=colour).scale(1.0)
            rows.add(VGroup(q, arrow, a))
        for row in rows:  # three columns: question, arrow, name
            row[0].move_to(LEFT * 5.2, aligned_edge=LEFT)
            row[1].move_to(RIGHT * 0.9)
            row[2].move_to(RIGHT * 2.3, aligned_edge=LEFT)
        for row, y in zip(rows, (1.3, 0.1, -1.1)):
            row.set_y(y)
        outro = Tex("Now try the problems.").scale(0.9).to_edge(DOWN, buff=0.55)

        with self.beat("decide", words=35) as b:
            self.play(Write(heading), run_time=b.t(0.10))
            self.wait(b.t(0.04))
            for row, share in zip(rows, (0.16, 0.14, 0.16)):
                self.play(FadeIn(row[0], shift=RIGHT * 0.2), run_time=b.t(share * 0.35))
                self.play(GrowArrow(row[1]), FadeIn(row[2]), run_time=b.t(share * 0.35))
                self.wait(b.t(share * 0.3))
            self.wait(b.t(0.18))
            self.play(FadeIn(outro, shift=UP * 0.2), run_time=b.t(0.06))
