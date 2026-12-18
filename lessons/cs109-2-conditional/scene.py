"""Conditional probability: a spam filter, 1,000 dots, and what a flag really tells you."""
import random

from manim import *

from polya.scene import PolyaScene

BG = config.background_color
COLS, ROWS, STEP = 50, 20, 0.165   # 50 x 20 = 1,000 emails
N_SPAM, N_CAUGHT, N_FALSE = 20, 18, 49   # 2% spam, 90% of it flagged, 5% of 980 good flagged


class Lesson(PolyaScene):
    def construct(self):
        self.hook_population_condition()
        self.bayes()
        self.independence()

    # ------------------------------------------------------------------ beats 1 to 3
    def hook_population_condition(self):
        title = Tex("A spam filter").scale(0.95).to_edge(UP, buff=0.55)
        facts = VGroup(
            Tex(r"flags ", r"90\%", r" of spam"),
            Tex(r"flags ", r"5\%", r" of good mail"),
            Tex(r"only ", r"2\%", r" of mail is spam"),
        ).scale(0.9).arrange(DOWN, buff=0.4).shift(UP * 0.9)
        for fact, colour in zip(facts, (YELLOW, YELLOW, RED)):
            fact[1].set_color(colour)
        question = MathTex(r"P(\text{spam} \mid \text{flagged})", "=", r"\;?").scale(1.2)
        question.shift(DOWN * 1.5)
        guess = Tex("Guess.", color=GREY_A).scale(0.8).next_to(question, DOWN, buff=0.5)

        with self.beat("hook", words=45) as b:
            self.play(FadeIn(title), run_time=b.t(0.05))
            self.play(FadeIn(facts[0], shift=UP * 0.2), run_time=b.t(0.07))
            self.wait(b.t(0.10))
            self.play(FadeIn(facts[1], shift=UP * 0.2), run_time=b.t(0.07))
            self.wait(b.t(0.13))
            self.play(FadeIn(facts[2], shift=UP * 0.2), run_time=b.t(0.07))
            self.wait(b.t(0.14))
            self.play(Write(question), run_time=b.t(0.12))
            self.wait(b.t(0.04))
            self.play(FadeIn(guess, shift=UP * 0.2), run_time=b.t(0.06))

        # 1,000 dots; column 0 is the 20 spam emails
        origin = LEFT * 6.45 + UP * 1.25
        dots = [[Dot(origin + RIGHT * c * STEP + DOWN * r * STEP, radius=0.05, color=GREY_B)
                 for r in range(ROWS)] for c in range(COLS)]
        spam = dots[0]
        caught = spam[:N_CAUGHT]
        good = [d for col in dots[1:] for d in col]
        false_alarms = random.Random(109).sample(good, N_FALSE)
        flagged = set(map(id, caught + false_alarms))
        rest = VGroup(*[d for col in dots for d in col if id(d) not in flagged])
        grid = VGroup(*[d for col in dots for d in col])

        def legend(colour, ring, text):
            mark = Dot(radius=0.08, color=colour)
            if ring:
                mark.set_stroke(YELLOW, width=3)
            return VGroup(mark, Tex(text).scale(0.7)).arrange(RIGHT, buff=0.25)

        rows = VGroup(
            legend(GREY_B, False, "1000 emails"),
            legend(RED, False, "20 spam"),
            legend(RED, True, "18 spam, flagged"),
            legend(GREY_B, True, "49 good, flagged"),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(RIGHT * 4.45 + DOWN * 0.3)

        def flag(ds):
            return [d.animate.set_stroke(YELLOW, width=3).scale(1.5) for d in ds]

        with self.beat("population", words=41) as b:
            self.play(FadeOut(title), FadeOut(facts), FadeOut(guess),
                      question.animate.scale(0.75).to_edge(UP, buff=0.5), run_time=b.t(0.07))
            self.play(FadeIn(grid), FadeIn(rows[0]), run_time=b.t(0.09))
            self.wait(b.t(0.06))
            self.play(*[d.animate.set_color(RED) for d in spam], FadeIn(rows[1]),
                      run_time=b.t(0.08))
            self.wait(b.t(0.12))
            self.play(*flag(caught), FadeIn(rows[2]), run_time=b.t(0.08))
            self.wait(b.t(0.16))
            self.play(LaggedStart(*flag(false_alarms), lag_ratio=0.03), run_time=b.t(0.14))
            self.wait(b.t(0.08))
            self.play(FadeIn(rows[3]), run_time=b.t(0.06))

        # the flagged dots regroup into two tidy blocks: 18 spam and 49 good
        gap = 0.34
        spam_at = [LEFT * 3.4 + DOWN * 0.5 + RIGHT * (i % 6 - 2.5) * gap + DOWN * (i // 6 - 1) * gap
                   for i in range(N_CAUGHT)]
        good_at = [RIGHT * 1.2 + DOWN * 0.5 + RIGHT * (i % 7 - 3) * gap + DOWN * (i // 7 - 3) * gap
                   for i in range(N_FALSE)]
        kept = VGroup(*caught, *false_alarms)
        spam_label = Tex("18 spam", color=RED).scale(0.8).move_to(LEFT * 3.4 + DOWN * 2.1)
        good_label = Tex("49 good", color=GREY_A).scale(0.8).move_to(RIGHT * 1.2 + DOWN * 2.1)
        span = Line(LEFT * 4.4, RIGHT * 2.4).shift(UP * 0.85)
        brace = Brace(span, UP, color=YELLOW)
        total = Tex("67 flagged", color=YELLOW).scale(0.8).next_to(brace, UP, buff=0.15)
        answer = MathTex(r"P(\text{spam} \mid \text{flagged})", "=", r"\frac{18}{67}",
                         r"\approx 27\%").scale(0.9)
        answer.move_to(question).align_to(question, LEFT)
        answer[2].set_color(YELLOW)
        answer[3].set_color(YELLOW)
        not90 = Tex(r"not 90\%", color=GREY_A).scale(0.75).move_to(RIGHT * 4.9 + DOWN * 0.5)

        with self.beat("condition", words=39) as b:
            self.wait(b.t(0.09))
            self.play(FadeOut(rest), FadeOut(rows), run_time=b.t(0.14))
            self.wait(b.t(0.07))
            self.play(*[d.animate.move_to(p) for d, p in zip(caught, spam_at)],
                      *[d.animate.move_to(p) for d, p in zip(false_alarms, good_at)],
                      run_time=b.t(0.16))
            self.play(GrowFromCenter(brace), FadeIn(total), run_time=b.t(0.07))
            self.wait(b.t(0.05))
            self.play(FadeIn(spam_label), FadeIn(good_label), run_time=b.t(0.07))
            self.wait(b.t(0.06))
            self.play(ReplacementTransform(question[:2], answer[:2]),
                      ReplacementTransform(question[2], answer[2]), FadeIn(answer[3]),
                      run_time=b.t(0.08))
            self.wait(b.t(0.03))
            self.play(FadeIn(not90, shift=UP * 0.2), run_time=b.t(0.05))
            self.wait(b.t(0.03))
            self.play(*[FadeOut(m) for m in (kept, spam_label, good_label, brace, total,
                                             answer, not90)], run_time=b.t(0.04))

    # ------------------------------------------------------------------ beat 4
    def bayes(self):
        heading = Tex("Bayes' theorem").scale(0.95).to_edge(UP, buff=0.55)
        lhs = MathTex(r"P(\text{spam} \mid \text{flag})", "=").scale(1.05)
        num = MathTex(r"P(\text{flag} \mid \text{spam})", r"\,P(\text{spam})").scale(1.05)
        num[0].set_color(YELLOW)
        num[1].set_color(RED)
        den = MathTex(r"P(\text{flag})", color=BLUE).scale(1.05)
        bar = Line(LEFT, RIGHT, stroke_width=2.5).set_width(num.width + 0.3)
        frac = VGroup(num, bar, den).arrange(DOWN, buff=0.18)
        top = VGroup(lhs, frac).arrange(RIGHT, buff=0.3).move_to(UP * 1.35)
        lhs.set_y(bar.get_y())

        parts = MathTex(r"P(\text{flag})", "=", r"P(\text{flag} \mid \text{spam})\,P(\text{spam})",
                        "+", r"P(\text{flag} \mid \text{good})\,P(\text{good})").scale(0.8)
        parts[0].set_color(BLUE)
        parts.move_to(DOWN * 1.2)
        b_true = Brace(parts[2], DOWN, color=GREY_B)
        b_false = Brace(parts[4], DOWN, color=GREY_B)
        t_true = Tex("true alarms: 0.018").scale(0.65).next_to(b_true, DOWN, buff=0.12)
        t_false = Tex("false alarms: 0.049").scale(0.65).next_to(b_false, DOWN, buff=0.12)

        with self.beat("bayes", words=49) as b:
            self.play(FadeIn(heading), run_time=b.t(0.06))
            self.wait(b.t(0.10))
            self.play(Write(lhs), run_time=b.t(0.10))
            self.wait(b.t(0.03))
            self.play(FadeIn(num[0], shift=UP * 0.15), run_time=b.t(0.07))
            self.wait(b.t(0.05))
            self.play(FadeIn(num[1], shift=UP * 0.15), run_time=b.t(0.06))
            self.wait(b.t(0.04))
            self.play(Create(bar), FadeIn(den, shift=UP * 0.15), run_time=b.t(0.08))
            self.wait(b.t(0.08))
            self.play(Write(parts), run_time=b.t(0.12))
            self.play(GrowFromCenter(b_true), FadeIn(t_true), run_time=b.t(0.05))
            self.wait(b.t(0.02))
            self.play(GrowFromCenter(b_false), FadeIn(t_false), run_time=b.t(0.05))
            self.wait(b.t(0.03))
            self.play(*[FadeOut(m) for m in (heading, lhs, frac, parts, b_true, b_false,
                                             t_true, t_false)], run_time=b.t(0.04))

    # ------------------------------------------------------------------ beats 5 and 6
    def independence(self):
        heading = Tex("Independent: the evidence changes nothing").scale(0.9)
        heading.to_edge(UP, buff=0.55)
        W, H = 5.0, 3.2
        box = Rectangle(width=W, height=H, stroke_color=GREY_B, stroke_width=2)
        box.move_to(LEFT * 3.0 + DOWN * 0.35)
        corner = box.get_corner(UL)
        a = Rectangle(width=0.3 * W, height=H, stroke_width=0, fill_color=BLUE, fill_opacity=0.55)
        a.move_to(corner, aligned_edge=UL)
        band = Rectangle(width=W, height=0.4 * H, stroke_color=YELLOW, stroke_width=3,
                         fill_color=YELLOW, fill_opacity=0.12)
        band.move_to(box.get_corner(DL), aligned_edge=DL)
        a_label = MathTex("A", color=BLUE).scale(0.9).next_to(a, UP, buff=0.15)
        b_label = MathTex("B", color=YELLOW).scale(0.9).next_to(band, RIGHT, buff=0.2)
        # dims everything outside B: the sample space after conditioning on B
        cover = Rectangle(width=W + 0.1, height=0.6 * H, stroke_width=0, fill_color=BG,
                          fill_opacity=0.8).move_to(corner + LEFT * 0.05, aligned_edge=UL)
        share = Tex(r"30\%", color=BLUE).scale(0.7).move_to(a.get_center() + UP * 0.6)
        share_in_b = Tex(r"still 30\%", color=WHITE).scale(0.7)
        inside = Line(band.get_corner(DL), band.get_corner(DL) + RIGHT * 0.3 * W)
        brace = Brace(inside, DOWN, color=GREY_B)
        share_in_b.next_to(brace, DOWN, buff=0.12)
        rule = MathTex(r"P(A \mid B)", "=", "P(A)").scale(1.2).move_to(RIGHT * 3.6 + DOWN * 0.2)
        rule[0].set_color(YELLOW)
        rule[2].set_color(BLUE)
        outro = Tex("Now try the problems.").scale(0.9).move_to(RIGHT * 3.6 + DOWN * 1.9)

        with self.beat("independence", words=36) as b:
            self.play(FadeIn(heading), run_time=b.t(0.08))
            self.play(Create(box), run_time=b.t(0.07))
            self.play(FadeIn(a), FadeIn(a_label), FadeIn(share), run_time=b.t(0.08))
            self.play(FadeIn(band), FadeIn(b_label), run_time=b.t(0.08))
            self.wait(b.t(0.09))
            self.play(Write(rule), run_time=b.t(0.16))
            self.wait(b.t(0.14))
            self.play(FadeIn(cover), FadeOut(share), run_time=b.t(0.08))
            self.play(GrowFromCenter(brace), FadeIn(share_in_b), run_time=b.t(0.08))

        with self.beat("outro", words=20) as b:
            self.wait(b.t(0.55))
            self.play(FadeIn(outro, shift=UP * 0.2), run_time=b.t(0.15))
