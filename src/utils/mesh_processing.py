import vtk

class MeshGenerator:
    """
    Utility class for generating 3D meshes from volumetric masks.
    """
    @staticmethod
    def generate_mesh(mask, smoothing_iterations=15, pass_band=0.001, feature_angle=120.0):
        """
        Generates a high-quality mesh from a binary mask (vtkImageData).

        Args:
            mask (vtkImageData): The input binary mask.
            smoothing_iterations (int): Number of iterations for smoothing.
            pass_band (float): Pass band for the windowed sinc filter.
            feature_angle (float): Feature angle for smoothing.

        Returns:
            vtkPolyData: The generated mesh.
        """
        if not mask:
            raise ValueError("Input mask cannot be None")

        # Create a contour from the mask
        mc = vtk.vtkDiscreteMarchingCubes()
        mc.SetInputData(mask)
        mc.SetValue(0, 1) # Assuming mask foreground value is 1
        mc.Update()

        # Smooth the mesh using Windowed Sinc Filter
        # This reduces the "staircase" effect typical of Marching Cubes on binary masks
        smoother = vtk.vtkWindowedSincPolyDataFilter()
        smoother.SetInputConnection(mc.GetOutputPort())
        smoother.SetNumberOfIterations(smoothing_iterations)
        smoother.BoundarySmoothingOff()
        smoother.FeatureEdgeSmoothingOff()
        smoother.SetFeatureAngle(feature_angle)
        smoother.SetPassBand(pass_band)
        smoother.NonManifoldSmoothingOn()
        smoother.NormalizeCoordinatesOn()
        smoother.Update()

        # Calculate normals for better shading
        normals = vtk.vtkPolyDataNormals()
        normals.SetInputConnection(smoother.GetOutputPort())
        normals.SetFeatureAngle(60.0)
        normals.Update()

        return normals.GetOutput()
