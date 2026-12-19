"""Manim Community. Render with: manim -ql sine.py SineWave"""
import numpy as np
from manim import *


class SineWave(Scene):
    def construct(self):
        self.camera.background_color = "#101D31"
        center = 4.4 * LEFT
        radius = 1.7
        start = LEFT * 1.6
        angle = ValueTracker(0)

        def point():
            return center + radius * np.array([np.cos(angle.get_value()), np.sin(angle.get_value()), 0])

        def wave(t):
            return start + 1.18 * t * RIGHT + radius * np.sin(t) * UP

        self.add(Circle(radius=radius, color=TEAL_A).move_to(center))
        self.add(Line(LEFT * 6.3, RIGHT * 6.2, color=GREY_B))
        self.add(Line(start + 2.2 * DOWN, start + 2.2 * UP, color=GREY_B))
        self.add(Text("y = sin(θ)", font_size=36).shift(2.9 * UP))
        self.add(always_redraw(lambda: Line(center, point(), color=WHITE)))
        self.add(always_redraw(lambda: DashedLine(point(), wave(angle.get_value()), color=GOLD)))
        self.add(always_redraw(lambda: Dot(point(), color=GOLD)))
        self.add(always_redraw(lambda: Dot(wave(angle.get_value()), color=GOLD)))
        self.add(always_redraw(lambda: ParametricFunction(
            wave, t_range=(0, max(angle.get_value(), 0.001), 0.025), color=TEAL_A, stroke_width=6
        )))
        self.play(angle.animate.set_value(TAU), rate_func=linear, run_time=8)
        self.wait()
