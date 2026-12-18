"""Joint distributions: one 2x2 table, read four ways, then covariance as a tilted cloud."""
import numpy as np
from manim import *

from polya.scene import PolyaScene

BG = config.background_color
CW, CH = 1.9, 1.2                     # cell width and height
XS, YS = (-3.3, -1.4), (0.75, -0.45)  # column centres, row centres
P = ((0.50, 0.10), (0.38, 0.02))      # rows: phone, laptop; columns: works, fails
ROW_TOT, COL_TOT = (0.60, 0.40), (0.88, 0.12)


def num(value, colour=WHITE, scale=0.9):
    return MathTex(f"{value:.2f}", color=colour).scale(scale)


class Lesson(PolyaScene):
    def construct(self):
        self.table_beats()
        self.covariance()

    # ------------------------------------------------------------------ beats 1 to 5
    def table_beats(self):
        title = Tex("Requests to a server").scale(0.95).to_edge(UP, buff=0.5)

        cells, values = VGroup(), VGroup()
        for r in range(2):
            for c in range(2):
                # brighter fill = more probability
                box = Rectangle(width=CW, height=CH, stroke_color=GREY_B, stroke_width=2,
                                fill_color=BLUE, fill_opacity=0.12 + 0.9 * P[r][c])
                box.move_to([XS[c], YS[r], 0])
                cells.add(box)
                values.add(num(P[r][c]).move_to(box))
        cell = lambda r, c: cells[2 * r + c]
        value = lambda r, c: values[2 * r + c]

        row_heads = VGroup(*[Tex(t).scale(0.75).next_to(cell(r, 0), LEFT, buff=0.3)
                             for r, t in enumerate(("phone", "laptop"))])
        col_heads = VGroup(*[Tex(t).scale(0.75).next_to(cell(0, c), UP, buff=0.25)
                             for c, t in enumerate(("works", "fails"))])
        fail_box = Rectangle(width=CW + 0.16, height=2 * CH + 0.16, stroke_color=YELLOW,
                             stroke_width=5).move_to([XS[1], (YS[0] + YS[1]) / 2, 0])
        guess = Tex(r"Guess: it failed. How likely a phone?").scale(0.8).to_edge(DOWN, buff=0.7)

        with self.beat("hook", words=44) as b:
            self.play(Write(title), run_time=b.t(0.10))
            self.play(FadeIn(cells), FadeIn(values), run_time=b.t(0.10))
            self.wait(b.t(0.06))
            self.play(FadeIn(row_heads, shift=RIGHT * 0.2), run_time=b.t(0.09))
            self.wait(b.t(0.06))
            self.play(FadeIn(col_heads, shift=DOWN * 0.2), run_time=b.t(0.09))
            self.wait(b.t(0.04))
            self.play(Create(fail_box), run_time=b.t(0.10))
            self.wait(b.t(0.08))
            self.play(FadeIn(guess, shift=UP * 0.2), run_time=b.t(0.08))

        # ---- joint: the four cells laid end to end make a bar of length one
        title2 = Tex("Joint distribution").scale(0.95).move_to(title)
        BAR = 9.0
        bar_left = np.array([-BAR / 2, -2.6, 0])
        order = [(0, 0), (0, 1), (1, 0), (1, 1)]
        segs, x = [], 0.0
        for r, c in order:
            w = BAR * P[r][c]
            seg = Rectangle(width=w, height=0.6, stroke_color=GREY_B, stroke_width=2,
                            fill_color=BLUE, fill_opacity=0.12 + 0.9 * P[r][c])
            seg.move_to(bar_left + RIGHT * (x + w / 2))
            segs.append(seg)
            x += w
        seg_group = VGroup(*segs)
        brace = Brace(seg_group, DOWN, buff=0.12, color=GREY_A)
        one = MathTex("1", color=YELLOW).scale(1.0).next_to(brace, DOWN, buff=0.12)

        with self.beat("joint", words=44) as b:
            self.play(FadeOut(guess), FadeOut(fail_box), ReplacementTransform(title, title2),
                      run_time=b.t(0.08))
            self.wait(b.t(0.17))
            # one cell per sentence: fifty / ten / thirty eight / two
            for (r, c), seg, share in zip(order, segs, (0.14, 0.12, 0.13, 0.14)):
                self.play(Indicate(value(r, c), color=YELLOW, scale_factor=1.25),
                          TransformFromCopy(cell(r, c), seg), run_time=b.t(share * 0.7))
                self.wait(b.t(share * 0.3))
            self.play(GrowFromCenter(brace), FadeIn(one, shift=UP * 0.2), run_time=b.t(0.08))
            self.wait(b.t(0.07))
            self.play(FadeOut(seg_group), FadeOut(brace), FadeOut(one), run_time=b.t(0.05))

        # ---- marginals: totals in the margins
        title3 = Tex("Marginals: sum out the other variable").scale(0.95).move_to(title)
        row_tots = VGroup(*[num(ROW_TOT[r], YELLOW).next_to(cell(r, 1), RIGHT, buff=0.45)
                            for r in range(2)])
        col_tots = VGroup(*[num(COL_TOT[c], GREEN).next_to(cell(1, c), DOWN, buff=0.35)
                            for c in range(2)])

        with self.beat("marginal", words=37) as b:
            self.play(ReplacementTransform(title2, title3), run_time=b.t(0.10))
            self.wait(b.t(0.14))
            for r in range(2):
                self.play(TransformFromCopy(VGroup(value(r, 0), value(r, 1)), row_tots[r]),
                          run_time=b.t(0.10))
            self.wait(b.t(0.10))
            for c in range(2):
                self.play(TransformFromCopy(VGroup(value(0, c), value(1, c)), col_tots[c]),
                          run_time=b.t(0.10))
            self.wait(b.t(0.10))

        # ---- conditional: keep the fails column, rescale by its total
        title4 = Tex("Conditional: keep one column, rescale").scale(0.95).move_to(title)
        cover = VGroup(  # dims everything that is not the fails column
            Rectangle(width=CW + 2.1, height=2 * CH + 1.9, stroke_width=0, fill_color=BG,
                      fill_opacity=0.85).move_to([XS[0] - 0.95, (YS[0] + YS[1]) / 2 - 0.2, 0]),
            Rectangle(width=1.3, height=2 * CH + 0.1, stroke_width=0, fill_color=BG,
                      fill_opacity=0.85).move_to([row_tots.get_x(), (YS[0] + YS[1]) / 2, 0]),
        )
        RX = 3.9  # centre of the free space right of the table
        given = MathTex(r"P(\text{phone} \mid \text{fails})").scale(0.85).move_to([RX, 1.45, 0])
        ratio = MathTex(r"=", r"\frac{0.10}{0.12}", r"=", r"\frac{5}{6}").scale(1.1)
        ratio.move_to([RX, 0.2, 0])
        ratio[3].set_color(YELLOW)
        other = MathTex(r"P(\text{laptop} \mid \text{fails}) = \frac{1}{6}", color=GREY_A)
        other.scale(0.7).move_to([RX, -1.35, 0])

        with self.beat("conditional", words=39) as b:
            self.play(ReplacementTransform(title3, title4), run_time=b.t(0.08))
            self.wait(b.t(0.10))
            self.play(FadeIn(cover), Create(fail_box), run_time=b.t(0.10))
            self.wait(b.t(0.06))
            self.play(Indicate(col_tots[1], color=GREEN, scale_factor=1.3), run_time=b.t(0.10))
            self.wait(b.t(0.08))
            self.play(FadeIn(given), FadeIn(ratio[0]),
                      TransformFromCopy(value(0, 1), ratio[1][:4]),
                      TransformFromCopy(col_tots[1], ratio[1][5:]),
                      Create(ratio[1][4]), run_time=b.t(0.12))
            self.play(FadeIn(ratio[2:], shift=LEFT * 0.2), run_time=b.t(0.08))
            self.wait(b.t(0.06))
            self.play(FadeIn(other, shift=UP * 0.2), run_time=b.t(0.07))
            self.wait(b.t(0.05))
            self.play(FadeOut(cover), FadeOut(fail_box), FadeOut(given), FadeOut(ratio),
                      FadeOut(other), run_time=b.t(0.06))

        # ---- independence: does the cell equal row total times column total?
        title5 = Tex(r"Independent? \ cell = row total $\times$ column total").scale(0.9)
        title5.move_to(title)
        pick = Rectangle(width=CW, height=CH, stroke_color=RED, stroke_width=6).move_to(cell(0, 1))
        product = MathTex("0.60", r"\times", "0.12", "=", "0.072").scale(0.95)
        product.move_to([RX + 0.1, 0.9, 0])
        product[0].set_color(YELLOW)
        product[2].set_color(GREEN)
        differs = MathTex(r"0.072", r"\neq", r"0.10").scale(0.95).move_to([RX + 0.1, -0.1, 0])
        differs[1].set_color(RED)
        verdict = Tex("dependent", color=RED).scale(0.95).move_to([RX + 0.1, -1.1, 0])

        with self.beat("independent", words=35) as b:
            self.play(ReplacementTransform(title4, title5), run_time=b.t(0.10))
            self.wait(b.t(0.26))
            self.play(Create(pick), TransformFromCopy(row_tots[0], product[0]),
                      TransformFromCopy(col_tots[1], product[2]), FadeIn(product[1]),
                      run_time=b.t(0.12))
            self.play(FadeIn(product[3:], shift=LEFT * 0.2), run_time=b.t(0.08))
            self.wait(b.t(0.05))
            self.play(TransformFromCopy(product[4], differs[0]), FadeIn(differs[1]),
                      TransformFromCopy(value(0, 1), differs[2]), run_time=b.t(0.10))
            self.wait(b.t(0.06))
            self.play(FadeIn(verdict, shift=UP * 0.2), run_time=b.t(0.07))
            self.wait(b.t(0.06))
            self.play(*[FadeOut(m) for m in (title5, cells, values, row_heads, col_heads, row_tots,
                                             col_tots, pick, product, differs, verdict)],
                      run_time=b.t(0.06))

    # ------------------------------------------------------------------ beat 6
    def covariance(self):
        title = Tex("Covariance: do they move together?").scale(0.95).to_edge(UP, buff=0.5)
        rng = np.random.default_rng(109)
        n = 45
        xs = rng.uniform(-1, 1, n)
        noise = rng.normal(0, 0.28, n)
        clouds = [  # (points, colour, label)
            (np.c_[xs, np.clip(0.75 * xs + noise, -1.15, 1.15)], BLUE, r"\mathrm{Cov} > 0"),
            (np.c_[xs, np.clip(-0.75 * xs + noise, -1.15, 1.15)], RED, r"\mathrm{Cov} < 0"),
            (np.c_[xs, np.clip(1.9 * xs ** 2 - 0.85 + 0.35 * noise, -1.15, 1.15)], YELLOW,
             r"\mathrm{Cov} = 0"),
        ]
        panels = []
        for (pts, colour, label), cx in zip(clouds, (-4.4, 0.0, 4.4)):
            axes = Axes(x_range=[-1.2, 1.2, 1], y_range=[-1.2, 1.2, 1], x_length=3.2,
                        y_length=3.2, axis_config={"color": GREY_B, "include_ticks": False,
                                                   "include_tip": False, "stroke_width": 2})
            axes.move_to([cx, 0.1, 0])
            dots = VGroup(*[Dot(axes.c2p(px, py), color=colour, radius=0.055) for px, py in pts])
            tag = MathTex(label, color=colour).scale(0.85).next_to(axes, DOWN, buff=0.25)
            panels.append((axes, dots, tag))
        still = Tex("still dependent", color=YELLOW).scale(0.7)
        still.next_to(panels[2][2], DOWN, buff=0.18)
        outro = Tex("Now try the problems.").scale(0.9).to_edge(DOWN, buff=0.4)

        with self.beat("covariance", words=46) as b:
            self.play(Write(title), run_time=b.t(0.10))
            self.wait(b.t(0.06))
            (a1, d1, t1), (a2, d2, t2), (a3, d3, t3) = panels
            self.play(Create(a1), LaggedStartMap(FadeIn, d1, lag_ratio=0.03), run_time=b.t(0.12))
            self.wait(b.t(0.02))
            self.play(FadeIn(t1, shift=UP * 0.2), run_time=b.t(0.07))
            self.wait(b.t(0.03))
            self.play(Create(a2), LaggedStartMap(FadeIn, d2, lag_ratio=0.03), FadeIn(t2),
                      run_time=b.t(0.10))
            self.wait(b.t(0.05))
            self.play(Create(a3), LaggedStartMap(FadeIn, d3, lag_ratio=0.03), FadeIn(t3),
                      run_time=b.t(0.12))
            self.wait(b.t(0.08))
            self.play(FadeIn(still, shift=UP * 0.2), run_time=b.t(0.07))
            self.wait(b.t(0.05))
            self.play(FadeIn(outro, shift=UP * 0.2), run_time=b.t(0.06))
