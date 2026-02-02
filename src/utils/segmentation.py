import vtk

class SegmentationTools:
    def __init__(self):
        pass

    @staticmethod
    def threshold_volume(image_data, lower, upper):
        """
        Applies thresholding to vtkImageData.
        Returns a binary mask (vtkImageData).
        """
        threshold = vtk.vtkImageThreshold()
        threshold.SetInputData(image_data)
        threshold.ThresholdBetween(lower, upper)
        threshold.ReplaceInOn()
        threshold.SetInValue(1)  # Mask value
        threshold.ReplaceOutOn()
        threshold.SetOutValue(0) # Background
        threshold.Update()
        return threshold.GetOutput()

    @staticmethod
    def region_growing(image_data, seed_point, lower, upper):
        """
        Applies region growing from a seed point.
        seed_point: (x, y, z) tuple.
        Returns a binary mask (vtkImageData).
        """
        # Connected Threshold
        connectivity = vtk.vtkImageThresholdConnectivity()
        connectivity.SetInputData(image_data)
        connectivity.SetInValue(1)
        connectivity.SetOutValue(0)
        connectivity.ThresholdBetween(lower, upper)
        seeds = vtk.vtkPoints()
        seeds.InsertNextPoint(seed_point[0], seed_point[1], seed_point[2])
        connectivity.SetSeedPoints(seeds)
        connectivity.ReplaceInOn()
        connectivity.ReplaceOutOn()
        connectivity.Update()

        return connectivity.GetOutput()
