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
)

LEDS_DIR = Path("/sys/class/leds")

LED_MODES = {
    "Vypnuto": 0,
    "Svítí": 1,
    "Blikání rychlé": 2,
    "Blikání normální": 3,
    "Blikání pomalé": 4,
    "Pulzování pomalé": 8,
    "Pulzování rychlé": 9,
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
        print(f"Zápis do {path} selhal (hodnota {value!r}): {e}")


def find_led() -> Path | None:
    leds = sorted(LEDS_DIR.glob("gip*"))
    return leds[0] if leds else None


class LedWindow(QWidget):
    def __init__(self, led: Path | None):
        super().__init__()
        self.led = led
        self.setWindowTitle("Controller LED Driver")
        self.setMinimumWidth(500)

        layout = QVBoxLayout(self)

        if led is None:
            layout.addWidget(QLabel("Nebyl nalezen žádný ovladač (gip*)."))
            return

        self.max_brightness = read_int(led / "max_brightness") or 1
        brightness = read_int(led / "brightness") or 0
        mode = read_int(led / "mode")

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

        layout.addWidget(QLabel("Režim LED"))
        layout.addWidget(self.mode_select)
        layout.addWidget(QLabel("Jas Xbox tlačítka"))
        layout.addWidget(self.slider)
        layout.addWidget(self.value_label)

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


def main() -> None:
    app = QApplication(sys.argv)
    win = LedWindow(find_led())
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
