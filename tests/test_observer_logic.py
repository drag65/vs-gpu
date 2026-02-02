import sys
import os
import unittest
from unittest.mock import MagicMock, patch

# Add current directory to path
sys.path.append(os.getcwd())

# Define a base class for QMainWindow that is NOT a MagicMock
class MockQMainWindow:
    def __init__(self):
        pass
    def setWindowTitle(self, title): pass
    def resize(self, w, h): pass
    def setCentralWidget(self, w): pass
    def addDockWidget(self, area, w): pass
    def menuBar(self): return MagicMock()
    def addToolBar(self, tb): pass
    def close(self): pass

# Setup mocks
mock_qt_widgets = MagicMock()
mock_qt_widgets.QMainWindow = MockQMainWindow
# Use instances of MagicMock so they are callable and return new Mocks
mock_qt_widgets.QWidget = MagicMock()
mock_qt_widgets.QVBoxLayout = MagicMock()
mock_qt_widgets.QGridLayout = MagicMock()
mock_qt_widgets.QFileDialog = MagicMock()
mock_qt_widgets.QDockWidget = MagicMock()
mock_qt_widgets.QToolBar = MagicMock()

sys.modules['vtk'] = MagicMock()
# Ensure vtkResliceImageViewer returns unique instances
sys.modules['vtk'].vtkResliceImageViewer.side_effect = lambda *args, **kwargs: MagicMock()

sys.modules['PyQt6'] = MagicMock()
sys.modules['PyQt6.QtWidgets'] = mock_qt_widgets
sys.modules['PyQt6.QtGui'] = MagicMock()
sys.modules['PyQt6.QtCore'] = MagicMock()
sys.modules['vtk.qt.QVTKRenderWindowInteractor'] = MagicMock()

# Mock internal dependencies
sys.modules['src.utils.dicom_handler'] = MagicMock()
sys.modules['src.ui.segmentation_panel'] = MagicMock()

# Now import the class
import src.ui.main_window
from src.ui.main_window import MainWindow

class TestObserverLogic(unittest.TestCase):
    def setUp(self):
        # We need QVTKRenderWindowInteractor to return unique mocks each time it is instantiated
        mock_vtkWidget_class = MagicMock(side_effect=lambda *args, **kwargs: MagicMock())

        with patch('src.ui.main_window.QVTKRenderWindowInteractor', mock_vtkWidget_class):
            self.window = MainWindow()

        # Manually set up viewers with mocked interactors for testing
        self.assertEqual(len(self.window.viewers), 3)

    def test_add_remove_observers(self):
        # Setup mocks for interactors
        interactors = []
        for viewer in self.window.viewers:
            # viewer is a unique mock now
            mock_interactor = MagicMock()
            viewer.GetRenderWindow.return_value.GetInteractor.return_value = mock_interactor
            interactors.append(mock_interactor)

            # Setup AddObserver to return a unique tag
            mock_interactor.AddObserver.return_value = len(interactors) # tag 1, 2, 3

        # Enable seed picking
        self.window.set_seed_picking_mode(True)

        # Verify AddObserver was called on each interactor
        for interactor in interactors:
            interactor.AddObserver.assert_called_with("LeftButtonPressEvent", self.window.on_seed_pick)

        # Disable seed picking
        self.window.set_seed_picking_mode(False)

        # Verify RemoveObserver was called on each interactor with the correct tag
        for i, interactor in enumerate(interactors):
            tag = i + 1
            interactor.RemoveObserver.assert_called_with(tag)

if __name__ == '__main__':
    unittest.main()
