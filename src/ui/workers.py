from PyQt6.QtCore import QObject, pyqtSignal
from src.utils.dicom_handler import DICOMHandler

class DICOMLoadWorker(QObject):
    finished = pyqtSignal(object)  # Emits the DICOMHandler instance with loaded data
    error = pyqtSignal(str)

    def __init__(self, folder_path):
        super().__init__()
        self.folder_path = folder_path

    def run(self):
        try:
            handler = DICOMHandler()
            handler.load_dicom_directory(self.folder_path)
            self.finished.emit(handler)
        except Exception as e:
            self.error.emit(str(e))
