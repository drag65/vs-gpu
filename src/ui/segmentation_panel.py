from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QSlider, QPushButton, QGroupBox, QHBoxLayout
)
from PyQt6.QtCore import Qt, QThread, QObject, pyqtSignal
from src.utils.segmentation import SegmentationTools
import vtk

class ThresholdWorker(QObject):
    finished = pyqtSignal(object)
    error = pyqtSignal(str)

    def __init__(self, image_data, lower, upper):
        super().__init__()
        self.image_data = image_data
        self.lower = lower
        self.upper = upper

    def run(self):
        try:
            mask = SegmentationTools.threshold_volume(self.image_data, self.lower, self.upper)
            self.finished.emit(mask)
        except Exception as e:
            self.error.emit(str(e))

class SegmentationPanel(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.init_ui()
        self.current_mask = None

    def init_ui(self):
        layout = QVBoxLayout(self)

        # Thresholding Group
        thresh_group = QGroupBox("Thresholding")
        thresh_layout = QVBoxLayout()

        # Lower Threshold
        self.lbl_lower = QLabel("Lower: 200")
        self.slider_lower = QSlider(Qt.Orientation.Horizontal)
        self.slider_lower.setRange(-1024, 3071)
        self.slider_lower.setValue(200)
        self.slider_lower.valueChanged.connect(self.update_threshold_labels)
        thresh_layout.addWidget(self.lbl_lower)
        thresh_layout.addWidget(self.slider_lower)

        # Upper Threshold
        self.lbl_upper = QLabel("Upper: 3071")
        self.slider_upper = QSlider(Qt.Orientation.Horizontal)
        self.slider_upper.setRange(-1024, 3071)
        self.slider_upper.setValue(3071)
        self.slider_upper.valueChanged.connect(self.update_threshold_labels)
        thresh_layout.addWidget(self.lbl_upper)
        thresh_layout.addWidget(self.slider_upper)

        self.btn_apply = QPushButton("Apply Threshold")
        self.btn_apply.clicked.connect(self.apply_threshold)
        thresh_layout.addWidget(self.btn_apply)

        thresh_group.setLayout(thresh_layout)
        layout.addWidget(thresh_group)

        # Region Growing Group
        rg_group = QGroupBox("Region Growing")
        rg_layout = QVBoxLayout()

        self.btn_pick_seed = QPushButton("Pick Seed Point")
        self.btn_pick_seed.setCheckable(True)
        self.btn_pick_seed.clicked.connect(self.toggle_seed_picking)
        rg_layout.addWidget(self.btn_pick_seed)

        self.lbl_seed = QLabel("Seed: None")
        rg_layout.addWidget(self.lbl_seed)

        btn_grow = QPushButton("Grow Region")
        btn_grow.clicked.connect(self.apply_region_growing)
        rg_layout.addWidget(btn_grow)

        rg_group.setLayout(rg_layout)
        layout.addWidget(rg_group)

        # 3D Mesh Generation
        mesh_group = QGroupBox("3D Mesh Generation")
        mesh_layout = QVBoxLayout()

        btn_mesh = QPushButton("Calculate 3D Mesh")
        btn_mesh.clicked.connect(self.calculate_mesh)
        mesh_layout.addWidget(btn_mesh)

        mesh_group.setLayout(mesh_layout)
        layout.addWidget(mesh_group)

        layout.addStretch()

    def calculate_mesh(self):
        if self.current_mask:
            self.main_window.generate_mesh_from_mask(self.current_mask)

    def toggle_seed_picking(self, checked):
        self.main_window.set_seed_picking_mode(checked)

    def set_seed_point(self, point):
        self.seed_point = point
        self.lbl_seed.setText(f"Seed: ({point[0]:.1f}, {point[1]:.1f}, {point[2]:.1f})")
        # Turn off picking mode
        self.btn_pick_seed.setChecked(False)
        self.main_window.set_seed_picking_mode(False)

    def apply_region_growing(self):
        if self.main_window.dicom_handler.image_data and hasattr(self, 'seed_point'):
            lower = self.slider_lower.value()
            upper = self.slider_upper.value()

            # Need to convert world coordinates to image indices
            # For simplicity, we assume strict alignment or do the conversion in MainWindow
            # Ideally, SegmentationTools.region_growing takes image indices

            # We will ask MainWindow to convert or handle the logic
            # Here we just pass the world point and let the logic handle it

            # Actually, vtkImageThresholdConnectivity works on image data, so it needs IJK.
            # We should convert seed_point (which is likely XYZ) to IJK.
            ijk = self.main_window.world_to_image_coords(self.seed_point)

            mask = SegmentationTools.region_growing(
                self.main_window.dicom_handler.image_data, ijk, lower, upper
            )
            self.current_mask = mask
            self.visualize_mask(mask)

    def update_threshold_labels(self):
        self.lbl_lower.setText(f"Lower: {self.slider_lower.value()}")
        self.lbl_upper.setText(f"Upper: {self.slider_upper.value()}")

    def apply_threshold(self):
        if self.main_window.dicom_handler.image_data:
            self.btn_apply.setEnabled(False)
            self.btn_apply.setText("Processing...")

            # Create Thread and Worker
            self.thread = QThread()
            self.worker = ThresholdWorker(
                self.main_window.dicom_handler.image_data,
                self.slider_lower.value(),
                self.slider_upper.value()
            )
            self.worker.moveToThread(self.thread)

            # Connect signals
            self.thread.started.connect(self.worker.run)
            self.worker.finished.connect(self.on_threshold_finished)
            self.worker.error.connect(self.on_threshold_error)

            # Cleanup
            self.worker.finished.connect(self.thread.quit)
            self.worker.finished.connect(self.worker.deleteLater)
            self.worker.error.connect(self.thread.quit)
            self.worker.error.connect(self.worker.deleteLater)
            self.thread.finished.connect(self.thread.deleteLater)

            self.thread.start()

    def on_threshold_finished(self, mask):
        self.current_mask = mask
        self.visualize_mask(mask)
        self.btn_apply.setEnabled(True)
        self.btn_apply.setText("Apply Threshold")

    def on_threshold_error(self, error_msg):
        print(f"Thresholding error: {error_msg}")
        self.btn_apply.setEnabled(True)
        self.btn_apply.setText("Apply Threshold")

    def visualize_mask(self, mask):
        # Create a red overlay
        # For simplicity, we can use vtkImageBlend or just show it in 3D for now
        # Or create an actor for 3D view
        self.main_window.show_mask_3d(mask)
