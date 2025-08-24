import sys
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QListWidget,
    QCheckBox,
    QMessageBox,
)
from PySide6.QtGui import QFont, QPalette, QColor
from PySide6.QtCore import Qt

from combatdice import CombatDice, RollResult, UNICODE_FACE_STRINGS, Roll
from common import OutFormat

HISTORY_FILE = "./roll_history"

class FalloutGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Fallout Dice Roller")
        self.setGeometry(100, 100, 800, 600)
        self.current_roll_result: RollResult | None = None
        self.dice_checkboxes: list[QCheckBox] = []

        # --- Main Widget and Layout ---
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)

        # --- Title ---
        title_label = QLabel("Fallout Dice Roller")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # --- Roll Controls ---
        roll_control_layout = QHBoxLayout()
        main_layout.addLayout(roll_control_layout)

        self.num_dice_input = QLineEdit("2")
        self.num_dice_input.setFixedWidth(50)
        roll_button = QPushButton("Roll Dice")
        roll_button.clicked.connect(self.roll_dice) # Connect the button

        roll_control_layout.addWidget(QLabel("Number of Dice:"))
        roll_control_layout.addWidget(self.num_dice_input)
        roll_control_layout.addWidget(roll_button)
        roll_control_layout.addStretch()

        # --- Dice Display ---
        self.dice_display_layout = QHBoxLayout()
        main_layout.addLayout(self.dice_display_layout)

        # --- Results Display ---
        self.results_display = QTextEdit()
        self.results_display.setReadOnly(True)
        main_layout.addWidget(self.results_display)

        # --- Reroll Button ---
        self.reroll_button = QPushButton("Reroll Selected")
        self.reroll_button.clicked.connect(self.reroll_dice)
        main_layout.addWidget(self.reroll_button)

        # --- History View ---
        history_layout = QVBoxLayout()
        main_layout.addLayout(history_layout)

        history_layout.addWidget(QLabel("Roll History"))
        self.history_view = QListWidget()
        history_layout.addWidget(self.history_view)

        clear_history_button = QPushButton("Clear History")
        clear_history_button.clicked.connect(self.clear_history)
        history_layout.addWidget(clear_history_button)

        self.update_history_view() # Load history on startup

    def reroll_dice(self):
        if not self.current_roll_result:
            return

        selected_indices = [i for i, checkbox in enumerate(self.dice_checkboxes) if checkbox.isChecked()]

        if not selected_indices:
            return # Or show a message

        new_rolls = self.current_roll_result.rolls.copy()
        for i in selected_indices:
            new_rolls[i] = CombatDice.roll_single()

        self.current_roll_result = RollResult(new_rolls)
        self.update_dice_display(self.current_roll_result)
        self.update_results_text(self.current_roll_result)
        self.save_roll_to_history(self.current_roll_result)
        self.update_history_view()

    def roll_dice(self):
        try:
            num_dice = int(self.num_dice_input.text())
            if num_dice <= 0:
                self.results_display.setText("Please enter a positive number of dice.")
                return
        except ValueError:
            self.results_display.setText("Invalid input. Please enter a number.")
            return

        self.current_roll_result = CombatDice.roll(num_dice)
        self.update_dice_display(self.current_roll_result)
        self.update_results_text(self.current_roll_result)
        self.save_roll_to_history(self.current_roll_result)
        self.update_history_view()

    def update_dice_display(self, result: RollResult):
        # Clear previous checkboxes and their layout
        for i in reversed(range(self.dice_display_layout.count())):
            widget = self.dice_display_layout.itemAt(i).widget()
            if widget is not None:
                widget.setParent(None)
        self.dice_checkboxes.clear()

        for roll in result.rolls:
            face = UNICODE_FACE_STRINGS.get(roll, f"{roll.damage} {roll.effects}")
            checkbox = QCheckBox(face)
            self.dice_checkboxes.append(checkbox)
            self.dice_display_layout.addWidget(checkbox)
        # self.dice_display_layout.addStretch() # remove stretch to keep dice together

    def update_results_text(self, result: RollResult):
        # Create report string without the individual rolls part
        report = f'Total damage: {result.total.damage}\n'
        if result.effect_triggered:
            report += f'Total effects: {result.total.effects}'
        else:
            report += f'No effects'
        self.results_display.setText(report)

    def save_roll_to_history(self, result: RollResult):
        with open(HISTORY_FILE, "a") as f:
            f.write(f"{result.serialize()}\n")

    def update_history_view(self):
        self.history_view.clear()
        try:
            with open(HISTORY_FILE, "r") as f:
                lines = f.readlines()
                for line in reversed(lines): # Show most recent first
                    result = RollResult.deserialize(line.strip())
                    # Create a compact string for the history view
                    history_str = f"({result.total.damage} dmg, {result.total.effects} eff) <-- {result.rolls_string(UNICODE_FACE_STRINGS)}"
                    self.history_view.addItem(history_str)
        except FileNotFoundError:
            pass # No history yet

    def clear_history(self):
        reply = QMessageBox.question(self, 'Clear History',
                                     "Are you sure you want to clear the entire roll history?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                     QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            try:
                with open(HISTORY_FILE, "w") as f:
                    f.truncate(0)
                self.update_history_view()
            except FileNotFoundError:
                pass # Already cleared

STYLESHEET = """
QWidget {
    background-color: #1a1a1a;
    color: #32cd32; /* Lime Green */
    font-family: "Monospace", "Courier New";
    font-size: 14pt;
}
QMainWindow {
    background-color: #000000;
}
QLabel {
    background-color: transparent;
}
QPushButton {
    background-color: #2a2a2a;
    border: 1px solid #32cd32;
    padding: 5px;
    min-width: 80px;
}
QPushButton:hover {
    background-color: #3a3a3a;
}
QPushButton:pressed {
    background-color: #4a4a4a;
}
QLineEdit {
    background-color: #2a2a2a;
    border: 1px solid #32cd32;
    padding: 5px;
}
QTextEdit, QListWidget {
    background-color: #2a2a2a;
    border: 1px solid #32cd32;
}
QListWidget::item {
    padding: 5px;
}
QListWidget::item:selected {
    background-color: #32cd32;
    color: #1a1a1a;
}
QCheckBox {
    font-size: 18pt;
}
QCheckBox::indicator {
    width: 20px;
    height: 20px;
}
QCheckBox::indicator:unchecked {
    background-color: #2a2a2a;
    border: 1px solid #32cd32;
}
QCheckBox::indicator:checked {
    background-color: #32cd32;
    border: 1px solid #32cd32;
}
"""

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    window = FalloutGUI()
    window.show()
    sys.exit(app.exec())
