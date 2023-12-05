import bpy

# Specify names
source_armature_name = "smpl"
target_armature_name = "skeleton"
source_bone_name = "m_avg_R_Shoulder"  # Replace with your source bone name
target_bone_name = "R_Shoulder"  # Replace with your target bone name


def create_or_get_driver(armature, bone_name, data_path, index):
    # Ensure the armature has animation data
    if not armature.animation_data:
        armature.animation_data_create()

    # Check if the driver already exists
    for fcurve in armature.animation_data.drivers:
        if fcurve.data_path == data_path and fcurve.array_index == index:
            return fcurve.driver

    # Create a new driver
    return armature.animation_data.drivers.new(data_path, index=index).driver


# Get the target armature object
target_armature = bpy.data.objects[target_armature_name]

# Ensure the target armature has animation data
if not target_armature.animation_data:
    target_armature.animation_data_create()

# Get the target bone
target_bone = target_armature.pose.bones[target_bone_name]

# Define the data path and index for the driver (e.g., Z-axis rotation)
data_path = target_bone.path_from_id("rotation_euler")
index = 2  # Index for Z-axis

# Create or get the driver
driver = create_or_get_driver(target_armature, target_bone_name, data_path, index)

# Create a driver for the Z-axis rotation
fcurve = target_armature.animation_data.drivers.new(data_path)
driver = fcurve.driver

# Add a variable to the driver and configure it
var = driver.variables.new()
var.name = 'var'
var.type = 'TRANSFORMS'

# Set the target of the driver variable
var.targets[0].id = bpy.data.objects[source_armature_name]
var.targets[0].bone_target = source_bone_name
var.targets[0].transform_type = 'ROT_X'
var.targets[0].transform_space = 'LOCAL_SPACE'





# Set the driver expression (e.g., invert the value with -var)
driver.expression = "-var"