import sys
import os
import pandas as pd
import openpyxl  # Força a inclusão para ficheiros .xlsx
import xlrd
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QComboBox, QLineEdit, QPushButton, 
                             QTableWidget, QTableWidgetItem, QFileDialog, QLabel, QScrollArea)
from PyQt6.QtCore import Qt, pyqtSignal

class FilterRow(QWidget):
    # Signal to notify the main window to remove this row
    remove_requested = pyqtSignal(QWidget)

    def __init__(self, columns, is_first=False):
        super().__init__()
        layout = QHBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        self.setLayout(layout)

        # Logic Operator (AND/OR)
        self.logic_op = QComboBox()
        self.logic_op.addItems(["AND", "OR"])
        self.logic_op.setFixedWidth(60)
        if is_first:
            self.logic_op.setEnabled(False)
            self.logic_op.setStyleSheet("background-color: #f0f0f0; color: #f0f0f0; border: none;")
        layout.addWidget(self.logic_op)

        # Column Selection
        self.column_box = QComboBox()
        self.column_box.addItems(columns)
        self.column_box.setMinimumWidth(150)
        layout.addWidget(self.column_box)

        # Comparison Operator
        self.operator_box = QComboBox()
        self.operator_box.addItems(["==", ">", "<", ">=", "<=", "contains"])
        self.operator_box.setFixedWidth(80)
        layout.addWidget(self.operator_box)

        # Value Input
        self.value_input = QLineEdit()
        self.value_input.setPlaceholderText("Value...")
        layout.addWidget(self.value_input)

        # Remove Button (X)
        self.btn_remove = QPushButton("X")
        self.btn_remove.setFixedWidth(30)
        if is_first:
            self.btn_remove.setEnabled(False)
            self.btn_remove.setStyleSheet("color: #ccc; border: 1px solid #ccc;")
        else:
            self.btn_remove.setStyleSheet("color: white; background-color: #d32f2f; font-weight: bold; border-radius: 3px;")
            self.btn_remove.clicked.connect(lambda: self.remove_requested.emit(self))
        layout.addWidget(self.btn_remove)

class ImageFilterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Data Selection Tool")
        self.setGeometry(100, 100, 1150, 750)
        self.df = None
        self.current_filtered_df = None
        self.filter_rows = []
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        
        # File Loading
        top_layout = QHBoxLayout()
        self.btn_load = QPushButton("Load Excel File (.xlsx)")
        self.btn_load.setFixedHeight(40)
        self.btn_load.clicked.connect(self.load_file)
        
        self.lbl_file_name = QLabel("No file selected")
        self.lbl_file_name.setStyleSheet("color: #666; font-style: italic; margin-left: 10px;")
        
        top_layout.addWidget(self.btn_load)
        top_layout.addWidget(self.lbl_file_name, 1)
        main_layout.addLayout(top_layout)

        # Filter Criteria Area
        main_layout.addWidget(QLabel("Define Filtering Criteria (Sequential Funnel Logic):"))
        self.scroll = QScrollArea()
        self.filter_container = QWidget()
        self.filter_layout = QVBoxLayout()
        self.filter_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.filter_container.setLayout(self.filter_layout)
        self.scroll.setWidgetResizable(True)
        self.scroll.setWidget(self.filter_container)
        self.scroll.setFixedHeight(250)
        main_layout.addWidget(self.scroll)

        # Controls
        ctrl_layout = QHBoxLayout()
        self.btn_add_filter = QPushButton("+ Add Filter Row")
        self.btn_add_filter.clicked.connect(lambda: self.add_filter_row(is_first=False))
        
        self.btn_run = QPushButton("Run Filter")
        self.btn_run.setStyleSheet("background-color: #2E7D32; color: white; font-weight: bold;")
        self.btn_run.setFixedHeight(30)
        self.btn_run.clicked.connect(self.apply_filters)
        
        ctrl_layout.addWidget(self.btn_add_filter)
        ctrl_layout.addWidget(self.btn_run)
        main_layout.addLayout(ctrl_layout)

        # Results Label & Table
        self.result_label = QLabel("Results: (0 rows found)")
        main_layout.addWidget(self.result_label)
        self.result_table = QTableWidget()
        main_layout.addWidget(self.result_table)

        # Export Button
        self.btn_export = QPushButton("Export Selection to Excel")
        self.btn_export.setFixedHeight(40)
        self.btn_export.setStyleSheet("background-color: #1565C0; color: white; font-weight: bold;")
        self.btn_export.clicked.connect(self.export_results)
        main_layout.addWidget(self.btn_export)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

    def load_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Excel Database", "", "Excel Files (*.xlsx *.xls)")
        if file_path:
            try:
                # Determinar o motor (engine) com base na extensão
                # .xlsx -> openpyxl | .xls -> xlrd
                engine = 'openpyxl' if file_path.endswith('.xlsx') else 'xlrd'
                excel_data = pd.ExcelFile(file_path, engine=engine)
                # Tenta a folha específica ou a primeira disponível
                sheet = 'naps_ratings' if 'naps_ratings' in excel_data.sheet_names else excel_data.sheet_names[0]
                self.df = pd.read_excel(file_path, sheet_name=sheet, engine=engine)
                self.lbl_file_name.setText(f"Active File: {os.path.basename(file_path)}")
                self.lbl_file_name.setStyleSheet("color: #2E7D32; font-weight: bold;")
                # Reset current filters
                for row in self.filter_rows:
                    row.setParent(None)
                self.filter_rows = []
                self.add_filter_row(is_first=True)
            except Exception as e:
                # Mensagem de erro mais amigável caso falte alguma biblioteca no sistema
                error_msg = str(e)
                if "openpyxl" in error_msg.lower():
                    error_msg = "Error: openpyxl library missing. Please install it."
                elif "xlrd" in error_msg.lower():
                    error_msg = "Error: xlrd library missing for .xls files."
                
                self.lbl_file_name.setText(f"Error: {error_msg}")
                self.lbl_file_name.setStyleSheet("color: #d32f2f;")

    def add_filter_row(self, is_first=False):
        if self.df is not None:
            row = FilterRow(self.df.columns.tolist(), is_first)
            row.remove_requested.connect(self.remove_filter_row)
            self.filter_rows.append(row)
            self.filter_layout.addWidget(row)

    def remove_filter_row(self, row_widget):
        if row_widget in self.filter_rows:
            self.filter_rows.remove(row_widget)
        row_widget.setParent(None)
        row_widget.deleteLater()

    def apply_filters(self):
        if self.df is None: return
        
        results = self.df.copy()
        applied_any = False

        try:
            for i, row in enumerate(self.filter_rows):
                col = row.column_box.currentText()
                op = row.operator_box.currentText()
                val = row.value_input.text().strip()
                logic = row.logic_op.currentText()

                if not val: continue
                applied_any = True

                series = self.df[col]
                is_numeric = pd.api.types.is_numeric_dtype(series)

                # Create Boolean Mask
                if is_numeric:
                    try:
                        f_val = float(val)
                        if op == "==": mask = (series == f_val)
                        elif op == ">": mask = (series > f_val)
                        elif op == "<": mask = (series < f_val)
                        elif op == ">=": mask = (series >= f_val)
                        elif op == "<=": mask = (series <= f_val)
                        else: mask = (series == f_val)
                    except: continue
                else:
                    # String processing (case-insensitive & strip)
                    s_str = series.astype(str).str.strip().str.lower()
                    v_str = val.lower()
                    if op == "==": mask = (s_str == v_str)
                    elif op == "contains": mask = (s_str.str.contains(v_str, na=False))
                    else: mask = (s_str == v_str)

                # Apply Mask Sequentially
                if i == 0:
                    results = self.df[mask]
                else:
                    if logic == "AND":
                        # Intersection
                        results = results[results.index.isin(self.df[mask].index)]
                    else: 
                        # Union
                        results = pd.concat([results, self.df[mask]]).drop_duplicates()

            if not applied_any:
                results = self.df

            self.current_filtered_df = results
            self.display_results(results)
            self.result_label.setText(f"Results: ({len(results)} rows found)")

        except Exception as e:
            self.result_label.setText(f"Filter Error: {str(e)}")

    def display_results(self, df):
        # Limit preview for performance (200 rows)
        display_count = min(len(df), 200)
        self.result_table.setRowCount(display_count)
        self.result_table.setColumnCount(df.shape[1])
        self.result_table.setHorizontalHeaderLabels(df.columns)
        for i in range(display_count):
            for j in range(df.shape[1]):
                self.result_table.setItem(i, j, QTableWidgetItem(str(df.iloc[i, j])))

    def export_results(self):
        if self.current_filtered_df is not None and not self.current_filtered_df.empty:
            path, _ = QFileDialog.getSaveFileName(self, "Export Selection", "filtered_results.xlsx", "Excel Files (*.xlsx)")
            if path:
                self.current_filtered_df.to_excel(path, index=False)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ImageFilterApp()
    window.show()
    sys.exit(app.exec())
    