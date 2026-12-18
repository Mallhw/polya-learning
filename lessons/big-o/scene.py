"""Big-O notation: a phone book, two ways to search it, and how the work grows."""
import math

from manim import *

from polya.scene import PolyaScene

BG = config.background_color
BAR_W, BAR_H = 10.0, 0.5


class Lesson(PolyaScene):
    def construct(self):
        self.hook_and_count()
        self.growth()
        self.rules()
        self.ladder()

    # ------------------------------------------------------------------ beats 1 and 2
    def hook_and_count(self):
        title = Tex("Find one name among 1,000,000").scale(0.95).to_edge(UP, buff=0.55)
        bar1 = Rectangle(width=BAR_W, height=BAR_H, stroke_color=BLUE, stroke_width=2,
                         fill_color=BLUE, fill_opacity=0.18).move_to(UP * 1.1 + LEFT * 0.9)
        bar2 = Rectangle(width=BAR_W, height=BAR_H, stroke_color=YELLOW, stroke_width=2,
                         fill_color=YELLOW, fill_opacity=0.18).move_to(DOWN * 1.3 + LEFT * 0.9)
        label1 = Tex("1. Check every page", color=BLUE).scale(0.7)
        label1.next_to(bar1, UP, buff=0.2, aligned_edge=LEFT)
        label2 = Tex("2. Halve it", color=YELLOW).scale(0.7)
        label2.next_to(bar2, UP, buff=0.2, aligned_edge=LEFT)

        # the scanner sweeps bar 1; the bright strip behind it is what has been checked
        progress = ValueTracker(0.0)
        left = bar1.get_left()

        def checked():
            w = max(0.001, BAR_W * progress.get_value())
            return Rectangle(width=w, height=BAR_H, stroke_width=0, fill_color=BLUE,
                             fill_opacity=0.75).move_to(left + RIGHT * w / 2)

        def scanner():
            x = left + RIGHT * BAR_W * progress.get_value()
            return Line(x + UP * 0.38, x + DOWN * 0.38, color=WHITE, stroke_width=4)

        strip, scan = always_redraw(checked), always_redraw(scanner)

        # halving bar 2: each call dims the half that cannot hold the target
        target_x = bar2.get_left()[0] + BAR_W * 0.31
        window = [bar2.get_left()[0], bar2.get_right()[0]]
        y2 = bar2.get_y()
        target = Triangle(color=WHITE, fill_color=WHITE, fill_opacity=1).scale(0.09)
        target.rotate(PI).move_to([target_x, y2 + BAR_H / 2 + 0.12, 0])
        covers = VGroup()

        def halve():
            lo, hi = window
            mid = (lo + hi) / 2
            if target_x < mid:
                gone, window[1] = (mid, hi), mid
            else:
                gone, window[0] = (lo, mid), mid
            cut = Line([mid, y2 + 0.38, 0], [mid, y2 - 0.38, 0], color=YELLOW, stroke_width=3)
            cover = Rectangle(width=gone[1] - gone[0], height=BAR_H + 0.04, stroke_width=0,
                              fill_color=BG, fill_opacity=0.82)
            cover.move_to([(gone[0] + gone[1]) / 2, y2, 0])
            covers.add(cut, cover)
            return cut, cover

        side_x = bar1.get_right()[0] + 1.25
        q1 = Tex("?", color=BLUE).scale(1.3).move_to([side_x, bar1.get_y(), 0])
        q2 = Tex("?", color=YELLOW).scale(1.3).move_to([side_x, y2, 0])
        guess = Tex("Guess: how many steps each?").scale(0.8).to_edge(DOWN, buff=0.6)

        with self.beat("hook", words=52) as b:
            self.play(Write(title), run_time=b.t(0.10))
            self.wait(b.t(0.16))
            self.play(FadeIn(bar1, shift=UP * 0.2), FadeIn(label1), run_time=b.t(0.06))
            self.add(strip, scan)
            self.play(progress.animate.set_value(0.22), rate_func=linear, run_time=b.t(0.14))
            self.play(FadeIn(bar2, shift=UP * 0.2), FadeIn(label2), FadeIn(target),
                      run_time=b.t(0.06))
            for _ in range(3):
                cut, cover = halve()
                self.play(Create(cut), run_time=b.t(0.035))
                self.play(FadeIn(cover), run_time=b.t(0.035))
            self.wait(b.t(0.07))
            self.play(FadeIn(guess, shift=UP * 0.2), FadeIn(q1), FadeIn(q2), run_time=b.t(0.07))

        steps1 = Tex("1,000,000", color=BLUE).scale(0.72).move_to(q1)
        count = Integer(3, color=YELLOW).scale(1.1).move_to(q2)
        why = MathTex(r"2^{20} \approx 1{,}000{,}000", color=YELLOW).scale(0.85)
        why.next_to(bar2, DOWN, buff=0.45)

        with self.beat("count", words=30) as b:
            self.play(FadeOut(guess), progress.animate.set_value(1.0),
                      ReplacementTransform(q1, steps1), run_time=b.t(0.20))
            self.play(ReplacementTransform(q2, count), run_time=b.t(0.06))
            for k in range(4, 10):
                cut, cover = halve()
                self.play(Create(cut), FadeIn(cover), count.animate.set_value(k),
                          run_time=b.t(0.035))
            self.play(count.animate.set_value(20), run_time=b.t(0.10))
            self.play(Write(why), run_time=b.t(0.12))
            self.wait(b.t(0.18))
            strip.clear_updaters()
            scan.clear_updaters()
            self.play(*[FadeOut(m) for m in (title, bar1, bar2, label1, label2, strip, scan,
                                             target, covers, steps1, count, why)],
                      run_time=b.t(0.08))

    # ------------------------------------------------------------------ beat 3
    def growth(self):
        title = Tex("Big O: how the work ", r"\emph{grows}").scale(0.95).to_edge(UP, buff=0.55)
        title[1].set_color(YELLOW)
        axes = Axes(x_range=[0, 10, 2], y_range=[0, 10, 2], x_length=8, y_length=4.3,
                    axis_config={"color": GREY_B, "include_ticks": False, "tip_length": 0.2})
        axes.shift(DOWN * 0.5 + LEFT * 0.6)
        x_label = Tex("input size $n$").scale(0.6).next_to(axes.x_axis, DOWN, buff=0.2)
        y_label = Tex("steps").scale(0.6).next_to(axes.y_axis, UP, buff=0.15)

        def linear_f(x):
            return 0.95 * x

        def log_f(x):
            return 1.05 * math.log2(x)

        line = axes.plot(linear_f, x_range=[0, 10], color=BLUE)
        curve = axes.plot(log_f, x_range=[1, 10], color=YELLOW)
        line_label = Tex("check every page", color=BLUE).scale(0.6)
        line_label.next_to(axes.c2p(3.4, linear_f(3.4)), UL, buff=0.12)
        curve_label = Tex("halve it", color=YELLOW).scale(0.6)
        curve_label.next_to(axes.c2p(9.3, log_f(9.3)), UP, buff=0.2)

        n = ValueTracker(4.0)
        guide = always_redraw(lambda: DashedLine(
            axes.c2p(n.get_value(), 0), axes.c2p(n.get_value(), linear_f(n.get_value())),
            color=GREY_B, stroke_width=2))
        dot1 = always_redraw(lambda: Dot(axes.c2p(n.get_value(), linear_f(n.get_value())),
                                         color=BLUE, radius=0.09))
        dot2 = always_redraw(lambda: Dot(axes.c2p(n.get_value(), log_f(n.get_value())),
                                         color=YELLOW, radius=0.09))
        double = MathTex(r"n \;\to\; 2n").scale(0.8).next_to(axes.c2p(6, 0), DOWN, buff=0.55)
        times2 = MathTex(r"\times 2", color=BLUE).scale(0.9)
        times2.next_to(axes.c2p(8, linear_f(8)), LEFT, buff=0.3).shift(UP * 0.15)
        plus1 = MathTex(r"+1", color=YELLOW).scale(0.9)
        plus1.next_to(axes.c2p(8, log_f(8)), DR, buff=0.2)

        with self.beat("growth", words=42) as b:
            self.play(Write(title), run_time=b.t(0.10))
            self.play(Create(axes), FadeIn(x_label), FadeIn(y_label), run_time=b.t(0.10))
            self.play(Create(line), FadeIn(line_label), run_time=b.t(0.10))
            self.play(Create(curve), FadeIn(curve_label), run_time=b.t(0.10))
            self.wait(b.t(0.08))
            self.play(FadeIn(guide), FadeIn(dot1), FadeIn(dot2), FadeOut(x_label),
                      run_time=b.t(0.05))
            self.play(n.animate.set_value(8.0), FadeIn(double), run_time=b.t(0.14))
            self.play(FadeIn(times2, shift=UP * 0.2), run_time=b.t(0.07))
            self.wait(b.t(0.06))
            self.play(FadeIn(plus1, shift=UP * 0.2), run_time=b.t(0.07))
            self.wait(b.t(0.05))
            for m in (guide, dot1, dot2):
                m.clear_updaters()
            self.play(*[FadeOut(m) for m in (title, axes, y_label, line, curve, line_label,
                                             curve_label, guide, dot1, dot2, double, times2,
                                             plus1)], run_time=b.t(0.06))

    # ------------------------------------------------------------------ beat 4
    def rules(self):
        heading = Tex("Count the steps, then simplify").scale(0.9).to_edge(UP, buff=0.55)
        formula = MathTex("3", "n^2", "+", "5n", "+", "2").scale(2.0).shift(UP * 0.6)
        result = MathTex("O(", "n^2", ")").scale(2.0).move_to(formula)
        result.set_color_by_tex("n^2", YELLOW)
        note = Tex(r"at $n = 1000$:\quad $3n^2 = 3{,}000{,}000$ \qquad $5n + 2 = 5{,}002$",
                   color=GREY_A).scale(0.72).shift(DOWN * 1.6)

        with self.beat("rules", words=45) as b:
            self.play(FadeIn(heading), run_time=b.t(0.06))
            self.play(Write(formula), run_time=b.t(0.14))
            self.wait(b.t(0.06))
            # "keep only the fastest growing term"
            self.play(formula[1].animate.set_color(YELLOW),
                      formula[2:].animate.set_opacity(0.3), run_time=b.t(0.10))
            self.wait(b.t(0.04))
            # "and drop the constants"
            self.play(formula[0].animate.set_opacity(0.3), run_time=b.t(0.07))
            self.wait(b.t(0.21))
            # "is simply O of n squared"
            self.play(FadeOut(formula[0]), FadeOut(formula[2:]),
                      ReplacementTransform(formula[1], result[1]),
                      FadeIn(result[0]), FadeIn(result[2]), run_time=b.t(0.10))
            self.wait(b.t(0.03))
            self.play(FadeIn(note, shift=UP * 0.2), run_time=b.t(0.07))
            self.wait(b.t(0.05))
            self.play(FadeOut(heading), FadeOut(result), FadeOut(note), run_time=b.t(0.05))

    # ------------------------------------------------------------------ beat 5
    def ladder(self):
        axes = Axes(x_range=[0, 10, 2], y_range=[0, 10, 2], x_length=6.2, y_length=4.6,
                    axis_config={"color": GREY_B, "include_ticks": False, "tip_length": 0.2})
        axes.to_edge(LEFT, buff=0.9).shift(DOWN * 0.2)
        x_label = Tex("input size $n$").scale(0.6).next_to(axes.x_axis, DOWN, buff=0.2)
        y_label = Tex("steps").scale(0.6).next_to(axes.y_axis, UP, buff=0.15)

        shapes = [  # (formula, plain words, colour, function, where the curve leaves the plot)
            (r"O(1)", "constant", GREY_A, lambda x: 1.0, 10),
            (r"O(\log n)", "halving", YELLOW, lambda x: 1.0 * math.log2(x + 1), 10),
            (r"O(n)", "one loop", BLUE, lambda x: 0.8 * x, 10),
            (r"O(n \log n)", "good sorting", GREEN, lambda x: 0.8 * x * math.log2(x + 1), 5.07),
            (r"O(n^2)", "a loop inside a loop", RED, lambda x: 1.1 * x * x, 3.0),
        ]
        curves, rows = [], VGroup()
        for tex, words, colour, f, x_max in shapes:
            curves.append(axes.plot(f, x_range=[0, x_max], color=colour, stroke_width=5))
            row = VGroup(MathTex(tex, color=colour).scale(0.95), Tex(words).scale(0.68))
            row.arrange(RIGHT, buff=0.4)
            rows.add(row)
        rows.arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        for row in rows:  # line the plain-word column up
            row[1].set_x(rows.get_left()[0] + 2.75, direction=LEFT)
        rows.next_to(axes, RIGHT, buff=0.9).shift(UP * 0.1)
        outro = Tex("Now try the problems.").scale(0.9).to_edge(DOWN, buff=0.45)

        with self.beat("ladder", words=50) as b:
            self.play(Create(axes), FadeIn(x_label), FadeIn(y_label), run_time=b.t(0.09))
            self.wait(b.t(0.01))
            # one curve per phrase: constant / logarithmic / linear / n log n / quadratic
            for curve, row, share in zip(curves, rows, (0.07, 0.10, 0.07, 0.12, 0.14)):
                self.play(Create(curve), FadeIn(row, shift=LEFT * 0.2), run_time=b.t(share * 0.6))
                self.wait(b.t(share * 0.4))
            self.wait(b.t(0.26))
            self.play(FadeOut(x_label), FadeIn(outro, shift=UP * 0.2), run_time=b.t(0.06))
