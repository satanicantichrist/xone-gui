import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QLabel,
    QSlider,
    QVBoxLayout,
    QWidget,
    QFileDialog,
)

LEDS_DIR = Path("/sys/class/leds")

LED_MODES = {
    "Off": 0,
    "On": 1,
    "Blink Fast": 2,
    "Blink Normal": 3,
    "Blink Slow": 4,
    "Pulse Slow": 8,
    "Pulse Fast": 9,
}

def read_int(path: Path) -> int | None:
    try:
        return int(path.read_text().strip())
    except (OSError, ValueError):
        return None


def write_int(path: Path, value: int) -> None:
    try:
        path.write_text(str(value))
    except OSError as e:
        print(f"Write to {path} failed (value {value!r}): {e}")


def find_leds() -> list[Path]:
    leds = sorted(LEDS_DIR.glob("gip*"))
    return leds


class LedWindow(QWidget):
    def __init__(self, leds: list[Path]):
        super().__init__()
        self.leds = leds
        self.setWindowTitle("Controllers LED Driver")
        self.setMinimumWidth(500)

        layout = QVBoxLayout(self)

        if not leds:
            layout.addWidget(QLabel("No LED drivers found (gip*)."))
            return

        self.led_index = 0
        self.led = leds[self.led_index]

        self.max_brightness = read_int(self.led / "max_brightness") or 1
        brightness = read_int(self.led / "brightness") or 0
        mode = read_int(self.led / "mode")

        self.mode_select = QComboBox()
        for name, value in LED_MODES.items():
            self.mode_select.addItem(name, value)
        if mode is not None:
            index = self.mode_select.findData(mode)
            if index >= 0:
                self.mode_select.setCurrentIndex(index)

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(0, self.max_brightness)
        self.slider.setValue(brightness)

        self.value_label = QLabel()
        self.update_label(brightness)

        self.mode_select.currentIndexChanged.connect(self.on_mode_changed)
        self.slider.valueChanged.connect(self.on_brightness_changed)

        layout.addWidget(QLabel("LED Mode"))
        layout.addWidget(self.mode_select)
        layout.addWidget(QLabel("Xbox Button Brightness"))
        layout.addWidget(self.slider)
        layout.addWidget(self.value_label)

        if len(leds) > 1:
            self.led_select = QComboBox()
            for led in leds:
                self.led_select.addItem(led.stem)
            self.led_select.currentIndexChanged.connect(self.on_led_changed)
            layout.addWidget(QLabel("Select LED Controller:"))
            layout.addWidget(self.led_select)

    def update_label(self, value: int) -> None:
        self.value_label.setText(f"{value}/{self.max_brightness}")

    def on_mode_changed(self) -> None:
        mode = self.mode_select.currentData()
        if mode is not None and self.led is not None:
            write_int(self.led / "mode", mode)

    def on_brightness_changed(self, value: int) -> None:
        self.update_label(value)
        if self.led is not None:
            write_int(self.led / "brightness", value)

    def on_led_changed(self, index: int) -> None:
        self.led_index = index
        self.led = self.leds[index]
        self.max_brightness = read_int(self.led / "max_brightness") or 1
        brightness = read_int(self.led / "brightness") or 0
        mode = read_int(self.led / "mode")

        self.mode_select.clear()
        for name, value in LED_MODES.items():
            self.mode_select.addItem(name, value)
        if mode is not None:
            index = self.mode_select.findData(mode)
            if index >= 0:
                self.mode_select.setCurrentIndex(index)

        self.slider.setRange(0, self.max_brightness)
        self.slider.setValue(brightness)

        self.update_label(brightness)


def main() -> None:
    app = QApplication(sys.argv)
    leds = find_leds()
    win = LedWindow(leds)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
