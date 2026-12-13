import sys
from pathlib import Path

from PySide6 import QtWidgets
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QSlider,
    QVBoxLayout,
    QWidget,
)

app = QApplication(sys.argv)
win = QWidget()
layout = QVBoxLayout(win)
LED_MODES = {
    "Vypnuto": 0,
    "Svítí": 1,
    "Blikání rychlé": 2,
    "Blikání normální": 3,
    "Blikání pomalé": 4,
    "Pulzování pomalé": 8,
    "Pulzování rychlé": 9,
}

max_brightness = 0
brightness = 0
mode = 0


def read_int(path: Path):
    """Vrátí číslo ze souboru, nebo None, když ho nejde přečíst."""
    try:
        return int(path.read_text().strip())
    except (OSError, ValueError):
        return None


def read_led_state(led: Path) -> dict:
    return {
        "brightness": read_int(led / "brightness"),
        "max_brightness": read_int(led / "max_brightness"),
        "mode": read_int(led / "mode"),  # může být None
    }


for led in sorted(Path("/sys/class/leds").glob("gip*")):
    max_brightness = read_int(led / "max_brightness")
    mode = read_int(led / "mode")
    brightness = read_int(led / "brightness")


def set_brightness(brightness):
    path = sorted(Path("/sys/class/leds").glob("gip*"))[0]
    (path / "brightness").write_text(str(brightness))


def set_mode(mode):
    path = sorted(Path("/sys/class/leds").glob("gip*"))[0]
    (path / "mode").write_text(str(mode))


label = QLabel("Jas Xbox tlačítka")
stateNumberLabel = QLabel(brightness.__str__() + "/" + max_brightness.__str__())
modeSelect = QtWidgets.QComboBox()
for name, value in LED_MODES.items():
    modeSelect.addItem(name, value)
slider = QSlider()
slider.setOrientation(Qt.Orientation.Horizontal)
slider.setRange(0, 50)
if brightness is not None:
    slider.setValue(brightness)

if mode is not None:
    index = modeSelect.findData(mode)
    if index >= 0:
        modeSelect.blockSignals(True)
        modeSelect.setCurrentIndex(index)
        modeSelect.blockSignals(False)
slider.valueChanged.connect(lambda v: set_brightness(v))
slider.valueChanged.connect(
    lambda v: stateNumberLabel.setText(v.__str__() + "/" + max_brightness.__str__())
)
modeSelect.currentTextChanged.connect(lambda v: set_mode(LED_MODES.get(v)))
layout.addWidget(modeSelect)
layout.addWidget(label)
layout.addWidget(slider)

layout.addWidget(stateNumberLabel)
win.setWindowTitle("Controller LED Driver")
win.setMinimumWidth(500)
win.show()
sys.exit(app.exec())
