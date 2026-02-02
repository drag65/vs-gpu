import unittest
import vtk
from src.utils.mesh_processing import MeshGenerator

class TestMeshGenerator(unittest.TestCase):
    def setUp(self):
        # Create a simple synthetic binary mask (cube)
        self.image_data = vtk.vtkImageData()
        self.image_data.SetDimensions(20, 20, 20)
        self.image_data.SetSpacing(1.0, 1.0, 1.0)
        self.image_data.SetOrigin(0.0, 0.0, 0.0)
        self.image_data.AllocateScalars(vtk.VTK_UNSIGNED_CHAR, 1)

        dims = self.image_data.GetDimensions()
        for z in range(dims[2]):
            for y in range(dims[1]):
                for x in range(dims[0]):
                    # Create a cube in the center
                    if 5 <= x < 15 and 5 <= y < 15 and 5 <= z < 15:
                        self.image_data.SetScalarComponentFromFloat(x, y, z, 0, 1)
                    else:
                        self.image_data.SetScalarComponentFromFloat(x, y, z, 0, 0)

    def test_generate_mesh(self):
        poly_data = MeshGenerator.generate_mesh(self.image_data)

        self.assertIsNotNone(poly_data, "PolyData should not be None")
        self.assertGreater(poly_data.GetNumberOfPoints(), 0, "Mesh should have points")
        self.assertGreater(poly_data.GetNumberOfCells(), 0, "Mesh should have cells")

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            MeshGenerator.generate_mesh(None)

if __name__ == '__main__':
    unittest.main()
