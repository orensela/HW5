import sys
import os
import subprocess
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLabel, QSlider, QDoubleSpinBox, QFrame, QComboBox, QCheckBox
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPixmap, QPainter, QColor, QFont
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from Body import Body


class AboutWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("About - Heat Transfer")
        self.setFixedSize(420, 320)
        self.setupUI()

    def setupUI(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(12)

        img_label = QLabel()
        img_label.setAlignment(Qt.AlignCenter)
        img_label.setPixmap(self.create_banner_pixmap())
        layout.addWidget(img_label)

        title = QLabel("Heat Conduction Simulation")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1a365d;")
        layout.addWidget(title)

        author = QLabel("Created by: Oren Sela\nMechatronics Course - HW5")
        author.setAlignment(Qt.AlignCenter)
        layout.addWidget(author)

        link = QLabel(
            '<a href="https://github.com/orensela/HW5" '
            'style="color: #2b6cb0; font-weight: bold;">'
            'GitHub Repository: github.com/orensela/HW5</a>'
        )
        link.setAlignment(Qt.AlignCenter)
        link.setOpenExternalLinks(True)
        layout.addWidget(link)

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn, alignment=Qt.AlignCenter)

        self.setLayout(layout)

    def create_banner_pixmap(self):
        pixmap = QPixmap(340, 110)
        pixmap.fill(QColor("#e2e8f0"))
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)

        painter.setBrush(QColor("#e53e3e"))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(25, 20, 95, 70, 8, 8)

        painter.setBrush(QColor("#718096"))
        painter.drawRect(120, 45, 100, 20)

        painter.setBrush(QColor("#3182ce"))
        painter.drawRoundedRect(220, 20, 95, 70, 8, 8)

        painter.setPen(QColor("white"))
        painter.setFont(QFont("Arial", 11, QFont.Bold))
        painter.drawText(25, 20, 95, 70, Qt.AlignCenter, "HOT")
        painter.drawText(220, 20, 95, 70, Qt.AlignCenter, "COLD")
        painter.drawText(120, 45, 100, 20, Qt.AlignCenter, "→ → →")

        painter.end()
        return pixmap


class GraphWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setWindowTitle("Graph Window")
        self.resize(700, 460)
        self.setupUI()

    def setupUI(self):
        layout = QHBoxLayout()

        self.figure = Figure()
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.ax = self.figure.add_subplot(111)
        self.style_axes()
        layout.addWidget(self.canvas, stretch=3)

        controls_layout = QVBoxLayout()
        controls_layout.setAlignment(Qt.AlignTop)
        controls_layout.setSpacing(10)

        self.body_combo = QComboBox()
        self.body_combo.addItems(["Body 1", "Body 2"])

        self.draw_btn = QPushButton("Draw")
        self.draw_btn.clicked.connect(self.draw_graph)

        self.clear_btn = QPushButton("Clear")
        self.clear_btn.clicked.connect(self.clear_graph)

        self.export_btn = QPushButton("Export to CSV")
        self.export_btn.clicked.connect(self.export_csv)

        controls_layout.addWidget(self.body_combo)
        controls_layout.addWidget(self.draw_btn)
        controls_layout.addWidget(self.clear_btn)
        controls_layout.addWidget(self.export_btn)

        layout.addLayout(controls_layout, stretch=1)
        self.setLayout(layout)

    def style_axes(self):
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Temperature (°C)")
        self.ax.spines["top"].set_visible(False)
        self.ax.spines["right"].set_visible(False)

    def draw_graph(self):
        times = self.main_window.time_history
        if not times:
            return

        selected = self.body_combo.currentText()
        if selected == "Body 1":
            self.ax.plot(times, self.main_window.body1_temp_history, color="red", label="Body 1")
        else:
            self.ax.plot(times, self.main_window.body2_temp_history, color="blue", label="Body 2")

        self.ax.legend()
        self.canvas.draw()

    def clear_graph(self):
        self.ax.clear()
        self.style_axes()
        self.canvas.draw()

    def export_csv(self):
        times = self.main_window.time_history
        t1_list = self.main_window.body1_temp_history
        t2_list = self.main_window.body2_temp_history
        if not times:
            return

        file_path = os.path.join(os.path.dirname(__file__), "heat_transfer_data.csv")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("Time (s),Body 1 Temp (C),Body 2 Temp (C)\n")
            for i in range(len(times)):
                f.write(f"{times[i]:.2f},{t1_list[i]:.2f},{t2_list[i]:.2f}\n")

        if sys.platform == "darwin":
            subprocess.run(["open", file_path])
        elif sys.platform == "win32":
            os.startfile(file_path)


class HeatTransfer(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Heat Transfer")
        self.resize(780, 520)

        self.graph_window = GraphWindow(self)
        self.about_window = AboutWindow()

        self.body1 = None
        self.body2 = None
        self.dt = 0.1
        self.current_time = 0.0
        self.time_history = []
        self.body1_temp_history = []
        self.body2_temp_history = []

        self.timer = QTimer()
        self.timer.timeout.connect(self.timer_method)

        self.setupUI()
        self.load_stylesheet()

    def load_stylesheet(self):
        qss_path = os.path.join(os.path.dirname(__file__), "style.qss")
        if os.path.exists(qss_path):
            with open(qss_path, "r", encoding="utf-8") as f:
                qss = f.read()
                self.setStyleSheet(qss)
                self.graph_window.setStyleSheet(qss)
                self.about_window.setStyleSheet(qss)

    def setupUI(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)

        visual_layout = QHBoxLayout()
        visual_layout.setSpacing(10)

        self.left_slider = QSlider(Qt.Vertical)
        self.left_slider.setRange(0, 200)
        self.left_slider.setValue(200)
        self.left_slider.valueChanged.connect(self.left_temperature_changed)
        visual_layout.addWidget(self.left_slider)

        self.left_body_frame = QFrame()
        self.left_body_frame.setFixedSize(130, 170)
        self.left_body_frame.setStyleSheet(
            "background-color: rgb(255, 0, 0); border-radius: 6px; border: 1px solid #333;"
        )
        visual_layout.addWidget(self.left_body_frame)

        center_visual = QVBoxLayout()
        center_visual.setAlignment(Qt.AlignCenter)

        cond_label = QLabel("Conductivity")
        cond_label.setAlignment(Qt.AlignCenter)
        self.conductivity_spin = QDoubleSpinBox()
        self.conductivity_spin.setRange(0.01, 100.0)
        self.conductivity_spin.setSingleStep(0.1)
        self.conductivity_spin.setValue(1.00)
        self.conductivity_spin.setSuffix(" J/s°C")

        self.conductor_bar = QFrame()
        self.conductor_bar.setFixedHeight(26)
        self.conductor_bar.setMinimumWidth(160)
        self.conductor_bar.setStyleSheet("background-color: #9e9e9e; border: 1px solid #666;")

        center_visual.addWidget(cond_label)
        center_visual.addWidget(self.conductivity_spin)
        center_visual.addSpacing(12)
        center_visual.addWidget(self.conductor_bar)
        visual_layout.addLayout(center_visual)

        self.right_body_frame = QFrame()
        self.right_body_frame.setFixedSize(130, 170)
        self.right_body_frame.setStyleSheet(
            "background-color: rgb(0, 0, 0); border-radius: 6px; border: 1px solid #333;"
        )
        visual_layout.addWidget(self.right_body_frame)

        self.right_slider = QSlider(Qt.Vertical)
        self.right_slider.setRange(0, 200)
        self.right_slider.setValue(0)
        self.right_slider.valueChanged.connect(self.right_temperature_changed)
        visual_layout.addWidget(self.right_slider)

        main_layout.addLayout(visual_layout)

        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(20)

        left_grid = QGridLayout()
        self.left_temp_label = QLabel("200.0 °C")
        self.left_temp_label.setObjectName("tempDisplay")

        self.left_mass_spin = QDoubleSpinBox()
        self.left_mass_spin.setRange(0.1, 1000.0)
        self.left_mass_spin.setValue(10.00)
        self.left_mass_spin.setSuffix(" kg")

        self.left_hcap_spin = QDoubleSpinBox()
        self.left_hcap_spin.setRange(0.01, 50.0)
        self.left_hcap_spin.setSingleStep(0.05)
        self.left_hcap_spin.setValue(0.40)
        self.left_hcap_spin.setSuffix(" J/kg°C")

        self.left_material_combo = QComboBox()
        self.left_material_combo.addItems(["Custom", "Copper", "Iron", "Aluminum", "Water"])
        self.left_material_combo.currentTextChanged.connect(self.left_material_changed)

        left_grid.addWidget(QLabel("Temp:"), 0, 0)
        left_grid.addWidget(self.left_temp_label, 0, 1)
        left_grid.addWidget(QLabel("Mass:"), 1, 0)
        left_grid.addWidget(self.left_mass_spin, 1, 1)
        left_grid.addWidget(QLabel("H. Cap.:"), 2, 0)
        left_grid.addWidget(self.left_hcap_spin, 2, 1)
        left_grid.addWidget(QLabel("Material:"), 3, 0)
        left_grid.addWidget(self.left_material_combo, 3, 1)
        bottom_layout.addLayout(left_grid)

        buttons_layout = QVBoxLayout()
        buttons_layout.setAlignment(Qt.AlignCenter)
        buttons_layout.setSpacing(8)

        self.start_stop_btn = QPushButton("Start")
        self.start_stop_btn.setCheckable(True)
        self.start_stop_btn.setMinimumWidth(140)
        self.start_stop_btn.clicked.connect(self.start_stop_button_method)

        self.graphs_btn = QPushButton("Graphs")
        self.graphs_btn.setMinimumWidth(140)
        self.graphs_btn.clicked.connect(self.open_graph_window)

        self.about_btn = QPushButton("About")
        self.about_btn.setMinimumWidth(140)
        self.about_btn.clicked.connect(self.open_about_window)

        self.auto_stop_checkbox = QCheckBox("Auto-stop at equilibrium")
        self.auto_stop_checkbox.setChecked(True)

        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #2f855a; font-weight: bold;")

        buttons_layout.addWidget(self.start_stop_btn)
        buttons_layout.addWidget(self.graphs_btn)
        buttons_layout.addWidget(self.about_btn)
        buttons_layout.addWidget(self.auto_stop_checkbox)
        buttons_layout.addWidget(self.status_label)
        bottom_layout.addLayout(buttons_layout)

        right_grid = QGridLayout()
        self.right_temp_label = QLabel("0.0 °C")
        self.right_temp_label.setObjectName("tempDisplay")

        self.right_mass_spin = QDoubleSpinBox()
        self.right_mass_spin.setRange(0.1, 1000.0)
        self.right_mass_spin.setValue(10.00)
        self.right_mass_spin.setSuffix(" kg")

        self.right_hcap_spin = QDoubleSpinBox()
        self.right_hcap_spin.setRange(0.01, 50.0)
        self.right_hcap_spin.setSingleStep(0.05)
        self.right_hcap_spin.setValue(0.40)
        self.right_hcap_spin.setSuffix(" J/kg°C")

        self.right_material_combo = QComboBox()
        self.right_material_combo.addItems(["Custom", "Copper", "Iron", "Aluminum", "Water"])
        self.right_material_combo.currentTextChanged.connect(self.right_material_changed)

        right_grid.addWidget(self.right_temp_label, 0, 0)
        right_grid.addWidget(QLabel("Temp:"), 0, 1)
        right_grid.addWidget(self.right_mass_spin, 1, 0)
        right_grid.addWidget(QLabel("Mass:"), 1, 1)
        right_grid.addWidget(self.right_hcap_spin, 2, 0)
        right_grid.addWidget(QLabel("H. Cap.:"), 2, 1)
        right_grid.addWidget(self.right_material_combo, 3, 0)
        right_grid.addWidget(QLabel("Material:"), 3, 1)
        bottom_layout.addLayout(right_grid)

        main_layout.addLayout(bottom_layout)
        self.setLayout(main_layout)

    def left_material_changed(self, material):
        if material == "Copper":
            self.left_hcap_spin.setValue(0.39)
        elif material == "Iron":
            self.left_hcap_spin.setValue(0.45)
        elif material == "Aluminum":
            self.left_hcap_spin.setValue(0.90)
        elif material == "Water":
            self.left_hcap_spin.setValue(4.18)

    def right_material_changed(self, material):
        if material == "Copper":
            self.right_hcap_spin.setValue(0.39)
        elif material == "Iron":
            self.right_hcap_spin.setValue(0.45)
        elif material == "Aluminum":
            self.right_hcap_spin.setValue(0.90)
        elif material == "Water":
            self.right_hcap_spin.setValue(4.18)

    def set_inputs_enabled(self, enabled):
        self.left_mass_spin.setEnabled(enabled)
        self.left_hcap_spin.setEnabled(enabled)
        self.left_material_combo.setEnabled(enabled)
        self.right_mass_spin.setEnabled(enabled)
        self.right_hcap_spin.setEnabled(enabled)
        self.right_material_combo.setEnabled(enabled)
        self.conductivity_spin.setEnabled(enabled)

    def left_temperature_changed(self):
        temp = self.left_slider.value()
        self.left_temp_label.setText(f"{temp:.1f} °C")
        red = int(temp * 255 / 200)
        self.left_body_frame.setStyleSheet(
            f"background-color: rgb({red}, 0, 0); border-radius: 6px; border: 1px solid #333;"
        )

    def right_temperature_changed(self):
        temp = self.right_slider.value()
        self.right_temp_label.setText(f"{temp:.1f} °C")
        red = int(temp * 255 / 200)
        self.right_body_frame.setStyleSheet(
            f"background-color: rgb({red}, 0, 0); border-radius: 6px; border: 1px solid #333;"
        )

    def start_stop_button_method(self):
        if self.start_stop_btn.isChecked():
            self.start_stop_btn.setText("Stop")
            self.status_label.setText("")
            self.set_inputs_enabled(False)

            self.body1 = Body(
                self.left_mass_spin.value(),
                self.left_hcap_spin.value(),
                float(self.left_slider.value())
            )
            self.body2 = Body(
                self.right_mass_spin.value(),
                self.right_hcap_spin.value(),
                float(self.right_slider.value())
            )

            self.current_time = 0.0
            self.time_history = [self.current_time]
            self.body1_temp_history = [self.body1.temperature]
            self.body2_temp_history = [self.body2.temperature]

            self.timer.start(100)
        else:
            self.start_stop_btn.setText("Start")
            self.set_inputs_enabled(True)
            self.timer.stop()

    def timer_method(self):
        sigma = self.conductivity_spin.value()
        t1 = self.body1.temperature
        t2 = self.body2.temperature

        i1 = sigma * (t2 - t1)
        i2 = sigma * (t1 - t2)

        dq1 = i1 * self.dt
        dq2 = i2 * self.dt

        new_t1 = self.body1.add_heat(dq1)
        new_t2 = self.body2.add_heat(dq2)

        self.current_time += self.dt
        self.time_history.append(self.current_time)
        self.body1_temp_history.append(new_t1)
        self.body2_temp_history.append(new_t2)

        self.left_slider.setValue(int(round(new_t1)))
        self.left_temp_label.setText(f"{new_t1:.1f} °C")
        red1 = int(new_t1 * 255 / 200)
        self.left_body_frame.setStyleSheet(
            f"background-color: rgb({red1}, 0, 0); border-radius: 6px; border: 1px solid #333;"
        )

        self.right_slider.setValue(int(round(new_t2)))
        self.right_temp_label.setText(f"{new_t2:.1f} °C")
        red2 = int(new_t2 * 255 / 200)
        self.right_body_frame.setStyleSheet(
            f"background-color: rgb({red2}, 0, 0); border-radius: 6px; border: 1px solid #333;"
        )

        if self.auto_stop_checkbox.isChecked() and abs(new_t1 - new_t2) < 0.1:
            self.timer.stop()
            self.start_stop_btn.setChecked(False)
            self.start_stop_btn.setText("Start")
            self.set_inputs_enabled(True)
            self.status_label.setText("Equilibrium reached!")

    def open_graph_window(self):
        self.graph_window.show()
        self.graph_window.raise_()

    def open_about_window(self):
        self.about_window.show()
        self.about_window.raise_()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HeatTransfer()
    window.show()
    sys.exit(app.exec())