"""I-V and V-T plot widgets (matplotlib, Qt backend).

One table kind per widget: ``IVPlot`` shows one side (pulldown/GND clamp or pullup/POWER clamp) and ``VTPlot`` one
direction (rising or falling), so each can have its own tab.

Hovering shows the cursor's (x, y) in the toolbar (matplotlib's own readout).

Original Author: David Patterson

Original Date:   November 5, 2026

Copyright (c) 2026 David Banas; all rights reserved World wide.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Literal, Optional

import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure
from PySide6.QtWidgets import QCheckBox, QHBoxLayout, QVBoxLayout, QWidget

from ..ibis.iv import IVData, IVKeyword
from ..ibis.vt import VTDirection, VTWaveform

__all__ = ["IVPlot", "VTPlot"]

_CORNER_STYLES = {"typ": "-", "min": "--", "max": ":"}
_SIDE_COLORS = {"down": "tab:blue", "up": "tab:red"}


class _PlotWidget(QWidget):
    "A matplotlib plot with its toolbar and corner check boxes."

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.figure = Figure(figsize=(6, 4), layout="constrained")
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.axes = self.figure.add_subplot()
        self.corner_boxes: dict[str, QCheckBox] = {}
        controls = QHBoxLayout()
        for corner in _CORNER_STYLES:
            box = QCheckBox(corner)
            box.setChecked(True)
            box.toggled.connect(self._redraw)
            self.corner_boxes[corner] = box
            controls.addWidget(box)
        controls.addStretch()
        layout = QVBoxLayout(self)
        layout.addLayout(controls)
        layout.addWidget(NavigationToolbar2QT(self.canvas, self))
        layout.addWidget(self.canvas)

    @property
    def has_data(self) -> bool:
        "Whether there's anything to plot."
        raise NotImplementedError

    @property
    def shown_labels(self) -> list[str]:
        "The labels of the traces drawn now (not the rail markers)."
        return [str(line.get_label()) for line in self.axes.get_lines() if not str(line.get_label()).startswith("_")]

    def _corners(self) -> set[str]:
        return {corner for corner, box in self.corner_boxes.items() if box.isChecked()}

    def _redraw(self) -> None:
        raise NotImplementedError

    def _finish(self, title: str, xlabel: str, ylabel: str, empty: str) -> None:
        ax = self.axes
        ax.set_title(title)
        if ax.get_lines():
            ax.set_xlabel(xlabel)
            ax.set_ylabel(ylabel)
            ax.grid(True)
            ax.legend(fontsize="small")
        else:
            ax.text(0.5, 0.5, empty, ha="center", va="center", transform=ax.transAxes)
            ax.set_xticks([])
            ax.set_yticks([])
        self.canvas.draw_idle()


_IV_TITLES: dict[IVKeyword, str] = {
    "pulldown": "Pulldown", "pullup": "Pullup", "gnd_clamp": "GND Clamp", "power_clamp": "POWER Clamp"}


class IVPlot(_PlotWidget):
    """One of a model's I-V tables (``pulldown``, ``pullup``, ``gnd_clamp`` or ``power_clamp``), against pin voltage
    (``IVCurve.at()``, with each corner's reference). Typ solid, min dashed, max dotted; rows with an ``NA`` typical
    current aren't drawn on the typ trace."""

    def __init__(self, iv_data: Optional[IVData] = None, keyword: IVKeyword = "pulldown",
                 parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.keyword = keyword
        self.set_data(iv_data)

    @property
    def title(self) -> str:
        "The table's keyword, e.g. ``Pulldown`` or ``GND Clamp``."
        return _IV_TITLES[self.keyword]

    @property
    def has_data(self) -> bool:
        return self.iv_data is not None and self.keyword in self.iv_data.curves

    def set_data(self, iv_data: Optional[IVData]) -> None:
        "Show this table of these curves (``None``: none)."
        self.iv_data = iv_data
        self._redraw()

    def _redraw(self) -> None:
        self.axes.clear()
        corners = self._corners()
        if self.iv_data is not None and self.keyword in self.iv_data.curves:
            curve = self.iv_data.curves[self.keyword]
            for corner in ("typ", "min", "max"):
                if corner in corners:
                    ref = self.iv_data.reference(self.keyword, corner)  # type: ignore[arg-type]
                    v, i = curve.at(corner, ref)  # type: ignore[arg-type]
                    self.axes.plot(v, i, _CORNER_STYLES[corner], color=_SIDE_COLORS[curve.side], label=corner)
        if self.iv_data is not None and self.axes.get_lines():
            self._draw_rails(self.iv_data, corners)
            self._zoom(*self.iv_data.view_range(self.keyword))
        v_label = self.iv_data.v_label if self.iv_data else "V (V)"
        i_label = self.iv_data.i_label if self.iv_data else "I (A)"
        self._finish(f"{self.title} I-V", v_label, i_label, f"No {self.title} I-V data")

    def _zoom(self, low: float, high: float) -> None:
        """Start the view on the table's meant-for pin voltages (``IVData.view_range()``), the current axis fitted
        to the traces there. Everything is still plotted: the toolbar's pan/zoom reaches the rest."""
        ax = self.axes
        visible = []
        for line in ax.get_lines():
            if str(line.get_label()).startswith("_"):
                continue
            v, i = np.asarray(line.get_xdata(), float), np.asarray(line.get_ydata(), float)
            inside = (v >= low) & (v <= high)
            edges = [x for x in (low, high) if v.min() <= x <= v.max()]  # Where the trace crosses the view's edges.
            visible.extend(i[inside].tolist() + np.interp(edges, v, i).tolist())
        if not visible:  # The table doesn't reach the range: leave the view on its data.
            return
        margin = 0.02 * (high - low)
        ax.set_xlim(low - margin, high + margin)
        bottom, top = min(visible), max(visible)
        pad = 0.05 * (top - bottom) if top > bottom else max(abs(top), 1e-6) * 0.05
        ax.set_ylim(bottom - pad, top + pad)

    def _draw_rails(self, iv_data: IVData, corners: set[str]) -> None:
        """Shade the rails (the typ lower to upper reference, e.g. - 0 V to Vcc) and mark each shown corner's upper
        rail in that corner's line style.

        Markers are labelled with a leading ``_``, so the legend and ``shown_labels`` leave them out.
        """
        ax = self.axes
        low, high = iv_data.rails()
        ax.axvspan(low, high, color="0.5", alpha=0.08, lw=0, label="_rails")
        for corner in ("typ", "min", "max"):
            if corner in corners:
                ax.axvline(iv_data.rails(corner)[1], color="0.45", lw=0.8,  # type: ignore[arg-type]
                           ls=_CORNER_STYLES[corner], label=f"_vcc_{corner}")
        ax.text(high, 1.0, " Vcc", transform=ax.get_xaxis_transform(), ha="left", va="top", fontsize="small",
                color="0.35")


class VTPlot(_PlotWidget):
    """One direction of a model's V-T waveforms (``VTWaveform.series()``): one color per fixture, typ solid,
    min dashed, max dotted."""

    def __init__(self, waveforms: Sequence[VTWaveform] = (), direction: VTDirection = "rising",
                 parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.direction: Literal["rising", "falling"] = direction
        self.set_waveforms(waveforms)

    @property
    def title(self) -> str:
        "``Rising`` or ``Falling``."
        return self.direction.capitalize()

    @property
    def has_data(self) -> bool:
        return bool(self.waveforms)

    def set_waveforms(self, waveforms: Sequence[VTWaveform]) -> None:
        "Show these tables (only those of this direction)."
        self.waveforms = [wave for wave in waveforms if wave.direction == self.direction]
        self._redraw()

    def _redraw(self) -> None:
        self.axes.clear()
        corners = self._corners()
        for ix, wave in enumerate(self.waveforms):
            for trace in wave.series():
                if trace.corner in corners:
                    self.axes.plot(trace.t * 1e9, trace.v, _CORNER_STYLES[trace.corner], color=f"C{ix % 10}",
                                   label=trace.label.removeprefix(f"{self.title}, "))  # The tab says which.
        self._finish(f"{self.title} Waveforms", "Time (ns)", "V (V)", f"No [{self.title} Waveform] tables")
