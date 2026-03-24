import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QLineEdit, QMessageBox, QGridLayout, QTableWidget, QTableWidgetItem,
    QStackedWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QSizePolicy
from PyQt6.QtGui import QPixmap, QFont
from PIL import Image, ImageDraw, ImageFont
import json
import os
from datetime import datetime

# belangrijk om in de terminal pip- install .... te doen voor functies die nog niet zijn gedownload
# ook belangrijk om file locaties aan te passen, deze staan nu voor mijn eigen computer dus werkt niet op een andere, dit zijn de lijnen code waar die moeten worden aangepast:
# pas lijnen 674, 1008, 1258, 1846, 1910, 1921 (of doe ctrl + f en dan C:) aan naar eigen computer


# ==========================================================
# CLEAR LAYOUT
# ==========================================================
# Deze functie verwijderd alle widgets van een layout om het geheugen optimaal te houden

def clear_layout(layout):
    while layout.count():
        item = layout.takeAt(0)
        widget = item.widget()
        if widget is not None:
            widget.deleteLater()
        else:
            child_layout = item.layout()
            if child_layout is not None:
                clear_layout(child_layout)

# ==========================================================
# NAAM INPUT SCHERM: Operator login
# ==========================================================

class NameInput(QWidget):
    def __init__(self, parent_stack):
        super().__init__()
        self.parent_stack = parent_stack
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Maak een label voor instructie
        lbl = QLabel("Scan id card of fill in id number")
        font = QFont("Segoe UI", 24)
        font.setBold(False)
        lbl.setFont(font)
        layout.addWidget(lbl)

        # Maak het veld waar het ID nummer moet worden ingevuld
        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("Id number")
        f = self.input_name.font()
        f.setPointSize(26)
        self.input_name.setFont(f)
        self.input_name.setFixedWidth(600)
        layout.addWidget(self.input_name)

        # Maak 'continue' knop
        btn = QPushButton("Continue")
        btn.setMinimumHeight(100)
        btn.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border-radius: 12px;
                border: 2px solid #1e7e34;
            }
            QPushButton:hover {
                background-color: #3cd65d;
            }
            QPushButton:pressed {
                background-color: #1e7e34;
            }
        """)
        btn.clicked.connect(self.save_name)
        layout.addWidget(btn)

    # Dit slaat de operator nummer op voor de sessie en valideerd dat het niet leeg is
    # Dit zorgt er ook voor dat het ID nummer van de operator standaard rechts onderin het scherm staat
    def save_name(self):
        name = self.input_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Please enter a name")
            return
        main_window = self.parent_stack.parent()
        main_window.operator_name = name
        main_window.operator_label.setText(f"Operator: {name}")
        main_window.operator_label.show()
        
        # Dit zorgt ervoor dat er standaard het ID nummer van de operator rechts onderin het scherm staat
        margin = 30
        main_window.operator_label.adjustSize()
        main_window.operator_label.move(
            main_window.width() - main_window.operator_label.width() - margin,
            main_window.height() - main_window.operator_label.height() - margin
            )
        main_window.operator_locked = True
        # Ga naar het volgende scherm
        self.parent_stack.setCurrentIndex(1)

# ==========================================================
# MAIN MENU SCHERM
# ==========================================================   
# Op het main menu komen de volgende opties te staan:
# Input new blood sample, Insert new plate, view current configuration, start opentrons program, logout
class BeginMenu(QWidget):
    def __init__(self, parent_stack):
        super().__init__()
        self.parent_stack = parent_stack
        self.setStyleSheet("background-color: #F0F0F0;")
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Hier wordt de bovenste text gegenereerd
        title = QLabel("Erasmus MC Sample Filtering Workflow")
        title.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # Dit is de font en groote van alle tekst op de knoppen, dit wordt 1 keer gedefinieerd zodat het overal gelijk is
        btn_font = QFont()
        btn_font.setPointSize(18)

        # Input new patient knop:
        btn_input = QPushButton("Input new blood sample")
        btn_input.setFixedSize(400, 100)
        btn_input.setFont(btn_font)
        btn_input.setStyleSheet("""
            QPushButton {
                background-color: #5CA0D6;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #013e94;
            }
            QPushButton:pressed {
                background-color: #002963;
            }
        """)
        btn_input.clicked.connect(lambda: self.parent_stack.setCurrentIndex(2))
        layout.addWidget(btn_input, alignment=Qt.AlignmentFlag.AlignCenter)

        # New plate knop:
        btn_plate = QPushButton("Insert a new plate")
        btn_plate.setFixedSize(400, 100)
        btn_plate.setFont(btn_font)
        btn_plate.setStyleSheet("""
            QPushButton {
                background-color: #368ac7;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #013e94;
            }
            QPushButton:pressed {
                background-color: #002963;
            }
        """)        
        btn_plate.clicked.connect(self.new_plate)
        layout.addWidget(btn_plate, alignment=Qt.AlignmentFlag.AlignCenter)

        # Reset Buffer Count knop:
        btn_reset_buffer = QPushButton("Reset buffer and filter counters")
        btn_reset_buffer.setFixedSize(400, 100)
        btn_reset_buffer.setFont(btn_font)
        btn_reset_buffer.setStyleSheet(btn_plate.styleSheet())
        btn_reset_buffer.clicked.connect(self.reset_buffer_counter)
        layout.addWidget(btn_reset_buffer, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # View configuration knop:
        btn_config = QPushButton("View current configuration")
        btn_config.setFixedSize(400, 100)
        btn_config.setFont(btn_font)
        btn_config.setStyleSheet(btn_plate.styleSheet())
        btn_config.clicked.connect(self.view_configuration)
        layout.addWidget(btn_config, alignment=Qt.AlignmentFlag.AlignCenter)

        # Start Opentrons knop:
        btn_start = QPushButton("Start program on Opentrons")
        btn_start.setFixedSize(400, 100)
        btn_start.setFont(btn_font)
        btn_start.setStyleSheet("""
            QPushButton {
                background-color: #4682B4;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #013e94;
            }
            QPushButton:pressed {
                background-color: #002963;
            }
        """)
        btn_start.clicked.connect(self.start_program)
        layout.addWidget(btn_start, alignment=Qt.AlignmentFlag.AlignCenter)

        
        # Logout knop:
        btn_logout = QPushButton("Logout")
        btn_logout.setFixedSize(400, 100)
        btn_logout.setFont(btn_font)
        btn_logout.setStyleSheet("""
            QPushButton {
                background-color: #1C7ED6;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #013e94;
            }
            QPushButton:pressed {
                background-color: #002963;
            }
        """)
        btn_logout.clicked.connect(self.logout_operator)
        layout.addWidget(btn_logout, alignment=Qt.AlignmentFlag.AlignCenter)

    # Reset de positie van de buffer en filter plate
    def reset_buffer_counter(self):
        lab_widget = self.parent_stack.widget(2)
        reply = QMessageBox.question(
            self,
            "Reset Buffer and filter counters",
            "This will reset the buffer and filter counters to A1.\n Make sure you change the entire buffer rack and filter plate. \n Are you sure?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        lab_widget.buffer_counter = 0
        QMessageBox.information(self, "Buffer and Filter Counters", "Buffer and filter counters reset to A1.")
        
    # logt de operator uit en gaat terug naar het login scherm 
    def logout_operator(self):
        main_window = self.parent_stack.parent()
        main_window.operator_name = ""
        main_window.operator_locked = False
        main_window.operator_label.hide()
        # Go back to operator login
        self.parent_stack.setCurrentIndex(0)


# ==========================================================
# NEW PLATE KNOP hard reset van alle patient gegevens (behalve gebruikte tips en buffer posities)
# ==========================================================
    def new_plate(self):
        lab_widget = self.parent_stack.widget(2)
        reply = QMessageBox.question(
            self,
            "New Plate",
            "This will DELETE all patient data.\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return 
        # Als de gebruiker op ja heeft geklikt dan: HARD RESET
        lab_widget.patients.clear()
        lab_widget.occupied_24.clear()
        lab_widget.occupied_96.clear()
        lab_widget.selected_96.clear()
        lab_widget.current_patient = {
            "patient_id": "",
            "source_well": None,
            "target_wells": []
        }

        plate_widget = self.parent_stack.widget(3)
        plate_widget.setup("both", new_plate=True)
        QMessageBox.information(self, "New Plate", "New plate created.")
        self.parent_stack.setCurrentIndex(3)

# ==========================================================
# VIEW CURRENT CONFIGURATION KNOP
# ==========================================================
    def view_configuration(self):
        lab_widget = self.parent_stack.widget(2)
        if not lab_widget.patients:
            QMessageBox.information(self, "Configuration", "No patients loaded.")
            return

        # Maakt de window om de configuratie te laten zien
        self.config_dialog = QWidget()
        dialog = self.config_dialog
        dialog.setWindowTitle("Current Configuration")
        dialog.resize(700, 400)
        layout = QVBoxLayout(dialog)
        
        # maakt de tabel met 3 rijen: ID, source, target
        table = QTableWidget(len(lab_widget.patients), 4)
        table.setHorizontalHeaderLabels([
            "Patient ID",
            "Blood sample position", "MALDI-TOF target", "Buffer position"
        ])
        for r, p in enumerate(lab_widget.patients):
            table.setItem(r, 0, QTableWidgetItem(p["patient_id"]))
            table.setItem(r, 1, QTableWidgetItem(p["source_well"]))
            table.setItem(r, 2, QTableWidgetItem(", ".join(p["target_wells"])))
            table.setItem(r, 3, QTableWidgetItem(p["buffer_position"]))
        layout.addWidget(table)
        
        # close knop
        btn_close = QPushButton("Close")
        btn_close.clicked.connect(dialog.close)
        layout.addWidget(btn_close)
        dialog.show()

# ==========================================================
# START OPENTRONS KNOP
# ==========================================================

    def start_program(self):
        lab_widget = self.parent_stack.widget(2)

        if not lab_widget.patients:
            QMessageBox.warning(self, "Error", "No patients registered!")
            return
    
        reply = QMessageBox.question(
            self,
            "Confirm positions",
            "Do you want to confirm positions for all patients?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        # Maakt plaatje van de buffer en bloed positie van alle patienten in 1
        combined_image_path = lab_widget.generate_deck_layout_image()
    
        # Maakt de popup
        img_dialog = QWidget()
        img_dialog.setWindowTitle("Deck Layout Preview - All Patients")
        img_dialog.resize(900, 700)
        layout = QVBoxLayout(img_dialog)
        title = QLabel("Combined Deck Layout for All Patients")
        title_font = title.font()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Laat plaatje zien op de popup
        pixmap = QPixmap(combined_image_path)
        pixmap = pixmap.scaled(850, 450, Qt.AspectRatioMode.KeepAspectRatio)
        lbl = QLabel()
        lbl.setPixmap(pixmap)
        layout.addWidget(lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # Laat tabel zien met dezelfde informatie als view current configuration
        table = QTableWidget(len(lab_widget.patients), 4)
        table.setHorizontalHeaderLabels([
            "Patient ID", "Blood Sample", "Buffer Position", "MALDI-TOF Targets"
        ])
        table.setMaximumHeight(150)
        
        for r, p in enumerate(lab_widget.patients):
            table.setItem(r, 0, QTableWidgetItem(p["patient_id"]))
            table.setItem(r, 1, QTableWidgetItem(p["source_well"]))
            table.setItem(r, 2, QTableWidgetItem(p["buffer_position"]))
            table.setItem(r, 3, QTableWidgetItem(", ".join(p["target_wells"])))
            
        layout.addWidget(QLabel("Patient Configuration:"))
        layout.addWidget(table)
    
        btn_layout = QHBoxLayout()
        
        btn_cancel = QPushButton("Cancel")
        btn_cancel.clicked.connect(img_dialog.close)
        btn_cancel.setMinimumHeight(50)
        btn_cancel.setFont(QFont("Segoe UI", 14))
        btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #D9534F;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover { background-color: #C3413B; }
            QPushButton:pressed { background-color: #A2302E; }
        """)
        btn_layout.addWidget(btn_cancel)
    
        btn_confirm = QPushButton("Confirm & Export")
        btn_confirm.clicked.connect(lambda: self.confirm_and_export(lab_widget, img_dialog))
        btn_confirm.setMinimumHeight(50)
        btn_confirm.setFont(QFont("Segoe UI", 14))
        btn_confirm.setStyleSheet("""
            QPushButton {
                background-color: #5CB85C;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover { background-color: #4AA64A; }
            QPushButton:pressed { background-color: #398B39; }
        """)
        btn_layout.addWidget(btn_confirm)
    
        layout.addLayout(btn_layout)
        img_dialog.show()    

    #exporteerd de python script en de .json met de tijd in de naam van de bestanden
    def confirm_and_export(self, lab_widget, dialog):
        date_time_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        lab_widget.export_plate_config()
        lab_widget.export_plate_config_json()
        
        MINUTES_PER_PATIENT = 4
        num_patients = len(lab_widget.patients)
        total_minutes = num_patients * MINUTES_PER_PATIENT
        hours = total_minutes // 60
        minutes = total_minutes % 60
        
        if hours > 0:
            time_str = f"{hours}h {minutes}min"
        else:
            time_str = f"{minutes}min"
    
        QMessageBox.information(
            dialog,
            "Opentrons",
            f"plate_config_{date_time_str}.py exported.\n"
            f"Upload this file to the Opentrons robot.\n\n"
            f"Estimated run time: {time_str}"
        )
        dialog.close()

# ==========================================================
# PLATE SELECTION KNOP
# ==========================================================
# Dit is voor de input new plate menu en zorgt ervoor dat al occupied wells worden aangegeven
class PlateSelection(QWidget):
    def __init__(self,parent_stack,lab_widget):
        super().__init__()
        self.parent_stack=parent_stack
        self.lab_widget=lab_widget
        self.main_layout=QVBoxLayout(self)
        self.temp_occupied_24=set()
        self.temp_occupied_96=set()
        self.btns_24=[]
        self.btns_96=[]
        self.current_plate_opt="both"

    def setup(self,opt, new_plate=False):
        clear_layout(self.main_layout)
        self.current_plate_opt=opt
        self.main_layout.addWidget(QLabel(f"Plate selection: {opt}"))

        if new_plate:
            self.temp_occupied_24=set()
            self.temp_occupied_96=set()
            
        # 24 well plate bloed input plaat
        if opt in ("24","both"):
            self.main_layout.addWidget(QLabel("24-Well plate, optional: click to mark occupied"))
            grid24=QGridLayout()
            self.btns_24=[]
            for r,row in enumerate(["A","B","C","D"]):
                for c,col in enumerate(range(1,7)):
                    well=f"{row}{col}"
                    btn=QPushButton(well)
                    btn.setFixedSize(80,60)
                    btn.clicked.connect(lambda checked,b=btn,w=well: self.toggle_24(b,w))
                    grid24.addWidget(btn,r,c)
                    self.btns_24.append(btn)
            self.main_layout.addLayout(grid24)
        # 96 well plate (maldi-tof plate)
        if opt in ("96","both"):
            self.main_layout.addWidget(QLabel("MALDI-TOF target plate, optional: click to mark occupied"))
            grid96=QGridLayout()
            self.btns_96=[]
            for r,row in enumerate(list("ABCDEFGH")):
                for c,col in enumerate(range(1,13)):
                    well=f"{row}{col}"
                    btn=QPushButton(well)
                    btn.setFixedSize(50,40)
                    btn.clicked.connect(lambda checked,b=btn,w=well: self.toggle_96(b,w))
                    grid96.addWidget(btn,r,c)
                    self.btns_96.append(btn)
            self.main_layout.addLayout(grid96)

        # Terug naar menu knop
        btn_font = QFont()
        btn_font.setPointSize(18)  
        bar=QHBoxLayout()
        btn_back = QPushButton("Back to Menu")
        btn_back.clicked.connect(lambda:self.parent_stack.setCurrentIndex(1))
        btn_back.setMinimumHeight(100)
        btn_back.setFont(QFont("Segoe UI", 22))
        btn_back.setStyleSheet("""
            QPushButton {
                background-color: #D9534F;  /* soft red */
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #C3413B;
            }
            QPushButton:pressed {
                background-color: #A2302E;
            }
        """)
        btn_back.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(btn_back)
        
        # Save knop
        btn_save = QPushButton("Save")
        btn_save.clicked.connect(self.commit_plate)
        btn_save.setMinimumHeight(100)
        btn_save.setFont(QFont("Segoe UI", 22))
        btn_save.setStyleSheet("""
            QPushButton {
                background-color: #5CB85C;  /* soft green */
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #4AA64A;
            }
            QPushButton:pressed {
                background-color: #398B39;
            }
        """)
        btn_save.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(btn_save)
        
        self.main_layout.addLayout(bar)

    # Zorgt ervoor dat je een 24 well plate kan selecteren
    def toggle_24(self, btn, well):
        if well in self.temp_occupied_24:
            self.temp_occupied_24.remove(well)
            btn.setStyleSheet("")
        else:
            self.temp_occupied_24.add(well)
            btn.setStyleSheet("background-color: lightblue")
            
    # Zorgt ervoor dat je een maldi target plate kan selecteren
    def toggle_96(self, btn, well):
        if well in self.temp_occupied_96:
            self.temp_occupied_96.remove(well)
            btn.setStyleSheet("")
        else:
            self.temp_occupied_96.add(well)
            btn.setStyleSheet("background-color: lightblue")

    # Slaat de informatie op
    def commit_plate(self):
        self.lab_widget.occupied_24=self.temp_occupied_24.copy()
        self.lab_widget.occupied_96=self.temp_occupied_96.copy()
        QMessageBox.information(self,"Plate Setup","New plate configuration saved! Previous data cleared.")
        self.parent_stack.setCurrentIndex(1)

# ==========================================================
# INPUT NEW PATIENT knop
# ==========================================================
# hier wordt het python script gegenereerd en de stappen voor new patient input
class LabApp(QWidget):
    def __init__(self, parent_stack):
        super().__init__()
        self.parent_stack = parent_stack
        self.patients = []
        self.tip_order = [f"{row}{col}" for row in "ABCDEFGH" for col in range(1,13)]
        self.tip_counter = 0
        
        self.buffer_order = [f"{row}{col}" for row in "ABCD" for col in range(1,7)]
        self.buffer_counter = 0
        
        self.current_patient = {
            "patient_id": "",
            "buffer_code": "",
            "buffer_position": None,
            "source_well": None,
            "target_wells": []
        }
        
        self.occupied_24 = set()
        self.occupied_96 = set()
        self.selected_24 = []
        self.selected_96 = []
        self.step = 1
        self.main_layout = QVBoxLayout(self)
        self.render_step()
        self.custom_labware = self.generate_96_well_labware()
        
        # Dit is de functie die voor alle patienten het plaatje van waar het bloed en buffer staan maakt
    def generate_deck_layout_image(self):

        IMG_WIDTH = 600
        IMG_HEIGHT = 500
        BG_COLOR = "white"
        
        SLOT_W = 120
        SLOT_H = 80
        MARGIN_X = 40
        MARGIN_Y = 40
        GAP = 20
        
        DEFAULT_COLOR = "#e0e0e0"
        BLOOD_COLOR = "#c62828"
        BUFFER_COLOR = "#f9a825"
        
        img = Image.new("RGB", (IMG_WIDTH, IMG_HEIGHT), BG_COLOR)
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("arial.ttf", 14)
        except IOError:
            font = ImageFont.load_default()

        slot_positions = {
            1: (0, 3), 2: (1, 3), 3: (2, 3),
            4: (0, 2), 5: (1, 2), 6: (2, 2),
            7: (0, 1), 8: (1, 1), 9: (2, 1),
            10: (0, 0), 11: (1, 0)
        }

        row_letters = ["A", "B", "C", "D"]
        
        def well_position_to_index(well):
            row = row_letters.index(well[0].upper())
            col = int(well[1]) - 1
            return row, col

        for slot, (gx, gy) in slot_positions.items():
            x1 = MARGIN_X + gx * (SLOT_W + GAP)
            y1 = MARGIN_Y + gy * (SLOT_H + GAP)
            x2 = x1 + SLOT_W
            y2 = y1 + SLOT_H
            
            draw.rectangle([x1, y1, x2, y2], fill=DEFAULT_COLOR, outline="black", width=2)
            draw.text((x1 + 5, y1 + 5), f"Slot {slot}", fill="black", font=font)
        
            # tekent de 24 well plates
            if slot in (1, 2, 6):
                wells_per_row = 6
                wells_per_col = 4
                well_gap = 3
                well_w = (SLOT_W - (wells_per_row + 1) * well_gap) / wells_per_row
                well_h = (SLOT_H - (wells_per_col + 1) * well_gap) / wells_per_col
                
                for row in range(wells_per_col):
                    for col in range(wells_per_row):
                        wx1 = x1 + well_gap + col * (well_w + well_gap)
                        wy1 = y1 + well_gap + row * (well_h + well_gap)
                        wx2 = wx1 + well_w
                        wy2 = wy1 + well_h
                        
                        fill_color = "#ffffff"
                        
                        # Doet het voor alle patienten
                        for p in self.patients:
                            # Bloed in slot 1
                            if slot == 1 and p.get("source_well"):
                                pr, pc = well_position_to_index(p["source_well"])
                                if pr == row and pc == col:
                                    fill_color = BLOOD_COLOR
                                    # Buffer in slot 2 and slot 6
                            if p.get("buffer_position") and slot in (2, 6):
                                pr, pc = well_position_to_index(p["buffer_position"])
                                if pr == row and pc == col:
                                    fill_color = BUFFER_COLOR

                        draw.rectangle([wx1, wy1, wx2, wy2], outline="black", width=1, fill=fill_color)

        # Zorgt ervoor dat er nog een plaatje als backup wordt opgeslagen, deze wordt ook gebruikt 
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"deck_layout_{timestamp}.png"
        output_dir = r"C:\Users\Joost\Documenten\Plate_config_Json\Plate_config_pictures" # pas deze aan naar een map waar alle plaatjes in kunnen worden opgeslagen. Ik heb bijvoorbeeld een grote map met alle .py en .json bestanden en daarin nog een mapje met alle plaatjes gedaan, dan staat alles bij elkaar.
        os.makedirs(output_dir, exist_ok=True)
        full_path = os.path.join(output_dir, filename)
        img.save(full_path)
        return full_path


    # ==========================================================
    # GENEREER METADATA
    # ==========================================================
    # Genereer alle custom labware
    
    # Maldi-TOF plaat
    def generate_96_well_labware(self):
        labware = {
            "schemaVersion": 2,
            "metadata": {
                "name": "maldi_96_wellplate_10ul",
                "displayName": "MALDI 96 Well Plate 10 µL",
                "displayCategory": "wellPlate",
                "displayVolumeUnits": "\u00B5L",
                "tags": []
                },
            "brand": {"brand": "MALDI", "brandId": []},
            "namespace": "custom_beta",
            "version": 1,
            "parameters": {
                "isTiprack": False,
                "isMagneticModuleCompatible": False,
                "format": "irregular",
                "loadName": "maldi_96_wellplate_10ul",
                "quirks": []
                },
            "cornerOffsetFromSlot": {"x": 0, "y": 0, "z": 0},
            "dimensions": {"xDimension": 127.71, "yDimension": 85.43, "zDimension": 8},
            "wells": {},
            "groups": [],
            "ordering": []
            }
        # rijen en kolommen lengte aangegeven, als je een nieuw custom labware erin wilt zetten dan moet je deze functie kopieren en de gegevens aanpassen 
        # Dit werkt alleen voor well plates die circulair zijn dus niet alleen 'shape' aanpassen naar square als je een vierkant wilt, mij is het niet gelukt om een goede functie daarvoor te schrijven
        rows = "ABCDEFGH"
        columns = list(range(1, 13))
        x_start, y_start, x_step, y_step = 43, 61.43, 3.8, 4.5  # dit is de offset van de rand van de plaat tot het midden van well A1 en de afstand tussen 2 wells
        well_depth, well_diameter, well_z, total_volume = 0.1, 3, 7.9, 10 # deze waardes spreken redelijk voor zich
        all_wells = []
        for col_index, col in enumerate(columns):
            column_wells = []
            for row_index, row in enumerate(rows):
                well_name = f"{row}{col}"
                x_pos = x_start + col_index * x_step
                y_pos = y_start - row_index * y_step
                labware["wells"][well_name] = {
                    "depth": well_depth,
                    "diameter": well_diameter,
                    "totalLiquidVolume": total_volume,
                    "shape": "circular",
                    "x": x_pos,
                    "y": y_pos,
                    "z": well_z
                    }
                column_wells.append(well_name)
                all_wells.append(well_name)
                labware["ordering"].append(column_wells)
        labware["groups"].append({"metadata": {"wellBottomShape": "flat"}, "wells": all_wells})
        return labware

    # Zout oplossing bad
    def generate_water_basin_labware(self):
        labware = {
            "schemaVersion": 2,
            "metadata": {
                "displayName": "Water Basin 1 Reservoir 290288 µL",
                "displayCategory": "reservoir",
                "displayVolumeUnits": "\u00B5L",
                "tags": []
            },
            "brand": {
                "brand": "Water Basin",
                "brandId": []
            },
            "namespace": "custom_beta",
            "version": 1,
            "parameters": {
                "format": "irregular",
                "quirks": [
                    "centerMultichannelOnWells",
                    "touchTipDisabled"
                ],
                "isTiprack": False,
                "isMagneticModuleCompatible": False,
                "loadName": "waterbasin_1_reservoir_290288ul"
            },
            "cornerOffsetFromSlot": {"x": 0, "y": 0, "z": 0},
            "dimensions": {
                "xDimension": 127.76,
                "yDimension": 85.47,
                "zDimension": 33
            },
            "wells": {},
            "groups": [],
            "ordering": [["A1"]]
        }
        labware["wells"]["A1"] = {
            "depth": 31.8,
            "totalLiquidVolume": 290288,
            "shape": "rectangular",
            "xDimension": 121.76,
            "yDimension": 79.47,
            "x": 63.88,
            "y": 42.73,
            "z": 1.2
        }
        labware["groups"].append({
            "metadata": {"wellBottomShape": "flat"},
            "wells": ["A1"]
            })
        return labware       

    # 24 well epprekje genereer functie
    def generate_epprekje(self):
        labware = {
            "schemaVersion": 2,
            "metadata": {
                "displayName": "Epp Rekje 24 Well Plate 1500 µL",
                "displayCategory": "wellPlate",
                "displayVolumeUnits": "µL",
                "tags": []
            },
            "brand": {
                "brand": "Epp Rekje",
                "brandId": []
            },
            "namespace": "custom_beta",
            "version": 1,
            "parameters": {
                "format": "irregular",
                "quirks": [
                    "centerMultichannelOnWells",
                    "touchTipDisabled"
                ],
                "isTiprack": False,
                "isMagneticModuleCompatible": False,
                "loadName": "epprekje_1500ul"
            },
            "cornerOffsetFromSlot": {"x": 0, "y": 0, "z": 0},
            "dimensions": {
                "xDimension": 127.76,
                "yDimension": 85.47,
                "zDimension": 51.6
            },
            "wells": {},
            "groups": [],
            "ordering": []
        }
        rows = "ABCD"
        columns = list(range(1, 6))
        x_start, y_start, x_step, y_step = 17.76, 75.47, 20, 20
        well_depth, well_diameter, well_z, total_volume = 43, 8.6, 8.6, 1500
        all_wells = []
        for col_index, col in enumerate(columns):
            column_wells = []
            for row_index, row in enumerate(rows):
                well_name = f"{row}{col}"
                x_pos = x_start + col_index * x_step
                y_pos = y_start - row_index * y_step
                labware["wells"][well_name] = {
                    "depth": well_depth,
                    "diameter": well_diameter,
                    "totalLiquidVolume": total_volume,
                    "shape": "circular",
                    "x": x_pos,
                    "y": y_pos,
                    "z": well_z
                    }
                column_wells.append(well_name)
                all_wells.append(well_name)
                labware["ordering"].append(column_wells)
        labware["groups"].append({"metadata": {"wellBottomShape": "u"}, "wells": all_wells})
        return labware

    # filter plaat genereer functie
    def generate_filter_plate(self):
        labware = {
            "schemaVersion": 2,
            "metadata": {
                "displayName": "Filter plate 24 Well 7000 µL",
                "displayCategory": "wellPlate",
                "displayVolumeUnits": "µL",
                "tags": []
            },
            "brand": {
                "brand": "Filter Plate",
                "brandId": []
            },
            "namespace": "custom_beta",
            "version": 1,
            "parameters": {
                "format": "irregular",
                "quirks": [
                    "centerMultichannelOnWells",
                    "touchTipDisabled"
                ],
                "isTiprack": False,
                "isMagneticModuleCompatible": False,
                "loadName": "filter_plate_7000ul"
            },
            "cornerOffsetFromSlot": {"x": 0, "y": 0, "z": 0},
            "dimensions": {
                "xDimension": 127.76,
                "yDimension": 85.47,
                "zDimension": 76.2
            },
            "wells": {},
            "groups": [],
            "ordering": []
        }
        rows = "ABCD"
        columns = range(1, 7)
        x_start, y_start = 18.75, 69.97
        x_step, y_step = 18, 18
        well_depth = 35.3
        well_z = 35.3
        well_diameter = 16.7
        total_volume = 7000
        all_wells = []
        for col_index, col in enumerate(columns):
            column_wells = []
            for row_index, row in enumerate(rows):
                well_name = f"{row}{col}"
                x_pos = x_start + col_index * x_step
                y_pos = y_start - row_index * y_step
                labware["wells"][well_name] = {
                    "depth": well_depth,
                    "totalLiquidVolume": total_volume,
                    "shape": "circular",
                    "diameter": well_diameter,
                    "x": x_pos,
                    "y": y_pos,
                    "z": well_z
                }
                column_wells.append(well_name)
                all_wells.append(well_name)
            labware["ordering"].append(column_wells)
        labware["groups"].append({
            "metadata": {"wellBottomShape": "flat"},
            "wells": all_wells
        })
        return labware

    # deze heb ik alleen gemaakt zodat het er goed uitziet in de opentrons app deck preview dus niet per se nodig voor functie
    def generate_vacuumbutton_1_wellplate(self):
        labware = {
            "schemaVersion": 2,
            "namespace": "custom_beta",
            "version": 1,
            
            "metadata": {
                "displayName": "Vacuumbutton 1 Well Plate 100 µL",
                "displayCategory": "wellPlate",
                "displayVolumeUnits": "µL",
                "tags": []
            },

            "brand": {
                "brand": "vacuumbutton",
                "brandId": ["1"]
            },

            "parameters": {
                "format": "irregular",
                "quirks": [
                    "noLabwarePositionCheck"
                ],
                "isTiprack": False,
                "isMagneticModuleCompatible": False,
                "loadName": "vacuumbutton_1_wellplate_100ul"
            },

            "dimensions": {
                "xDimension": 127.76,
                "yDimension": 85.47,
                "zDimension": 50
            },

            "cornerOffsetFromSlot": {
                "x": 0,
                "y": 0,
                "z": 0
            },

            "wells": {
                "A1": {
                    "depth": 10,
                    "totalLiquidVolume": 100,
                    "shape": "rectangular",
                    "xDimension": 100,
                    "yDimension": 20,
                    "x": 63.88,
                    "y": 42.73,
                    "z": 0
                }
            },

            "ordering": [
                ["A1"]
            ],

            "groups": [
                {
                    "metadata": {
                        "wellBottomShape": "flat"
                    },
                    "wells": ["A1"]
                }
            ]
        }

        return labware

    # ==========================================================
    # GENERATE PROTOCOL
    # ==========================================================
    # Dit genereert het echte python script
    metadata = {
        "protocolName": "MALDI plate V2",
        "apiLevel": "2.27",
        }
    def export_plate_config(self):
        if not self.patients:
            print("No patient data to export.")
            return
        operator = self.parent_stack.parent().operator_name
        date_time_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        export_folder = r"C:\Users\Joost\OneDrive\Documenten\Plate_config_Json"
        filename = f"plate_config_{date_time_str}.py"
        file_path = os.path.join(export_folder, filename)
        
        with open(file_path, "w", encoding="utf-8") as f:
            # Imports
            f.write("import json\n")
            f.write("from opentrons import protocol_api, types\n")
            f.write("from opentrons.types import Point, Location\n\n")
            
            # Definieer locatie van wells
            f.write("def well_loc(well, x=0, y=0, z=0, reference=\"bottom\"):\n")
            f.write("    if isinstance(well, list):\n")
            f.write("        return [well_loc(w, x, y, z, reference) for w in well]\n")
            f.write("    base = well.top() if reference == \"top\" else well.bottom()\n")
            f.write("    return Location(base.point + Point(x, y, z), well)\n\n")

            now = datetime.now()
            timestamp_protocol = now.strftime("%Y-%m-%d %H:%M")
            
            # Internalappbuilddate staat op de tijd waarop onze presentatie is afgelopen :)
            f.write("metadata = {\n")
            f.write(f'    "protocolName": "Blood analysing protocol {timestamp_protocol}",\n')
            f.write(f'    "operator": "{operator}",\n')
            f.write(f'    "created": "{now.isoformat(timespec="minutes")}Z",\n')
            f.write('    "internalAppBuildDate": "Thu, 22 Jan 2026 10:30:00 CET",\n')
            f.write(f'    "lastModified": "{now.isoformat(timespec="minutes")}Z",\n')
            f.write('    "protocolDesigner": "8.7.1",\n')
            f.write('    "source": "Protocol Designer",\n')
            f.write("}\n\n")
            f.write('requirements = {"robotType": "OT-2", "apiLevel": "2.27"}\n\n')
            f.write("def run(protocol: protocol_api.ProtocolContext) -> None:\n")
            
            # Laad Labware
            f.write("    # Load Labware:\n")
            f.write('    well_plate_1 = protocol.load_labware_from_definition(CUSTOM_LABWARE["custom_beta/epprekje_1500ul/1"],location="1",)\n')
            f.write('    well_plate_2 = protocol.load_labware_from_definition(CUSTOM_LABWARE["custom_beta/epprekje_1500ul/1"],location="2",)\n')
            f.write('    well_plate_3 = protocol.load_labware_from_definition(CUSTOM_LABWARE["custom_beta/bruker5_96_wellplate_10ul/1"],location="3",)\n')
            f.write('    reservoir_1 = protocol.load_labware_from_definition(CUSTOM_LABWARE["custom_beta/waterbasin_1_reservoir_290288ul/1"],location="4",)\n')
            f.write('    tip_rack_1 = protocol.load_labware("opentrons_96_filtertiprack_20ul",location="5",namespace="opentrons",version=1,)\n')
            f.write('    well_plate_4 = protocol.load_labware_from_definition(CUSTOM_LABWARE["custom_beta/filter_plate_7000ul/1"],location="6",)\n')
            f.write('    reservoir_2 = protocol.load_labware("opentrons_tough_12_reservoir_22ml",location="7",namespace="opentrons",version=1,)\n')
            f.write('    reservoir_3 = protocol.load_labware("opentrons_tough_12_reservoir_22ml",location="8",namespace="opentrons",version=1,)\n')
            f.write('    well_plate_5 = protocol.load_labware_from_definition(CUSTOM_LABWARE["custom_beta/vacuumbutton_1_wellplate_100ul/1"],location="9",)\n')
            f.write('    tip_rack_2 = protocol.load_labware("opentrons_96_filtertiprack_20ul",location="11",namespace="opentrons",version=1,)\n')
            f.write("    \n")
            
            # Laad pipettes
            f.write("    # Load Pipettes:\n")
            f.write('    pipette_left = protocol.load_instrument("p300_multi_gen2", "left")\n')
            f.write('    pipette_right = protocol.load_instrument("p20_single_gen2", "right")\n\n')
            
            # Definieer vloeistoffen
            f.write("    # Define Liquids:\n")
            f.write('    liquid_1 = protocol.define_liquid("Bloed",display_color="#8A0303",)\n')
            f.write('    liquid_2 = protocol.define_liquid("Buffer",display_color="#ffd600",)\n')
            f.write('    liquid_3 = protocol.define_liquid("Mierenzuur",display_color="#69ff70",)\n')
            f.write('    liquid_4 = protocol.define_liquid("Matrix",display_color="#ff69f5",)\n')
            f.write('    liquid_5 = protocol.define_liquid("zout_oplossing",display_color="#69f0ff",)\n')
            f.write('    liquid_6 = protocol.define_liquid("plastic",display_color="#000000",)\n\n')
            
            # Laad vloeistoffen (plastic is alleen gedefinieerd om te zorgen dat de vacuum knop er zwart uitziet)
            f.write("    # Load Liquids:\n")
            f.write('    reservoir_1.load_liquid(wells=["A1"],liquid=liquid_5,volume=200,)\n')
            f.write('    reservoir_2.load_liquid(wells=["A1"],liquid=liquid_3,volume=18000,)\n')
            f.write('    reservoir_3.load_liquid(wells=["A1"],liquid=liquid_4,volume=18000,)\n')  
            f.write('    well_plate_5.load_liquid(wells=["A1"],liquid=liquid_6,volume=100,)\n')
            # Deze zorgt er voor dat de buffer en bloed positie er goed uitzien op het opentrons check labware plaatje
            for patient in self.patients:
                source_well = patient["source_well"]
                buffer_well = patient["buffer_position"]
                f.write(f'    well_plate_1.load_liquid(wells=["{source_well}"], liquid=liquid_1, volume=1000)\n')
                f.write(f'    well_plate_2.load_liquid(wells=["{buffer_well}"], liquid=liquid_2, volume=1000)\n')
                f.write(f'    well_plate_4.load_liquid(wells=["{buffer_well}"], liquid=liquid_2, volume=1000)\n')

            
            f.write("    # PROTOCOL STEPS\n\n")
            
            # Definieer functie om machine zelf te besturen (om vacuum pomp aan te zetten)
            f.write("    # Define comp_switch function\n")
            f.write("    def comp_switch(slot_number, turn_on_time):\n")
            f.write("        # relative coordinates switch\n")
            f.write("        x = 50\n")
            f.write("        y = 42.74 + 1\n")
            f.write("        z = 100\n")
            f.write("        z_low = 40\n")
            f.write("        travelspeed = 100\n")
            f.write("        pushspeed = 15\n\n")
            f.write("        # Get the absolute position of the slot on the deck\n")
            f.write("        slot_position = protocol.deck.position_for(slot_number)\n\n")
            f.write("        # Create a Point with offsets\n")
            f.write("        target_point_upper = Point(\n")
            f.write("            slot_position.point.x + x,\n")
            f.write("            slot_position.point.y + y,\n")
            f.write("            slot_position.point.z + z\n")
            f.write("        )\n\n")
            f.write("        target_point_lower = Point(\n")
            f.write("            slot_position.point.x + x,\n")
            f.write("            slot_position.point.y + y,\n")
            f.write("            slot_position.point.z + z_low\n")
            f.write("        )\n\n")
            f.write("        pipette_right.move_to(Location(target_point_upper, None), speed=travelspeed)\n")
            f.write("        pipette_right.move_to(Location(target_point_lower, None), speed=pushspeed)\n")
            f.write("        protocol.delay(seconds=turn_on_time)\n")
            f.write("        pipette_right.move_to(Location(target_point_upper, None), speed=travelspeed)\n\n")
            
            f.write("    # Step 1: transfer\n")
        # Generate transfer steps for each patient
            for patient in self.patients:
                step_num = 1
                source_well = patient["source_well"]
                buffer_well = patient["buffer_position"]
                tips = patient["tips"]
                
                f.write(f"    # Step {step_num}: transfer blood to buffer\n")
                f.write(f"    tip_1 = tip_rack_1['{tips['tip_1']}']\n")
                
                # Step 1: transfer blood to buffer well 1 -> well 2
                f.write("    pipette_right.pick_up_tip(tip_1)\n")
                f.write(f"    # Step {step_num}: transfer blood to buffer\n")
                f.write('    pipette_right.flow_rate.aspirate = 25\n')
                f.write('    pipette_right.flow_rate.dispense = 25\n')
                f.write('    pipette_right.flow_rate.blow_out = 25\n')
                f.write(f"    pipette_right.aspirate(20, well_loc(well_plate_1['{source_well}'], x=0.1, y=0.1, z=26))\n")
                f.write(f"    pipette_right.dispense(20, well_loc(well_plate_2['{buffer_well}'], x=0.1, y=0.1, z=25))\n")
                f.write(f"    pipette_right.blow_out(well_plate_2['{buffer_well}'])\n")
                f.write("\n")
                step_num += 1
                
                # Step 2: mix bloed en buffer samen in well plate 2
                f.write(f"    # Step {step_num}: mix blood and buffer\n")
                f.write("    pipette_right.mix(\n")
                f.write("        repetitions=5,\n")
                f.write("        volume=20,\n")
                f.write(f"        location=well_loc(well_plate_2['{buffer_well}'], x=0.1, y=0.1, z=25),\n")
                f.write("    )\n\n")
                step_num += 1
                
                # Step 3: transfer blood and buffer well 2 -> filter
                f.write(f"    # Step {step_num}: transfer blood and buffer to filter\n")
                f.write('    pipette_right.flow_rate.aspirate = 25\n')
                f.write('    pipette_right.flow_rate.dispense = 25\n')
                f.write('    pipette_right.flow_rate.blow_out = 25\n')
                f.write(f"    pipette_right.aspirate(20, well_loc(well_plate_2['{buffer_well}'], x=0.1, y=0.1, z=25))\n")
                f.write(f"    pipette_right.dispense(20, well_loc(well_plate_4['{buffer_well}'], x=0.1, y=0.1, z=25))\n")
                f.write(f"    pipette_right.blow_out(well_loc(well_plate_4['{buffer_well}'], x=0.1, y=0.1, z=25))\n\n")
                f.write("    pipette_right.drop_tip()\n\n")
                f.write("\n")
                step_num += 1
                              
            step_num = 4
                # Step 4: zet vacuum aan
            f.write(f"    # Step {step_num}: turn vacuum on\n")
            f.write("    comp_switch(9, 2)\n\n")  # Kijken hoeveel seconden nodig is
            step_num += 1
            
                # Step 5: voeg zout toe aan filter
            f.write("    pipette_right.pick_up_tip(tip_rack_2['A1'])\n")
            for patient in self.patients:
                buffer_well = patient["buffer_position"]
                
                f.write(f"    # Step {step_num}: transfer salt to filter position {buffer_well}\n")
                f.write("    pipette_right.flow_rate.aspirate = 25\n")
                f.write("    pipette_right.flow_rate.dispense = 25\n")
                f.write("    pipette_right.flow_rate.blow_out = 25\n")
                f.write("    pipette_right.aspirate(20, well_loc(reservoir_1['A1'], x=0.1, y=0.1, z=20))\n")
                f.write(f"    pipette_right.dispense(20, well_loc(well_plate_4['{buffer_well}'], x=0.1, y=0.1, z=25))\n")
                f.write("\n")
                
            step_num += 1
            f.write("    pipette_right.blow_out(reservoir_1['A1'])\n\n")
            f.write("    pipette_right.return_tip()\n\n")
            
                # Step 6: zet vacuum aan
            f.write(f"    # Step {step_num}: turn vacuum on\n")
            f.write("    comp_switch(9, 2)\n\n")  # Kijken hoeveel seconden nodig is
                
                # Step 7: voeg mierenzuur toe aan gefilterd ding om in suspensie te komen
            for patient in self.patients:
                step_num = 7
                buffer_well = patient["buffer_position"]
                target_wells = patient["target_wells"]
                target_list_str = ", ".join([f'well_plate_3["{w}"]' for w in target_wells])
                tips = patient["tips"]
                
                f.write(f"    tip_2 = tip_rack_1['{tips['tip_2']}']\n")
                f.write("    pipette_right.pick_up_tip(tip_2)\n")
                f.write(f"    # Step {step_num}: transfer salt to filter to suspensie\n")
                f.write('    pipette_right.flow_rate.aspirate = 25\n')
                f.write('    pipette_right.flow_rate.dispense = 25\n')
                f.write("    pipette_right.aspirate(20, well_loc(reservoir_2['A1'], x=0.1, y=0.1, z=25))\n")
                f.write(f"    pipette_right.dispense(20, well_loc(well_plate_4['{buffer_well}'], x=0.1, y=0.1, z=1.1))\n")
                f.write("\n")
                step_num += 1
                
                # Step 8: breng mierenzuur in suspensie
                f.write(f"    # Step {step_num}: get bacteria in suspensie\n")
                f.write("    pipette_right.mix(\n")
                f.write("        repetitions=5,\n")
                f.write("        volume=20,\n")
                f.write(f"        location=well_loc(well_plate_4['{buffer_well}'], x=0.1, y=0.1, z=1.1),\n")
                f.write("    )\n\n")
                step_num += 1
                
                # Step 9: filter -> maldi target
                f.write(f"    # Step {step_num}: transfer suspensie to maldi target\n")
                f.write('    pipette_right.flow_rate.aspirate = 25\n')
                f.write('    pipette_right.flow_rate.dispense = 30\n')
                f.write(f"    pipette_right.aspirate(12, well_loc(well_plate_4['{buffer_well}'], x=0.1, y=0.1, z=1.1))\n")
                f.write(f"    for target_well in well_loc([{target_list_str}], x=0.1, y=0.1, z=0.7):\n")
                f.write("        pipette_right.dispense(3, target_well)\n")
                f.write("\n")
                f.write("    pipette_right.drop_tip()\n\n")

            step_num = 10
            # Step 10: add matrix, same logic as mierenzuur
            f.write("    pipette_right.pick_up_tip(tip_rack_2['C1'])\n")
            for patient in self.patients:
                target_wells = patient["target_wells"]
                target_list_str = ", ".join([f'well_plate_3["{w}"]' for w in target_wells])
                f.write(f"    # Step {step_num}: transfer matrix to patient target wells\n")
                f.write("    pipette_right.flow_rate.aspirate = 25\n")
                f.write("    pipette_right.flow_rate.dispense = 2.8\n")
                f.write("    pipette_right.flow_rate.blow_out = 25\n")
                f.write("    pipette_right.aspirate(15, well_loc(reservoir_3['A1'], x=0.1, y=0.1, z=25))\n")
                f.write(f"    for target_well in well_loc([{target_list_str}], x=0.1, y=0.1, z=0.9):\n")
                f.write("        pipette_right.dispense(3, target_well)\n")
                f.write("    pipette_right.blow_out(reservoir_3['A1'])\n\n")
                
            f.write("    pipette_right.return_tip()\n\n")
        
            # Dit zorgt ervoor dat de custom labware in het script komt. als je nog nieuw custom labware erin wilt zetten, gebruik dan loadName van de definitie van je custom labware
            f.write('CUSTOM_LABWARE = json.loads("""')
            custom_labware_dict = {
                "custom_beta/bruker5_96_wellplate_10ul/1": self.custom_labware,
                "custom_beta/waterbasin_1_reservoir_290288ul/1": self.generate_water_basin_labware(),
                "custom_beta/epprekje_1500ul/1": self.generate_epprekje(),
                "custom_beta/vacuumbutton_1_wellplate_100ul/1": self.generate_vacuumbutton_1_wellplate(),
                "custom_beta/filter_plate_7000ul/1": self.generate_filter_plate()
            }
            f.write(json.dumps(custom_labware_dict, ensure_ascii=False))
            f.write('""")')
    
    # ==========================================================
    # WHERE TO SAVE FILE TO
    # ==========================================================
    
    # Exporteert de .json naar de map die je hier definieert
    def export_plate_config_json(self):
        # Geef hier aan waar 
        export_folder = r"C:\Users\Joost\OneDrive\Documenten\Plate_config_Json" 
        
        # Deze maakt een folder als er geen bestaat
        os.makedirs(export_folder, exist_ok=True)
        date_time_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"plate_config_{date_time_str}.json"
        file_path = os.path.join(export_folder, filename)
        data = {
            "operator": self.parent_stack.parent().operator_name,
            "patients": self.patients
            }
        
        with open(file_path, "w") as f:
            json.dump(data, f, indent=2)

# ==========================================================
# INPUT NEW BLOOD SAMPLE Menu
# ==========================================================
    
    def render_step(self):
        clear_layout(self.main_layout)
        # Deze geeft aan welke functie er wordt opgeroepen bij welke step
        if self.step == 1:
            self.step_patient_input()
        elif self.step == 2:
            self.step_buffer_input()
        elif self.step == 3:
            self.step_24well_selection()
        elif self.step == 4:
            self.step_96well_selection()
        elif self.step == 5:
            self.step_review()

# -------------------------
# Input patient informatie
# -------------------------

    def step_patient_input(self):
        lbl = QLabel("Step 1: Enter Patient Info")
        self.main_layout.addWidget(lbl)
        font = lbl.font()
        font.setPointSize(30)
        font.setBold(True)
        lbl.setFont(font)

        # input plek van patient ID
        self.input_id = QLineEdit(self.current_patient.get("patient_id",""))
        self.input_id.setPlaceholderText("Patient ID")
        self.main_layout.addWidget(self.input_id)
        font = self.input_id.font() 
        font.setPointSize(30)
        self.input_id.setFont(font)

        bar = QHBoxLayout()

        # Back knop
        btn_back = QPushButton("Back to Menu")
        btn_back.clicked.connect(lambda: self.parent_stack.setCurrentIndex(1))
        btn_back.setMinimumHeight(100)
        btn_back.setFont(QFont("Segoe UI", 22))
        btn_back.setStyleSheet("""
            QPushButton {
                background-color: #D9534F;  /* soft red */
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #C3413B;
            }
            QPushButton:pressed {
                background-color: #A2302E;
            }
        """)
        btn_back.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(btn_back)
        
        #Next knop
        btn_next = QPushButton("Next")
        btn_next.clicked.connect(self.save_patient_input)
        btn_next.setMinimumHeight(100)
        btn_next.setFont(QFont("Segoe UI", 22))
        btn_next.setStyleSheet("""
            QPushButton {
                background-color: #5CB85C;  /* soft green */
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #4AA64A;
            }
            QPushButton:pressed {
                background-color: #398B39;
            }
        """)
        btn_next.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(btn_next)
        self.main_layout.addLayout(bar)

    #Dit slaat patient gegevens op en geeft error aan als er niks is ingevuld
    def save_patient_input(self):
        pid = self.input_id.text().strip()
        if not pid:
            QMessageBox.warning(self,"Error","All fields must be filled")
            return
        self.current_patient.update({"patient_id":pid})
        self.step = 2
        self.render_step()

# -------------------------
# Input buffer code
# -------------------------
    def step_buffer_input(self):
        lbl = QLabel("Step 2: Scan buffer")
        self.main_layout.addWidget(lbl)
        font = lbl.font()
        font.setPointSize(30)
        font.setBold(True)
        lbl.setFont(font)
        
        # geeft text aan waar de buffer moet worden geplaatst
        next_slot = self.buffer_order[self.buffer_counter] if self.buffer_counter < len(self.buffer_order) else None
        info_lbl = QLabel(f"Place buffer in slot: {next_slot} in the Eppendorf rack in deck slot 2")
        info_font = info_lbl.font()
        info_font.setPointSize(28)
        info_font.setBold(True)
        info_lbl.setFont(info_font)
        info_lbl.setStyleSheet("color: #28a745; padding: 20px;")
        self.main_layout.addWidget(info_lbl)
        
        #input lijn van buffer code
        self.input_buffer = QLineEdit()
        self.input_buffer.setPlaceholderText("Scan buffer barcode")
        self.input_buffer.setFocus()
        font = self.input_buffer.font()
        font.setPointSize(26)
        self.input_buffer.setFont(font)
        self.main_layout.addWidget(self.input_buffer)

        bar = QHBoxLayout()

        # back knop
        btn_back = QPushButton("Back")
        btn_back.clicked.connect(lambda: self.step_set(1))
        btn_back.setMinimumHeight(100)
        btn_back.setFont(QFont("Segoe UI", 22))
        btn_back.setStyleSheet("""
            QPushButton {
                background-color: #D9534F;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #C3413B;
            }
            QPushButton:pressed {
                background-color: #A2302E;
            }
        """)
        btn_back.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(btn_back)
        
        #confirm knop
        btn_confirm = QPushButton("Confirm")
        btn_confirm.clicked.connect(self.save_buffer_code)
        btn_confirm.setMinimumHeight(100)
        btn_confirm.setFont(QFont("Segoe UI", 22))
        btn_confirm.setStyleSheet("""
            QPushButton {
                background-color: #5CB85C;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #4AA64A;
            }
            QPushButton:pressed {
                background-color: #398B39;
            }
        """)
        btn_confirm.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(btn_confirm)
        self.main_layout.addLayout(bar)
        
        # slaat buffer code op
    def save_buffer_code(self):
        if not hasattr(self, 'input_buffer') or self.input_buffer is None:
            QMessageBox.warning(self, "Error", "Input field not initialized")
            return
        buffer_code = self.input_buffer.text().strip()
        if not buffer_code:
            QMessageBox.warning(self, "Error", "Buffer code cannot be empty")
            return
        
        # Kijkt of buffer plaat niet al vol zit en geeft anders een error
        if self.buffer_counter >= len(self.buffer_order):
            QMessageBox.critical(
                self,
                "Buffer plate full and filter fully used",
                "No more buffer slots available. Please replace the buffer plate."
                "Every slot of filter used. Please replace the filter."
            )
            return
        
        buffer_position = self.buffer_order[self.buffer_counter]
        self.current_patient["buffer_code"] = buffer_code
        self.current_patient["buffer_position"] = buffer_position
        self.buffer_counter += 1
        
        # Gaat naar volgende scherm
        self.step = 3
        self.render_step()
# -------------------------
# 24 WELL POSITION Selectie
# -------------------------
    def step_24well_selection(self):
        lbl = QLabel("Step 2: Select the position of blood sample on Eppendorf rack in deck slot 1")
        font = lbl.font()
        font.setPointSize(30)
        font.setBold(True)
        lbl.setFont(font)
        self.main_layout.addWidget(lbl)
    
        #maakt knoppen om aan te geven
        grid = QGridLayout()
        self.btns_24 = []
        rows = ["A", "B", "C", "D"]
        patient_occupied = {p["source_well"] for p in self.patients if p["source_well"]}
        self.occupied_24 = self.occupied_24.union(patient_occupied)
        
        for r, row in enumerate(rows):
            for c in range(1, 7):
                well = f"{row}{c}"
                btn = QPushButton(well)
                btn.setFixedSize(150, 150)
                if well in self.occupied_24:
                    btn.setStyleSheet("background-color: grey")
                    btn.setEnabled(False)
                elif well in self.selected_24:
                    btn.setStyleSheet("background-color: mediumblue")
            
                btn.clicked.connect(lambda checked, b=btn, w=well: self.select_24(b, w))
                grid.addWidget(btn, r, c-1)
                self.btns_24.append(btn)
    
        self.main_layout.addLayout(grid)

        # Back & Next knoppen
        bar = QHBoxLayout()
        btn_back = QPushButton("Back")
        btn_back.clicked.connect(lambda: self.step_set(2))
        btn_back.setMinimumHeight(100)
        btn_back.setFont(QFont("Segoe UI", 22))
        btn_back.setStyleSheet("""
            QPushButton {
                background-color: #D9534F;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover { background-color: #C3413B; }
            QPushButton:pressed { background-color: #A2302E; }
        """)
        btn_back.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(btn_back)
        
        btn_next = QPushButton("Next")
        btn_next.clicked.connect(self.validate_24)
        btn_next.setMinimumHeight(100)
        btn_next.setFont(QFont("Segoe UI", 22))
        btn_next.setStyleSheet("""
            QPushButton {
                background-color: #5CB85C;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover { background-color: #4AA64A; }
            QPushButton:pressed { background-color: #398B39; }
        """)
        btn_next.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(btn_next)
        self.main_layout.addLayout(bar)

    # zorgt dat dingen kunnen worden geklikt
    def select_24(self, btn, well):
        if well in self.occupied_24:
            return
        if well in self.selected_24:
            self.selected_24.remove(well)
            btn.setStyleSheet("")
            return

        if self.selected_24:
            prev_well = self.selected_24[0]
            for b in self.btns_24:
                if b.text() == prev_well:
                    b.setStyleSheet("")
                    break
            self.selected_24.clear()

        self.selected_24.append(well)
        btn.setStyleSheet("background-color: lightblue")
        
    # valideert dat er 1 well is geselecteert
    def validate_24(self):
        if len(self.selected_24) != 1:
            QMessageBox.warning(self, "Error", "Select exactly 1 well")
            return
        self.current_patient["source_well"] = self.selected_24[0]
        self.step = 4
        self.render_step()

# -------------------------
# 96 WELL POSITION Selectie
# -------------------------
    def step_96well_selection(self):
        lbl = QLabel("Step 3: Select 3 target positions on MALDI-TOF target in deck slot 3")
        font = lbl.font()
        font.setPointSize(30)
        font.setBold(True)
        lbl.setFont(font)
        self.main_layout.addWidget(lbl)
        
        grid = QGridLayout()
        self.btns_96 = []
        rows = "ABCDEFGH"
        # Maakt de knoppen
        patient_occupied = set()
        for p in self.patients:
            patient_occupied.update(p["target_wells"])
        self.occupied_96 = self.occupied_96.union(patient_occupied)

        for r, row in enumerate(rows):
            for c in range(1, 13):
                well = f"{row}{c}"
                btn = QPushButton(well)
                btn.setFixedSize(70, 70)
                if well in self.occupied_96:
                    btn.setStyleSheet("background-color: grey")
                    btn.setEnabled(False)
                elif well in self.selected_96:
                    btn.setStyleSheet("background-color: mediumblue")
            
                btn.clicked.connect(lambda checked, b=btn, w=well: self.select_96(b, w))
                grid.addWidget(btn, r, c-1)
                self.btns_96.append(btn)

        self.main_layout.addLayout(grid)

        #back en continue knoppen
        bar = QHBoxLayout()
        btn_back = QPushButton("Back")
        btn_back.clicked.connect(lambda: self.step_set(3))
        btn_back.setMinimumHeight(100)
        btn_back.setFont(QFont("Segoe UI", 22))
        btn_back.setStyleSheet("""
            QPushButton {
                background-color: #D9534F;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover { background-color: #C3413B; }
            QPushButton:pressed { background-color: #A2302E; }
        """)
        btn_back.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(btn_back)

        btn_next = QPushButton("Next")
        btn_next.clicked.connect(self.validate_96)
        btn_next.setMinimumHeight(100)
        btn_next.setFont(QFont("Segoe UI", 22))
        btn_next.setStyleSheet("""
            QPushButton {
                background-color: #5CB85C;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover { background-color: #4AA64A; }
            QPushButton:pressed { background-color: #398B39; }
        """)
        btn_next.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(btn_next)
        self.main_layout.addLayout(bar)

    #zorgt er voor dat max 3 knoppen kunnen worden geselecteerd
    def select_96(self, btn, well):
        if well in self.selected_96:
            self.selected_96.remove(well)
            btn.setStyleSheet("")
        else:
            if len(self.selected_96) >= 3:
                oldest = self.selected_96.pop(0)
                for b in self.btns_96:
                    if b.text() == oldest:
                        b.setStyleSheet("")
                        break
            self.selected_96.append(well)
            btn.setStyleSheet("background-color: lightblue")

    # geeft error als er minder dan 3 plekken zijn geselecteerd
    def validate_96(self):
        if len(self.selected_96) != 3:
            QMessageBox.warning(self, "Error", "Select exactly 3 wells")
            return
        self.current_patient["target_wells"] = self.selected_96.copy()
        self.patient_deck_image_path = self.generate_single_patient_deck_image(self.current_patient)
        self.step = 5
        self.render_step()

    # ==========================================================
    # EXTRA CHECK Menu
    # ==========================================================
    
    def step_review(self):
        lbl = QLabel("Step 4: Review Patient Info")
        font = lbl.font()
        font.setPointSize(30)
        font.setBold(True)
        lbl.setFont(font)
        self.main_layout.addWidget(lbl)
        info = f"""Patient ID: {self.current_patient['patient_id']}
buffer position : {self.current_patient['buffer_position']}
buffer code : {self.current_patient['buffer_code']}
24-Well Source: {self.current_patient['source_well']}
96-Wells Targets: {', '.join(self.selected_96)}"""

        info_lbl = QLabel(info)
        
        info_font = info_lbl.font()
        info_font.setPointSize(24)
        info_lbl.setFont(info_font)
        
        self.main_layout.addWidget(info_lbl)
        
        # Geneert per patient deck foto
        self.patient_deck_image_path = self.generate_single_patient_deck_image(self.current_patient)
        
        # Laat foto zien
        pixmap = QPixmap(self.patient_deck_image_path)
        pixmap = pixmap.scaled(600, 400, Qt.AspectRatioMode.KeepAspectRatio)
        img_label = QLabel()
        img_label.setPixmap(pixmap)
        self.main_layout.addWidget(img_label)


        bar = QHBoxLayout()

        # Back knop
        btn_back = QPushButton("Back")
        btn_back.clicked.connect(lambda: self.step_set(4))
        btn_back.setMinimumHeight(100)
        btn_back.setFont(QFont("Segoe UI", 22))
        btn_back.setStyleSheet("""
            QPushButton {
                background-color: #D9534F;  /* soft red */
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #C3413B;
            }
            QPushButton:pressed {
                background-color: #A2302E;
            }
        """)
        btn_back.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(btn_back)
        
        #Next knop
        btn_done = QPushButton("Done")
        btn_done.clicked.connect(self.commit_patient)
        btn_done.setMinimumHeight(100)
        btn_done.setFont(QFont("Segoe UI", 22))
        btn_done.setStyleSheet("""
            QPushButton {
                background-color: #5CB85C;  /* soft green */
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #4AA64A;
            }
            QPushButton:pressed {
                background-color: #398B39;
            }
        """)
        btn_done.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(btn_done)
        self.main_layout.addLayout(bar)

    #zorgt ervoor dat er de goede tips worden geselcteerd
    def assign_tips(self):
        tips = {}
        tips_needed = 2
        if self.tip_counter + tips_needed > len(self.tip_order):
            QMessageBox.critical(
                self,
                "Tip rack empty",
                "Not enough tips left for this patient. Please insert a new tiprack."
            )
            return None

        for i in range(tips_needed):
            tips[f"tip_{i+1}"] = self.tip_order[self.tip_counter]
            self.tip_counter += 1
        return tips

    # Functie om een deck layout foto te genereerden per patient
    def generate_single_patient_deck_image(self, patient):

        IMG_WIDTH = 600 
        IMG_HEIGHT = 500
        BG_COLOR = "white"
        
        SLOT_W = 120
        SLOT_H = 80
        MARGIN_X = 40
        MARGIN_Y = 40
        GAP = 20
        
        DEFAULT_COLOR = "#e0e0e0"
        BLOOD_COLOR = "#c62828"
        BUFFER_COLOR = "#f9a825"
        
        img = Image.new("RGB", (IMG_WIDTH, IMG_HEIGHT), BG_COLOR)
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("arial.ttf", 14)
        except IOError:
            font = ImageFont.load_default()
            
        slot_positions = {
            1: (0, 3), 2: (1, 3), 3: (2, 3),
            4: (0, 2), 5: (1, 2), 6: (2, 2),
            7: (0, 1), 8: (1, 1), 9: (2, 1),
            10: (0, 0), 11: (1, 0)
        }

        row_letters = ["A", "B", "C", "D"]
        def well_position_to_index(well):
            row = row_letters.index(well[0].upper())
            col = int(well[1]) - 1
            return row, col

        for slot, (gx, gy) in slot_positions.items():
            x1 = MARGIN_X + gx * (SLOT_W + GAP)
            y1 = MARGIN_Y + gy * (SLOT_H + GAP)
            x2 = x1 + SLOT_W
            y2 = y1 + SLOT_H
            color = DEFAULT_COLOR
            if slot == 1:
                color = BLOOD_COLOR if patient.get("source_well") else DEFAULT_COLOR
            if slot in (2, 6):
                color = BUFFER_COLOR
                
            draw.rectangle([x1, y1, x2, y2], fill=color, outline="black", width=2)
            draw.text((x1 + 5, y1 + 5), f"Slot {slot}", fill="black", font=font)
            
            #tekent 24 well plates
            if slot in (1, 2, 6):
                wells_per_row = 6
                wells_per_col = 4
                well_gap = 3
                well_w = (SLOT_W - (wells_per_row + 1) * well_gap) / wells_per_row
                well_h = (SLOT_H - (wells_per_col + 1) * well_gap) / wells_per_col
                
                for row in range(wells_per_col):
                    for col in range(wells_per_row):
                        wx1 = x1 + well_gap + col * (well_w + well_gap)
                        wy1 = y1 + well_gap + row * (well_h + well_gap)
                        wx2 = wx1 + well_w
                        wy2 = wy1 + well_h
                        
                        fill_color = "#ffffff"
                        # Blood in slot 1
                        if slot == 1 and patient.get("source_well"):
                            pr, pc = well_position_to_index(patient["source_well"])
                            if pr == row and pc == col:
                                fill_color = BLOOD_COLOR
                        # Buffer in slot 2 and 6
                        elif slot in (2, 6) and patient.get("buffer_position"):
                            pr, pc = well_position_to_index(patient["buffer_position"])
                            if pr == row and pc == col:
                                fill_color = BUFFER_COLOR
                        draw.rectangle([wx1, wy1, wx2, wy2], outline="black", width=1, fill=fill_color)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"deck_{patient['patient_id']}_{timestamp}.png"
        # slaat foto op in deze map, hetzelfde als vorige deck layout foto generator
        output_dir = r"C:\Users\Joost\Documenten\Plate_config_Json\Plate_config_pictures"
        os.makedirs(output_dir, exist_ok=True)
        full_path = os.path.join(output_dir, filename)
        img.save(full_path)
        return full_path

    # zorgt ervoor dat de data wordt opgeslagen
    def commit_patient(self):
        main_window = self.parent_stack.parent()
        main_window.global_patient_index += 1
        self.current_patient["target_wells"] = self.selected_96.copy()
        self.current_patient["tips"] = self.assign_tips()
        
        if self.current_patient["tips"] is None:
            return
        
        self.patients.append(self.current_patient.copy())
        self.occupied_24.add(self.current_patient["source_well"])
        for w in self.selected_96:
            self.occupied_96.add(w)
        
        self.current_patient = {
            "patient_id": "",
            "buffer_code": "",
            "buffer_position": None,
            "source_well": None,
            "target_wells": []
        }
        self.selected_24 = []
        self.selected_96 = []
        self.step = 1
        QMessageBox.information(self, "Success", "Patient data saved!")
        self.render_step()
        self.parent_stack.setCurrentIndex(1)
        
    def step_set(self, step):
        self.step = step
        self.render_step()

# ==========================================================
# GENERATE MAIN MENU Met logos
# ==========================================================

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.global_patient_index = 0
        self.setWindowTitle("Erasmus MC")
        self.resize(2500, 1000)

        # Operator naam
        self.operator_name = ""
        self.operator_locked = False
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(10)

        # =======================
        # LOGOS
        # =======================
        top_layout = QHBoxLayout()

        left_logo = QLabel()
        pixmap_left = QPixmap(
            "C:/Users/Joost/OneDrive/Afbeeldingen/Stock fotos MST/TUDelftLogo.png" # ik heb gewoon een foto van TUDelft logo gedownload en hier neergezet, doe dit ook of geen foto, maakt geen verschil voor functionaliteit alleen leuk :)
        )
        left_logo.setPixmap(
            pixmap_left.scaled(300, 300, Qt.AspectRatioMode.KeepAspectRatio)
        )
        top_layout.addWidget(left_logo, alignment=Qt.AlignmentFlag.AlignLeft)

        top_layout.addStretch()

        right_logo = QLabel()
        pixmap_right = QPixmap(
            "C:/Users/Joost/OneDrive/Afbeeldingen/Stock fotos MST/emclogo.png" # ik heb gewoon een foto van erasmus mc logo gedownload en hier neergezet, doe dit ook of geen foto, maakt geen verschil voor functionaliteit alleen leuk :)
        )
        right_logo.setPixmap(
            pixmap_right.scaled(300, 300, Qt.AspectRatioMode.KeepAspectRatio)
        )
        top_layout.addWidget(right_logo, alignment=Qt.AlignmentFlag.AlignRight)

        root.addLayout(top_layout)

        self.stack = QStackedWidget()
        root.addWidget(self.stack, stretch=1)

        self.name_menu = NameInput(self.stack)
        self.begin_menu = BeginMenu(self.stack)
        self.lab_app = LabApp(self.stack)
        self.plate_selection = PlateSelection(self.stack, self.lab_app)

        # Maakt schermen
        self.stack.addWidget(self.name_menu)        # 0
        self.stack.addWidget(self.begin_menu)       # 1
        self.stack.addWidget(self.lab_app)          # 2
        self.stack.addWidget(self.plate_selection)  # 3

        # =======================
        # OPERATOR LABEL (overlay)
        # =======================
        self.operator_label = QLabel("", self)
        self.operator_label.setStyleSheet("""
            QLabel {
                background-color: #222;
                color: white;
                padding: 8px 14px;
                border-radius: 8px;
                font-size: 16px;
            }
        """)
        self.operator_label.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )
        self.operator_label.hide()
        self.stack.currentChanged.connect(self._guard_operator_screen)
        
    #zorgt ervoor dat operator nummer in elk scherm is
    def _guard_operator_screen(self, index):
        if index == 0 and self.operator_locked:
            self.stack.setCurrentIndex(1)

    #zorgt ervoor dat scherm ook kleiner of groter kan zijn 
    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.operator_label.isVisible():
            margin = 30
            self.operator_label.adjustSize()
            self.operator_label.move(
                self.width() - self.operator_label.width() - margin,
                self.height() - self.operator_label.height() - margin
            )

if __name__=="__main__":
    app=QApplication(sys.argv)
    window=MainWindow()
    window.show()
    sys.exit(app.exec())
