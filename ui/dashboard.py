from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QPainter, QColor, QPen, QFont
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QTextEdit,
)
import pyqtgraph as pg

from core.machine_profiles.profile_loader import (
    load_machine_profile,
    value_from_profile_steps,
)
from core.roast_session import RoastSession
from drivers.machine_driver import MachineDriver


def mmss(sec: int) -> str:
    return f"{sec // 60:02d}:{sec % 60:02d}"


class TimelineWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.current_time = 0
        self.total_time = 1140
        self.segments = []
        self.events = []
        self.setMinimumHeight(105)

    def set_total_time(self, sec: int):
        self.total_time = sec
        self.update()

    def set_current_time(self, sec: int):
        self.current_time = sec
        self.update()

    def set_segments(self, segments):
        self.segments = segments
        self.update()

    def set_events(self, events):
        self.events = events
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()
        margin = 35
        y = 46
        bar_h = 22
        usable_w = w - margin * 2

        painter.fillRect(0, 0, w, h, QColor("#151515"))

        colors = {
            "Moisture / Drying": "#4f6f52",
            "Maillard": "#b77a28",
            "Development": "#9c3f35",
        }

        for segment in self.segments:
            start = max(0, segment.start_time)
            end = max(start + 1, segment.end_time)

            x1 = margin + usable_w * start / self.total_time
            x2 = margin + usable_w * min(end, self.total_time) / self.total_time

            color = "#333333" if segment.source == "expected" else colors.get(segment.name, "#555555")

            painter.setBrush(QColor(color))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(int(x1), y, int(x2 - x1), bar_h, 6, 6)

            painter.setPen(QColor("#eeeeee"))
            painter.setFont(QFont("Arial", 9, QFont.Bold))
            painter.drawText(int(x1) + 5, y + 16, segment.name)

        for ev in self.events:
            x = margin + usable_w * min(ev.timestamp, self.total_time) / self.total_time

            painter.setPen(QPen(QColor("#ffee58"), 2))
            painter.drawLine(int(x), 14, int(x), h - 12)

            painter.setBrush(QColor("#ffee58"))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(int(x) - 5, y - 20, 10, 10)

            short = (
                ev.name
                .replace("Turning Point", "TP")
                .replace("Dry End", "Dry")
                .replace("First Crack Start", "FCs")
                .replace("First Crack End", "FCe")
                .replace("Second Crack Start", "SCs")
                .replace("Second Crack End", "SCe")
            )

            painter.setPen(QColor("#ffee58"))
            painter.setFont(QFont("Arial", 8, QFont.Bold))
            painter.drawText(int(x) - 18, 13, short)

        cx = margin + usable_w * min(self.current_time, self.total_time) / self.total_time
        painter.setPen(QPen(QColor("#ffffff"), 2))
        painter.drawLine(int(cx), 0, int(cx), h)

        painter.setBrush(QColor("#ffffff"))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(int(cx) - 6, y + 30, 12, 12)


class Dashboard(QWidget):
    def __init__(self):
        super().__init__()

        self.machine = load_machine_profile("titanium_5kg")
        self.max_time = int(self.machine["targets"]["max_time"])

        self.setWindowTitle("RoastPilotAI Alpha v0.0.8 - Machine Profile Driven")
        self.resize(1460, 900)

        self.driver = MachineDriver(mode="simulation")
        self.session = RoastSession(
            machine_name=self.machine["name"],
            batch_name="Brazil Santos 4kg Demo",
        )

        self.time_data = []
        self.bt_data = []
        self.et_data = []
        self.ror_data = []

        self.event_lines = []
        self.marked_event_names = set()

        self.build_ui()

        self.timer = QTimer()
        self.timer.timeout.connect(self.tick)

    def build_ui(self):
        self.title = QLabel(
            f"☕ RoastPilotAI | v0.0.8 | {self.machine['name']}"
        )

        self.bt_label = QLabel("BT: --")
        self.et_label = QLabel("ET: --")
        self.ror_label = QLabel("RoR: --")
        self.phase_label = QLabel("Phase: Ready")
        self.time_label = QLabel("Roast Time: 00:00")
        self.dev_label = QLabel("Development: --:--")
        self.gas_label = QLabel("Gas: --")
        self.fan_label = QLabel("Fan: --")

        self.dry_metric_label = QLabel("Drying: --")
        self.maillard_metric_label = QLabel("Maillard: --")
        self.dev_metric_label = QLabel("Dev: --")
        self.dev_ratio_label = QLabel("Dev Ratio: --")
        self.status_label = QLabel("Status: Waiting")

        top = QHBoxLayout()
        for widget in [
            self.bt_label,
            self.et_label,
            self.ror_label,
            self.phase_label,
            self.time_label,
            self.dev_label,
            self.gas_label,
            self.fan_label,
        ]:
            top.addWidget(widget)

        metrics_row = QHBoxLayout()
        for widget in [
            self.dry_metric_label,
            self.maillard_metric_label,
            self.dev_metric_label,
            self.dev_ratio_label,
            self.status_label,
        ]:
            metrics_row.addWidget(widget)

        self.timeline = TimelineWidget()
        self.timeline.set_total_time(self.max_time)

        self.graph = pg.PlotWidget()
        self.graph.setBackground("#111111")
        self.graph.showGrid(x=True, y=True)
        self.graph.setYRange(0, 260)
        self.graph.setXRange(0, self.max_time / 60)
        self.graph.getAxis("left").setLabel("BT / ET")
        self.graph.getAxis("bottom").setLabel("Time (min)")

        self.bt_curve = self.graph.plot(pen=pg.mkPen("#ff7a18", width=3))
        self.et_curve = self.graph.plot(pen=pg.mkPen("#e8e8e8", width=2))

        self.ror_axis = pg.ViewBox()
        self.graph.showAxis("right")
        self.graph.scene().addItem(self.ror_axis)
        self.graph.getAxis("right").linkToView(self.ror_axis)
        self.ror_axis.setXLink(self.graph)
        self.graph.getAxis("right").setLabel("RoR")

        self.ror_curve = pg.PlotCurveItem(pen=pg.mkPen("#2d9cff", width=2))
        self.ror_axis.addItem(self.ror_curve)
        self.graph.getViewBox().sigResized.connect(self.update_ror_axis)

        self.event_log = QTextEdit()
        self.event_log.setReadOnly(True)
        self.event_log.setPlaceholderText("Event Log")

        graph_row = QHBoxLayout()
        graph_row.addWidget(self.graph, 4)
        graph_row.addWidget(self.event_log, 1)

        self.start_btn = QPushButton("START")
        self.pause_btn = QPushButton("PAUSE")
        self.reset_btn = QPushButton("RESET")

        self.tp_btn = QPushButton("TP")
        self.dry_btn = QPushButton("DRY END")
        self.fc_btn = QPushButton("FC START")
        self.fce_btn = QPushButton("FC END")
        self.sc_btn = QPushButton("SC START")
        self.sce_btn = QPushButton("SC END")
        self.drop_btn = QPushButton("DROP")

        self.start_btn.clicked.connect(self.start)
        self.pause_btn.clicked.connect(self.pause)
        self.reset_btn.clicked.connect(self.reset)

        self.tp_btn.clicked.connect(lambda: self.manual_mark("Turning Point"))
        self.dry_btn.clicked.connect(lambda: self.manual_mark("Dry End"))
        self.fc_btn.clicked.connect(lambda: self.manual_mark("First Crack Start"))
        self.fce_btn.clicked.connect(lambda: self.manual_mark("First Crack End"))
        self.sc_btn.clicked.connect(lambda: self.manual_mark("Second Crack Start"))
        self.sce_btn.clicked.connect(lambda: self.manual_mark("Second Crack End"))
        self.drop_btn.clicked.connect(lambda: self.manual_mark("Drop"))

        control_row = QHBoxLayout()
        control_row.addWidget(self.start_btn)
        control_row.addWidget(self.pause_btn)
        control_row.addWidget(self.reset_btn)

        event_row = QHBoxLayout()
        event_row.addWidget(self.tp_btn)
        event_row.addWidget(self.dry_btn)
        event_row.addWidget(self.fc_btn)
        event_row.addWidget(self.fce_btn)
        event_row.addWidget(self.sc_btn)
        event_row.addWidget(self.sce_btn)
        event_row.addWidget(self.drop_btn)

        layout = QVBoxLayout()
        layout.addWidget(self.title)
        layout.addLayout(top)
        layout.addLayout(metrics_row)
        layout.addWidget(self.timeline)
        layout.addLayout(graph_row)
        layout.addLayout(control_row)
        layout.addLayout(event_row)

        self.setLayout(layout)

        self.setStyleSheet("""
            QWidget {
                background: #1b1b1b;
                color: white;
                font-size: 18px;
            }
            QLabel {
                padding: 8px;
                font-weight: bold;
            }
            QTextEdit {
                background: #111111;
                color: #eeeeee;
                border: 1px solid #444444;
                border-radius: 10px;
                padding: 12px;
                font-size: 15px;
            }
            QPushButton {
                background: #333333;
                color: white;
                padding: 16px;
                border-radius: 10px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #555555;
            }
            QPushButton:pressed {
                background: #777777;
            }
        """)

        self.render_session()

    def update_ror_axis(self):
        self.ror_axis.setGeometry(self.graph.getViewBox().sceneBoundingRect())
        self.ror_axis.linkedViewChanged(
            self.graph.getViewBox(),
            self.ror_axis.XAxis,
        )

    def start(self):
        self.mark_charge()
        self.timer.start(800)

    def pause(self):
        self.timer.stop()

    def reset(self):
        self.timer.stop()

        self.driver.reset()
        self.session = RoastSession(
            machine_name=self.machine["name"],
            batch_name="Brazil Santos 4kg Demo",
        )

        self.time_data.clear()
        self.bt_data.clear()
        self.et_data.clear()
        self.ror_data.clear()

        self.bt_curve.setData([], [])
        self.et_curve.setData([], [])
        self.ror_curve.setData([], [])

        for line in self.event_lines:
            self.graph.removeItem(line)

        self.event_lines.clear()
        self.marked_event_names.clear()
        self.event_log.clear()

        self.render_session()

    def control_profile(self, sec: int) -> tuple[float, float]:
        gas = value_from_profile_steps(
            self.machine["control_profile"]["gas"],
            sec,
        )
        fan = value_from_profile_steps(
            self.machine["control_profile"]["fan"],
            sec,
        )
        return gas, fan

    def mark_charge(self):
        if "Charge" in self.marked_event_names:
            return

        event = self.session.manual_mark("Charge", notes="Charge marked automatically")
        self.add_event_marker(event)
        self.render_session()

    def tick(self):
        sec = self.session.state.time
        gas, fan = self.control_profile(sec)

        state = self.driver.next(gas=gas, fan=fan)
        new_events = self.session.update(state)

        self.time_data.append(self.session.state.time / 60)
        self.bt_data.append(self.session.state.bt)
        self.et_data.append(self.session.state.et)
        self.ror_data.append(self.session.state.ror)

        for event in new_events:
            self.add_event_marker(event)

        self.render_session()

        if self.session.state.time >= self.max_time:
            self.pause()

    def manual_mark(self, name: str):
        if name in self.marked_event_names:
            return

        event = self.session.manual_mark(name)
        self.add_event_marker(event)
        self.render_session()

    def add_event_marker(self, event):
        if event.name in self.marked_event_names:
            return

        self.marked_event_names.add(event.name)

        x = event.timestamp / 60

        line = pg.InfiniteLine(
            pos=x,
            angle=90,
            pen=pg.mkPen("#ffee58", width=2),
            label=event.name,
            labelOpts={
                "position": 0.92,
                "color": "#ffee58",
                "fill": "#111111",
            },
        )

        self.graph.addItem(line)
        self.event_lines.append(line)

        log_line = (
            f"{event.time_mmss()} | {event.name} | "
            f"BT {event.bt:.1f} | ET {event.et:.1f} | "
            f"RoR {event.ror:.1f} | "
            f"{event.source.value.upper()} | "
            f"Conf {event.confidence:.2f}"
        )

        self.event_log.append(log_line)

    def render_session(self):
        state = self.session.state
        metrics = self.session.metrics

        self.bt_curve.setData(self.time_data, self.bt_data)
        self.et_curve.setData(self.time_data, self.et_data)
        self.ror_curve.setData(self.time_data, self.ror_data)

        self.update_ror_axis()
        self.ror_axis.setYRange(-40, 40)

        self.timeline.set_current_time(state.time)
        self.timeline.set_events(self.session.events)
        self.timeline.set_segments(self.session.timeline)

        self.bt_label.setText(f"BT: {state.bt:.1f}°C")
        self.et_label.setText(f"ET: {state.et:.1f}°C")
        self.ror_label.setText(f"RoR: {state.ror:.1f}")
        self.phase_label.setText(f"Phase: {self.session.phase}")
        self.time_label.setText(f"Roast Time: {mmss(state.time)}")
        self.gas_label.setText(f"Gas: {state.gas:.0f}%")
        self.fan_label.setText(f"Fan: {state.fan:.0f}%")

        self.dry_metric_label.setText(f"Drying: {mmss(metrics.drying_time)}")
        self.maillard_metric_label.setText(f"Maillard: {mmss(metrics.maillard_time)}")
        self.dev_metric_label.setText(f"Dev: {mmss(metrics.development_time)}")
        self.dev_ratio_label.setText(f"Dev Ratio: {metrics.development_ratio:.1f}%")
        self.status_label.setText(f"Status: {metrics.status}")

        fc_events = [
            event for event in self.session.events
            if event.name == "First Crack Start"
        ]

        if fc_events:
            fc_time = fc_events[0].timestamp
            self.dev_label.setText(f"Development: {mmss(max(0, state.time - fc_time))}")
        else:
            self.dev_label.setText("Development: --:--")