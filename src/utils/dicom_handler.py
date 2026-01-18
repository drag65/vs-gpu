import vtk
import os

class DICOMHandler:
    def __init__(self):
        self.reader = vtk.vtkDICOMImageReader()
        self.image_data = None

    def load_dicom_directory(self, directory_path):
        """
        Loads DICOM series from a directory.
        Returns:
            vtkImageData: The loaded volume data.
        """
        if not os.path.isdir(directory_path):
            raise ValueError(f"Directory not found: {directory_path}")

        self.reader.SetDirectoryName(directory_path)
        self.reader.Update()

        self.image_data = self.reader.GetOutput()
        return self.image_data

    def get_dimensions(self):
        if self.image_data:
            return self.image_data.GetDimensions()
        return None

    def get_spacing(self):
        if self.image_data:
            return self.image_data.GetSpacing()
        return None
