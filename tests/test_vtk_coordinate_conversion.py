import vtk
import math

def test_coordinate_conversion():
    # Create a vtkImageData
    image_data = vtk.vtkImageData()
    image_data.SetDimensions(10, 10, 10)
    image_data.SetSpacing(1.0, 1.0, 1.0)
    image_data.SetOrigin(0.0, 0.0, 0.0)

    # Set a direction matrix (Rotation 45 degrees around Z)
    # Cos(45) = 0.707, Sin(45) = 0.707
    # Matrix:
    # 0.707 -0.707 0
    # 0.707  0.707 0
    # 0      0     1

    angle = math.radians(45)
    c = math.cos(angle)
    s = math.sin(angle)

    direction = vtk.vtkMatrix3x3()
    direction.SetElement(0, 0, c)
    direction.SetElement(0, 1, -s)
    direction.SetElement(0, 2, 0)
    direction.SetElement(1, 0, s)
    direction.SetElement(1, 1, c)
    direction.SetElement(1, 2, 0)
    direction.SetElement(2, 0, 0)
    direction.SetElement(2, 1, 0)
    direction.SetElement(2, 2, 1)

    image_data.SetDirectionMatrix(direction)

    # Test Point in IJK
    ijk_original = [5, 5, 5]

    # Convert to World (Physical) using VTK
    world_pos = [0.0, 0.0, 0.0]
    image_data.TransformIndexToPhysicalPoint(ijk_original, world_pos)
    print(f"IJK: {ijk_original} -> World: {world_pos}")

    # Now convert back using TransformPhysicalPointToContinuousIndex
    ijk_continuous = [0.0, 0.0, 0.0]
    image_data.TransformPhysicalPointToContinuousIndex(world_pos, ijk_continuous)

    print(f"World: {world_pos} -> IJK Continuous: {ijk_continuous}")

    # Round to nearest integer
    ijk_result = [int(round(x)) for x in ijk_continuous]
    print(f"IJK Rounded: {ijk_result}")

    assert ijk_result == ijk_original
    print("Test Passed!")

if __name__ == "__main__":
    test_coordinate_conversion()
