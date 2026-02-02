from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QGridLayout, QFileDialog, QDockWidget, QToolBar
)
from PyQt6.QtGui import QAction
from PyQt6.QtCore import Qt, QThread
from vtk.qt.QVTKRenderWindowInteractor import QVTKRenderWindowInteractor
import vtk
from src.utils.dicom_handler import DICOMHandler
from src.ui.segmentation_panel import SegmentationPanel
from src.ui.workers import DICOMLoadWorker

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Medical Imaging App Prototype")
        self.resize(1200, 800)

        # DICOM Handler
        self.dicom_handler = DICOMHandler()

        # Viewers
        self.viewers = []

        # Central Widget
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        # Main Layout
        self.main_layout = QVBoxLayout(self.central_widget)

        # Quad View Layout
        self.grid_layout = QGridLayout()
        self.main_layout.addLayout(self.grid_layout)

        # Create 4 VTK widgets
        self.vtkWidget_axial = self.create_vtk_widget()
        self.vtkWidget_sagittal = self.create_vtk_widget()
        self.vtkWidget_coronal = self.create_vtk_widget()
        self.vtkWidget_3d = self.create_vtk_widget()

        # Add to grid
        self.grid_layout.addWidget(self.vtkWidget_axial, 0, 0)
        self.grid_layout.addWidget(self.vtkWidget_sagittal, 0, 1)
        self.grid_layout.addWidget(self.vtkWidget_coronal, 1, 0)
        self.grid_layout.addWidget(self.vtkWidget_3d, 1, 1)

        # Initialize Viewers (ResliceImageViewers for 2D views)
        self.setup_viewers()

        # Menu Bar
        self.create_menu_bar()

        # Toolbar
        self.create_toolbar()

        # Dock Widgets
        self.create_dock_widgets()

        # Initialize interactors
        self.vtkWidget_axial.Initialize()
        self.vtkWidget_axial.Start()
        self.vtkWidget_sagittal.Initialize()
        self.vtkWidget_sagittal.Start()
        self.vtkWidget_coronal.Initialize()
        self.vtkWidget_coronal.Start()
        self.vtkWidget_3d.Initialize()
        self.vtkWidget_3d.Start()

    def create_vtk_widget(self):
        """Creates a QVTKRenderWindowInteractor."""
        vtkWidget = QVTKRenderWindowInteractor(self.central_widget)
        return vtkWidget

    def setup_viewers(self):
        # We use vtkResliceImageViewer for the 3 orthogonal views
        for i, widget in enumerate([self.vtkWidget_axial, self.vtkWidget_coronal, self.vtkWidget_sagittal]):
            viewer = vtk.vtkResliceImageViewer()
            viewer.SetupInteractor(widget.GetRenderWindow().GetInteractor())
            viewer.SetRenderWindow(widget.GetRenderWindow())
            viewer.SetSliceOrientation(i)  # 0: XY (Axial), 1: XZ (Coronal), 2: YZ (Sagittal) - Verify mapping
            # Actually standard mapping: 2: Axial (XY), 1: Coronal (XZ), 0: Sagittal (YZ) usually?
            # Let's trust VTK constants if available, or just map manually.
            # vtkResliceImageViewer::SLICE_ORIENTATION_XY = 2
            # vtkResliceImageViewer::SLICE_ORIENTATION_XZ = 1
            # vtkResliceImageViewer::SLICE_ORIENTATION_YZ = 0

            # Let's map explicitely:
            if widget == self.vtkWidget_axial:
                viewer.SetSliceOrientationToXY()
            elif widget == self.vtkWidget_sagittal:
                viewer.SetSliceOrientationToYZ() # Sagittal
            elif widget == self.vtkWidget_coronal:
                viewer.SetSliceOrientationToXZ() # Coronal

            viewer.GetRenderer().SetBackground(0, 0, 0)
            self.viewers.append(viewer)

        # 3D View setup (Standard Renderer)
        self.renderer_3d = vtk.vtkRenderer()
        self.renderer_3d.SetBackground(0.1, 0.1, 0.1)
        self.vtkWidget_3d.GetRenderWindow().AddRenderer(self.renderer_3d)

    def create_menu_bar(self):
        menu_bar = self.menuBar()

        # File Menu
        file_menu = menu_bar.addMenu("File")

        open_action = QAction("Open DICOM Folder", self)
        open_action.triggered.connect(self.open_dicom_folder)
        file_menu.addAction(open_action)

        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # View Menu
        view_menu = menu_bar.addMenu("View")
        # Can add toggle for dock widgets here

    def create_toolbar(self):
        toolbar = QToolBar("Tools")
        self.addToolBar(toolbar)

        # Distance Tool
        dist_action = QAction("Distance", self)
        dist_action.setCheckable(True)
        dist_action.triggered.connect(self.toggle_distance_tool)
        toolbar.addAction(dist_action)

    def toggle_distance_tool(self, checked):
        if checked:
            # Enable Distance Widget on the 2D viewers
            # vtkDistanceWidget typically requires a specific interactor style or just the interactor
            # We will instantiate it for the axial view for demonstration
            if not hasattr(self, 'distance_widget'):
                self.distance_widget = vtk.vtkDistanceWidget()
                self.distance_widget.SetInteractor(self.vtkWidget_axial.GetRenderWindow().GetInteractor())
                self.distance_widget.CreateDefaultRepresentation()
            self.distance_widget.On()
        else:
            if hasattr(self, 'distance_widget'):
                self.distance_widget.Off()

    def set_seed_picking_mode(self, enabled):
        self.seed_picking_enabled = enabled
        if enabled:
            # Add observer to viewers
            for viewer in self.viewers:
                # Use a specific style or just add observer to interactor
                interactor = viewer.GetRenderWindow().GetInteractor()
                self.seed_picker_observer = interactor.AddObserver(
                    "LeftButtonPressEvent", self.on_seed_pick
                )
        else:
            # Remove observer (this is tricky if we don't track the id per viewer)
            # For prototype, we might just leave it or handle it better
            pass

    def on_seed_pick(self, obj, event):
        if not getattr(self, 'seed_picking_enabled', False):
            return

        # Get the click position
        click_pos = obj.GetEventPosition()
        picker = vtk.vtkPropPicker()
        picker.Pick(click_pos[0], click_pos[1], 0, obj.GetRenderWindow().GetRenderers().GetFirstRenderer())
        world_pos = picker.GetPickPosition()

        print(f"Picked seed at: {world_pos}")
        self.seg_panel.set_seed_point(world_pos)

        # Disable picking after one pick
        self.set_seed_picking_mode(False)

    def world_to_image_coords(self, world_pos):
        if not self.dicom_handler.image_data:
            return (0, 0, 0)

        # Transform world to image space
        # Simple method: (pos - origin) / spacing
        origin = self.dicom_handler.image_data.GetOrigin()
        spacing = self.dicom_handler.image_data.GetSpacing()

        ijk = [0, 0, 0]
        for i in range(3):
            ijk[i] = int(round((world_pos[i] - origin[i]) / spacing[i]))
        return ijk

    def create_dock_widgets(self):
        self.seg_dock = QDockWidget("Segmentation", self)
        self.seg_panel = SegmentationPanel(self)
        self.seg_dock.setWidget(self.seg_panel)
        self.seg_dock.setAllowedAreas(Qt.DockWidgetArea.RightDockWidgetArea)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.seg_dock)

    def open_dicom_folder(self):
        folder_path = QFileDialog.getExistingDirectory(self, "Select DICOM Directory")
        if folder_path:
            print(f"Loading DICOM from: {folder_path}")

            # Setup Thread and Worker
            self.thread = QThread()
            self.worker = DICOMLoadWorker(folder_path)
            self.worker.moveToThread(self.thread)

            # Connect signals
            self.thread.started.connect(self.worker.run)
            self.worker.finished.connect(self.on_dicom_loaded)
            self.worker.error.connect(self.on_dicom_load_error)

            # Cleanup
            self.worker.finished.connect(self.thread.quit)
            self.worker.finished.connect(self.worker.deleteLater)
            self.thread.finished.connect(self.thread.deleteLater)
            self.worker.error.connect(self.thread.quit)
            self.worker.error.connect(self.worker.deleteLater)

            # Start
            self.thread.start()

    def on_dicom_loaded(self, handler):
        self.dicom_handler = handler
        self.update_views(handler.image_data)
        print("DICOM Loaded successfully.")

    def on_dicom_load_error(self, error_message):
        print(f"Error loading DICOM: {error_message}")

    def update_views(self, image_data):
        for viewer in self.viewers:
            viewer.SetInputData(image_data)
            viewer.Render()

        self.update_3d_view(image_data)

    def update_3d_view(self, image_data):
        self.renderer_3d.RemoveAllViewProps()

        # Volume Mapper
        # Use SmartVolumeMapper to automatically select best available method (GPU/CPU)
        mapper = vtk.vtkSmartVolumeMapper()
        mapper.SetInputData(image_data)

        # Volume Property
        volume_property = vtk.vtkVolumeProperty()
        volume_property.ShadeOn()
        volume_property.SetInterpolationTypeToLinear()

        # Define opacity (Transfer function) - Basic Bone Preset
        opacity = vtk.vtkPiecewiseFunction()
        opacity.AddPoint(-3024, 0.0)
        opacity.AddPoint(-77, 0.0)
        opacity.AddPoint(94, 0.29)
        opacity.AddPoint(179, 0.55)
        opacity.AddPoint(260, 0.84)
        opacity.AddPoint(3071, 0.91)
        volume_property.SetScalarOpacity(opacity)

        # Define color
        color = vtk.vtkColorTransferFunction()
        color.AddRGBPoint(-3024, 0.0, 0.0, 0.0)
        color.AddRGBPoint(-77, 0.55, 0.25, 0.15)
        color.AddRGBPoint(94, 0.88, 0.60, 0.29)
        color.AddRGBPoint(179, 1.0, 0.94, 0.95)
        color.AddRGBPoint(260, 1.0, 1.0, 1.0)
        color.AddRGBPoint(3071, 0.83, 0.66, 1.0)
        volume_property.SetColor(color)

        # Volume
        volume = vtk.vtkVolume()
        volume.SetMapper(mapper)
        volume.SetProperty(volume_property)

        self.renderer_3d.AddVolume(volume)
        self.renderer_3d.ResetCamera()
        self.vtkWidget_3d.GetRenderWindow().Render()

    def show_mask_3d(self, mask):
        # Quick visualization of the mask in 3D using isosurface
        mc = vtk.vtkDiscreteMarchingCubes()
        mc.SetInputData(mask)
        mc.SetValue(0, 1) # Mask value is 1
        mc.Update()

        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputConnection(mc.GetOutputPort())
        mapper.ScalarVisibilityOff()

        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        actor.GetProperty().SetColor(1.0, 0.0, 0.0) # Red
        actor.GetProperty().SetOpacity(0.5)

        # Remove previous mask actors if any (pseudo-code, simplistic)
        # For now just add
        self.renderer_3d.AddActor(actor)
        self.vtkWidget_3d.GetRenderWindow().Render()

    def generate_mesh_from_mask(self, mask):
        # Similar to show_mask_3d but maybe we want to keep it separate or process it further
        # This function generates a high-quality mesh from the mask
        print("Generating 3D mesh...")
        mc = vtk.vtkDiscreteMarchingCubes()
        mc.SetInputData(mask)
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

        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputConnection(smoother.GetOutputPort())
        mapper.ScalarVisibilityOff()

        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        actor.GetProperty().SetColor(0.0, 1.0, 0.0) # Green

        self.renderer_3d.AddActor(actor)
        self.vtkWidget_3d.GetRenderWindow().Render()
