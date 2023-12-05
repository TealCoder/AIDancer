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

# Configuration for drivers
# Format: [(source_bone, target_bone, source_axis, target_axis), ...]
driver_config = [
    ("m_avg_R_Shoulder", "R_Shoulder", 'ROT_X', 'ROT_Y', '-var'),
    ("m_avg_R_Shoulder", "R_Shoulder", 'ROT_Y', 'ROT_Z', '-var'),
    ("m_avg_R_Shoulder", "R_Shoulder", 'ROT_Z', 'ROT_X', 'var')
]
# Configuration for drivers
# Format: [(source_bone, target_bone, source_axis, target_axis), ...]
driver_config = [
    ("m_avg_R_Elbow", "R_Elbow", 'ROT_Z', 'ROT_Z', '-var'),
    ("m_avg_R_Elbow", "R_Elbow", 'ROT_Z', 'ROT_Z', 'var'),
    ("m_avg_R_Elbow", "R_Elbow", 'ROT_Z', 'ROT_Z', 'var')
]

# Get the source and target armature objects
source_armature = bpy.data.objects[source_armature_name]
target_armature = bpy.data.objects[target_armature_name]

# Axis mapping
axis_map = {'ROT_X': 0, 'ROT_Y': 1, 'ROT_Z': 2}

# Create drivers based on configuration
for src_bone, tgt_bone, src_axis, tgt_axis, rule in driver_config:
    target_bone = target_armature.pose.bones[tgt_bone]
    data_path = target_bone.path_from_id("rotation_euler")
    index = axis_map[tgt_axis]

    # Create or get the driver
    driver = create_or_get_driver(target_armature, tgt_bone, data_path, index)

    # Remove existing variables
    while driver.variables:
        driver.variables.remove(driver.variables[0])
        


    # Add a variable to the driver
    var = driver.variables.new()
    var.name = "var"
    var.type = 'TRANSFORMS'
    var.targets[0].id = source_armature
    var.targets[0].bone_target = src_bone
    var.targets[0].transform_type = src_axis
    var.targets[0].transform_space = 'LOCAL_SPACE'

    # Set the driver type to 'SCRIPTED'
    driver.type = 'SCRIPTED'
    # Set the driver expression (modify as needed)
    driver.expression = rule

# Ensure the drivers update
bpy.context.view_layer.update()
