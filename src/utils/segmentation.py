import vtk

class SegmentationTools:
    def __init__(self):
        self.threshold_filter = vtk.vtkImageThreshold()
        self.threshold_filter.ReplaceInOn()
        self.threshold_filter.SetInValue(1)  # Mask value
        self.threshold_filter.ReplaceOutOn()
        self.threshold_filter.SetOutValue(0) # Background

    def threshold_volume(self, image_data, lower, upper):
        """
        Applies thresholding to vtkImageData.
        Returns a binary mask (vtkImageData).
        """
        self.threshold_filter.SetInputData(image_data)
        self.threshold_filter.ThresholdBetween(lower, upper)
        self.threshold_filter.Update()
        return self.threshold_filter.GetOutput()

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
        connectivity.SetSeed(int(seed_point[0]), int(seed_point[1]), int(seed_point[2]))
        connectivity.ReplaceInOn()
        connectivity.ReplaceOutOn()
        connectivity.Update()

        return connectivity.GetOutput()
