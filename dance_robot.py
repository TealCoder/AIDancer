import bpy
import numpy as np
import mathutils
import math

from scipy.spatial.transform import Rotation as R

# Electronic music attribution: https://www.bensound.com
# Pop Dance:
# Music by https://www.bensound.com
# License code: PO4VLFJOF4KWUNVO
# House:
# Music I use: https://www.bensound.com
# License code: 9DXQELJ45PG8XBQN

# cd ~/projects/paperDoll/EDGE/EDGE
# ffmpeg -i ~/Downloads/house.mp3  custom_music/house.wav
# python test.py --music_dir custom_music/ --save_motions
# python dance_robot.py # needs ybot.fbx and SMPL_DanceMoves.pkl
# ffmpeg -i ../../projects/paperDoll/EDGE/StrawberryMafia-NotLockedp.mp3 -i movies/output.mp4 -c:v copy -c:a aac -strict experimental -shortest RobotButt.mkv
make_png_frames = False # False to make a mp4
num_frames = 0 # 0 for all poses file

# Clear all existing meshes and armatures
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.object.select_by_type(type='MESH')
bpy.ops.object.select_by_type(type='ARMATURE')
#bpy.data.objects["Cube"].select_set(True)
bpy.ops.object.delete()

bpy.data.objects["Cube"].location = mathutils.Vector((-3, 0, -1))

# Load the FBX model
bpy.ops.import_scene.fbx(filepath="ybot.fbx")

def set_pose_from_rodrigues(armature, bone_name, rodrigues, rodrigues_reference=None, frame=1):
    
    if bone_name == 'm_avg_Pelvis':
        #print("Pelvis:", rodrigues[0], rodrigues[1], rodrigues[2])
        #rodrigues[0] -= 1.6 # Pitch
        #rodrigues[1] += 0 # Yaw
        #rodrigues[2] += 0 # Roll?
        #print("New:", rodrigues[0], rodrigues[1], rodrigues[2])
        pass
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

    if bone_name == 'm_avg_Pelvis':
        #correction_quaternion = mathutils.Quaternion((0, .1, .1, 0))
        angle = math.radians(90)
        axis = (-1.0, 0.0, 0.0)
        correction_quaternion = mathutils.Quaternion(axis, angle)
        corrected_quat = correction_quaternion @ pbone.rotation_quaternion
        pbone.rotation_quaternion = corrected_quat

    pbone.keyframe_insert(data_path="rotation_quaternion", frame=frame)

    # SPH: Since I rotated him 90deg his translations gotta move to, but too much math for me.
    if bone_name == 'm_avg_Pelvis' and False:  
        pbone.location = trans_array[frame-1]
        pbone.keyframe_insert('location', frame=frame)

    return

from SmplObject import SmplObjects
smplObjects = SmplObjects(".")

bone_names = smplObjects.joints
print("bone_names:", bone_names)
poses_array = smplObjects.files['SMPL_DanceMoves.pkl']['smpl_poses']
trans_array = smplObjects.files['SMPL_DanceMoves.pkl']['smpl_trans']

armature = bpy.data.objects['smpl']  # Name of robot armature
if (num_frames == 0 or num_frames > poses_array.shape[0]):
    num_frames = poses_array.shape[0]
print("num_frames",num_frames)
                
for frame, pose_row in enumerate(poses_array[:num_frames], start=1):
    current_pose = pose_row.reshape(-1, 3)   
    print("Doing frame",frame,"of",num_frames)
    for i, bone_name in enumerate(bone_names):
        set_pose_from_rodrigues(armature, bone_name, current_pose[i], frame=frame)
                







# Point Camera at the robot?
character = bpy.data.objects["smpl"]
camera = bpy.data.objects["Camera"]

# Set the camera location to be some distance away from the character, e.g., 10 units along the Z-axis
camera.location = mathutils.Vector((-3, -7, 2))

# Calculate the direction vector from the camera to the character
direction = character.location - camera.location
# Calculate the rotation quaternion that points the camera's '-Z' axis toward the direction
rotation_quat = direction.to_track_quat('-Z', 'Y')
# Set the camera's rotation mode to 'XYZ' Euler to apply the rotation
camera.rotation_mode = 'XYZ'
# Convert the quaternion to Euler angles
camera.rotation_euler = rotation_quat.to_euler()

# Tilt the camera up a little
from math import radians
camera.rotation_euler.x += radians(5)

# Add a new Track To constraint; but it tracks to his feet, not middle.
#track_to = camera.constraints.new(type='TRACK_TO')
#track_to.target = character #.pose.bones['m_avg_Head']




### Background Image

# Load image
image_path = './Background.jpg'  # Replace with your image path
img = bpy.data.images.load(image_path)

# Set environment texture
world = bpy.context.scene.world
if not world:
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world

# Use nodes
world.use_nodes = True
nodes = world.node_tree.nodes

# Clear existing nodes
for node in nodes:
    nodes.remove(node)

# Add Background node
background = nodes.new(type='ShaderNodeBackground')

# Add Environment Texture node
env_texture = nodes.new(type='ShaderNodeTexEnvironment')
env_texture.image = img  # Link the loaded image to the texture node
env_texture.projection = 'EQUIRECTANGULAR'  # Options: 'FLAT', 'EQUIRECTANGULAR', 'MIRROR_BALL'

# Add Output node
world_output = nodes.new(type='ShaderNodeOutputWorld')

# Link nodes
links = world.node_tree.links
links.new(background.outputs['Background'], world_output.inputs['Surface'])
links.new(env_texture.outputs['Color'], background.inputs['Color'])


# Update the scene
bpy.context.view_layer.update()












bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = num_frames
if make_png_frames:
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


print("num_frames",num_frames)
