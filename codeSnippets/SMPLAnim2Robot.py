import bpy
import numpy as np
import mathutils

# Clear all existing meshes and armatures
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.object.select_by_type(type='MESH')
bpy.ops.object.select_by_type(type='ARMATURE')
bpy.data.objects["Cube"].select_set(True)
bpy.ops.object.delete()

from scipy.spatial.transform import Rotation as R

# Load the FBX model
bpy.ops.import_scene.fbx(filepath="ybot.fbx")

def set_pose_from_rodrigues(armature, bone_name, rodrigues, rodrigues_reference=None, frame=1):  # I wish frame=bpy.data.scenes[0].frame_current worked here, but it doesn't
    rod = mathutils.Vector((rodrigues[0], rodrigues[1], rodrigues[2]))
    angle_rad = rod.length
    axis = rod.normalized()

    pbone = armature.pose.bones[bone_name]
    pbone.rotation_mode = 'QUATERNION'
    quat = mathutils.Quaternion(axis, angle_rad)

    if rodrigues_reference is None:
        pbone.rotation_quaternion = quat
    else:
        # SMPL-X is adding the reference rodrigues rotation to the
        # relaxed hand rodrigues rotation, so we have to do the same here.
        # This means that pose values for relaxed hand model cannot be
        # interpreted as rotations in the local joint coordinate system of the relaxed hand.
        # https://github.com/vchoutas/smplx/blob/f4206853a4746139f61bdcf58571f2cea0cbebad/smplx/body_models.py#L1190
        #   full_pose += self.pose_mean
        rod_reference = Vector((rodrigues_reference[0], rodrigues_reference[1], rodrigues_reference[2]))
        rod_result = rod + rod_reference
        angle_rad_result = rod_result.length
        axis_result = rod_result.normalized()
        quat_result = Quaternion(axis_result, angle_rad_result)
        pbone.rotation_quaternion = quat_result

    pbone.keyframe_insert(data_path="rotation_quaternion", frame=frame)

    if bone_name == 'pelvis':
        pbone.keyframe_insert('location', frame=frame)
        
        
    return

from SmplObject import SmplObjects
smplObjects = SmplObjects(".")

bone_names = smplObjects.joints
print("bone_names:", bone_names)
poses_array = smplObjects.files['SMPL_DanceMoves.pkl']['smpl_poses']

#>>> print(smplObjects.files['SMPL_DanceMoves.pkl']['smpl_poses'][0].size)
#72
#>>> 72 / 3
#24.0
#>>> print(smplObjects.files['SMPL_DanceMoves.pkl']['smpl_poses'].size)
#64800
armature = bpy.data.objects['smpl']  # Name of robot armature

num_frames = poses_array.size
                
for frame, pose_row in enumerate(poses_array[:num_frames], start=1):
    current_pose = pose_row.reshape(-1, 3)   
    print("Doing frame",frame,"pose:",current_pose)
    for i, bone_name in enumerate(bone_names):
        set_pose_from_rodrigues(armature, bone_name, current_pose[i], frame=frame)
                







# Point Camera at the robot?
import bpy
import mathutils

# Assuming your character's name is "Armature". Replace with your actual armature's name if different.
character = bpy.data.objects["smpl"]

# Get the camera object
camera = bpy.data.objects["Camera"]

# Set the camera location to be some distance away from the character, e.g., 10 units along the Z-axis
camera.location = character.location + mathutils.Vector((0, 0, 10))

# Point the camera to the character
direction = character.location - camera.location
# Normalize the direction vector
rot_quat = direction.to_track_quat('-Y', 'Z')
camera.rotation_euler = rot_quat.to_euler()

# Adjust the camera's focal length for zoom
bpy.data.cameras[camera.data.name].lens = 85  # Adjust this value as needed


#Track to robot

# Create a "Track To" constraint on the camera
track_to = camera.constraints.new(type='TRACK_TO')
track_to.target = character

# Set the Up axis to 'UP_Y' and the Track axis to 'TRACK_NEGATIVE_Z'
track_to.up_axis = 'UP_X'
track_to.track_axis = 'TRACK_NEGATIVE_Z'


# If you want to adjust zoom by changing the camera's distance from the character instead:
# camera.location += direction.normalized() * distance_change_value















bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = num_frames
if False:
    # Set up render settings
    bpy.context.scene.render.image_settings.file_format = 'PNG'
    bpy.context.scene.render.filepath = "png_frames/frame_"
    bpy.context.scene.render.use_file_extension = True
else:
    bpy.context.scene.render.image_settings.file_format = 'FFMPEG'
    bpy.context.scene.render.ffmpeg.format = 'MPEG4'
    bpy.context.scene.render.ffmpeg.codec = 'H264'
    bpy.context.scene.render.filepath = "movies/output.mp4"

# Render the animation
bpy.ops.render.render(animation=True)
