from PySide6.QtWidgets import QApplication, QLabel

app = QApplication([])

label = QLabel("☕ RoastPilot AI Alpha")
label.resize(500,120)
label.show()

app.exec()
