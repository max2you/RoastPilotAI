from PySide6.QtWidgets import QApplication
from ui.dashboard import Dashboard

app = QApplication([])

window = Dashboard()
window.show()

app.exec()