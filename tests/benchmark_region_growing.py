import sys
import time
import vtk
import numpy as np
from PyQt6.QtWidgets import QApplication
from src.ui.segmentation_panel import SegmentationPanel
from PyQt6.QtCore import QTimer

# Mock classes
class MockDICOMHandler:
    def __init__(self):
        self.image_data = self.create_dummy_image_data()

    def create_dummy_image_data(self):
        # Create a larger volume: 300x300x300
        dims = (300, 300, 300)

        image_data = vtk.vtkImageData()
        image_data.SetDimensions(dims[0], dims[1], dims[2])
        image_data.AllocateScalars(vtk.VTK_SHORT, 1)

        count = dims[0] * dims[1] * dims[2]
        arr = np.zeros(count, dtype=np.int16)
        arr_3d = arr.reshape(dims)

        # Fill a significant portion
        arr_3d[50:250, 50:250, 50:250] = 500

        from vtk.util import numpy_support
        vtk_arr = numpy_support.numpy_to_vtk(arr)
        image_data.GetPointData().SetScalars(vtk_arr)

        return image_data

class MockMainWindow:
    def __init__(self):
        self.dicom_handler = MockDICOMHandler()

    def world_to_image_coords(self, point):
        return point

    def show_mask_3d(self, mask):
        print("Mask generated and shown!")
        pass

    def set_seed_picking_mode(self, enabled):
        pass

    def generate_mesh_from_mask(self, mask):
        pass

def benchmark():
    app = QApplication(sys.argv)

    main_window = MockMainWindow()
    panel = SegmentationPanel(main_window)

    panel.slider_lower.setValue(400)
    panel.slider_upper.setValue(600)

    # Set seed point in the middle
    panel.seed_point = (150, 150, 150)

    print("Starting region growing benchmark...")
    start_time = time.time()

    panel.apply_region_growing()

    end_time = time.time()
    duration = end_time - start_time

    print(f"Time taken for apply_region_growing to return: {duration:.4f} seconds")

    if duration > 0.1:
        print("RESULT: BLOCKING")
        sys.exit(1)
    else:
        print("RESULT: NON-BLOCKING")

    # Now we need to keep the app running until the worker finishes
    # to verify it actually works and avoid segfault

    # We can connect to the worker's finished signal if we can access it
    # Since panel.worker is created inside, we can't easily access it immediately unless we modify the panel or rely on the fact that it sets self.worker

    # Let's poll for completion or just run exec and have the panel quit the app?
    # Simpler: Hook into panel.visualize_mask (which calls show_mask_3d)

    # We can monkeypatch main_window.show_mask_3d to quit the app
    original_show_mask = main_window.show_mask_3d
    def done(mask):
        print("Work completed successfully.")
        original_show_mask(mask)
        app.quit()

    main_window.show_mask_3d = done

    # Timeout just in case
    QTimer.singleShot(5000, lambda: (print("Timeout waiting for worker"), app.quit()))

    app.exec()

if __name__ == "__main__":
    benchmark()
