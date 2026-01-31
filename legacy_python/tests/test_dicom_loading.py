import unittest
import os
import shutil
import pydicom
from pydicom.dataset import FileDataset, FileMetaDataset
from pydicom.uid import UID
import datetime
import numpy as np
from src.utils.dicom_handler import DICOMHandler

class TestDICOMHandler(unittest.TestCase):
    def setUp(self):
        self.test_dir = "test_dicom_data"
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
        os.makedirs(self.test_dir)
        self.create_dummy_dicom()

    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def create_dummy_dicom(self):
        # Create a dummy DICOM file using pydicom
        filename = os.path.join(self.test_dir, "test.dcm")
        file_meta = FileMetaDataset()
        file_meta.MediaStorageSOPClassUID = UID('1.2.840.10008.5.1.4.1.1.2')
        file_meta.MediaStorageSOPInstanceUID = UID("1.2.3")
        file_meta.ImplementationClassUID = UID("1.2.3.4")

        ds = FileDataset(filename, {}, file_meta=file_meta, preamble=b"\0" * 128)
        ds.PatientName = "Test^Patient"
        ds.PatientID = "123456"
        ds.is_little_endian = True
        ds.is_implicit_VR = True
        ds.SOPClassUID = file_meta.MediaStorageSOPClassUID
        ds.SOPInstanceUID = file_meta.MediaStorageSOPInstanceUID

        # Add basic image data attributes
        ds.Modality = "CT"
        ds.SeriesInstanceUID = UID("1.2.3.4.5")
        ds.StudyInstanceUID = UID("1.2.3.4.6")
        ds.FrameOfReferenceUID = UID("1.2.3.4.7")
        ds.BitsAllocated = 16
        ds.BitsStored = 16
        ds.HighBit = 15
        ds.PixelRepresentation = 1
        ds.SamplesPerPixel = 1
        ds.PhotometricInterpretation = "MONOCHROME2"
        ds.Rows = 64
        ds.Columns = 64
        ds.PixelSpacing = [1.0, 1.0]
        ds.ImageOrientationPatient = [1, 0, 0, 0, 1, 0]
        ds.ImagePositionPatient = [0, 0, 0]
        ds.SliceThickness = 1.0

        # Pixel data
        pixel_data = np.zeros((64, 64), dtype=np.int16)
        ds.PixelData = pixel_data.tobytes()

        ds.save_as(filename)

    def test_load_dicom(self):
        handler = DICOMHandler()
        image_data = handler.load_dicom_directory(self.test_dir)
        self.assertIsNotNone(image_data)

        dims = handler.get_dimensions()
        # vtkDICOMImageReader usually loads it as 3D, so Z might be 1
        self.assertEqual(dims[0], 64)
        self.assertEqual(dims[1], 64)
        # We created 1 file, so Z should be 1
        self.assertEqual(dims[2], 1)

if __name__ == '__main__':
    unittest.main()
