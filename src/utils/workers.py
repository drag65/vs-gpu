from PyQt6.QtCore import QObject, pyqtSignal
import vtk

class MeshGenerationWorker(QObject):
    finished = pyqtSignal(object) # Carries vtkPolyData
    error = pyqtSignal(str)

    def __init__(self, mask):
        super().__init__()
        self.mask = mask

    def run(self):
        try:
            print("Worker started...")
            mc = vtk.vtkDiscreteMarchingCubes()
            mc.SetInputData(self.mask)
            mc.SetValue(0, 1)
            mc.Update()

            # Smooth the mesh
            smoother = vtk.vtkWindowedSincPolyDataFilter()
            smoother.SetInputConnection(mc.GetOutputPort())
            smoother.SetNumberOfIterations(15)
            smoother.BoundarySmoothingOff()
            smoother.FeatureEdgeSmoothingOff()
            smoother.SetFeatureAngle(120.0)
            smoother.SetPassBand(0.001)
            smoother.NonManifoldSmoothingOn()
            smoother.NormalizeCoordinatesOn()
            smoother.Update()

            # DeepCopy to ensure thread safety when passing back
            output = vtk.vtkPolyData()
            output.DeepCopy(smoother.GetOutput())

            self.finished.emit(output)
            print("Worker finished.")

        except Exception as e:
            self.error.emit(str(e))
