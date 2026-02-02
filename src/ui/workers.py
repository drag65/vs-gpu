from PyQt6.QtCore import QThread, pyqtSignal
from src.utils.segmentation import SegmentationTools

class RegionGrowingWorker(QThread):
    finished = pyqtSignal(object)  # Emits vtkImageData
    error = pyqtSignal(str)

    def __init__(self, image_data, seed_point, lower, upper):
        super().__init__()
        self.image_data = image_data
        self.seed_point = seed_point
        self.lower = lower
        self.upper = upper

    def run(self):
        try:
            # Check if image_data is valid
            if not self.image_data:
                raise ValueError("No image data provided")

            # Perform region growing
            mask = SegmentationTools.region_growing(
                self.image_data, self.seed_point, self.lower, self.upper
            )

            self.finished.emit(mask)
        except Exception as e:
            self.error.emit(str(e))
