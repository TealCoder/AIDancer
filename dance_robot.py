import bpy
import numpy as np
import mathutils
import math

# TODO: 
#  Make the minecraft textures nicer
# Maybe do:
#  Make the Background nicer
#  Execute Homer simpson and other minecraft things
#  Copy this script and animate multiple people
#     could we just export the animations and line them up next to eachother
#     ( Not for the SMPL guy)
#  Get all these variables fixed
#  Does the stick man really have a way to glue his feet to the floor?

import argparse
parser = argparse.ArgumentParser(description='Render the pkl dances')
parser.add_argument('--movie', nargs='?', help='generate the movie at this filename')
parser.add_argument('--dance', nargs='?', help='The dance_moves.pkl file in the dances dir')
parser.add_argument('--model', nargs='?', help='The model model.fbx file in the models dir')
# Later; background, 
args = parser.parse_args()

make_png_frames = True # False to make a mp4
num_frames = 1 # 0 for all poses file
output_filepath = "movies/"
if args.movie is not None:
    make_png_frames = False
    num_frames = 0
    output_filepath += args.movie + ".mp4"
    print(f'Making movie at: {output_filepath}')
else:
    print('Making preview.')

fbx_file = "models/ybot.fbx" # The EDGE robot
fbx_file = "models/ynat.fbx" # The Nate model that needs rerigging
fbx_file = "models/SMPL_Man.fbx"
fbx_file = "models/minecraftDefault.fbx" # Minecraft default loading steve.png
fbx_file = "models/ybot4-purple-samitransparent.fbx"
fbx_file = "models/fiverr-anime-girl.fbx"
if args.model is not None:
    fbx_file = "models/" + args.model # needs to be fbx, but I ussually copy from ls
    print('Model provided:',fbx_file)
else:
    print('No model provided; defaulting to:',fbx_file)

model_name = 'smpl' # Robot, Minecraft

# Dance moves 
pkl_file = 'test_StrawberryMafia-NotLockedp.pkl'
if args.dance is not None:
    pkl_file = "test_" + args.dance + ".pkl"
    print('Dance provided:',pkl_file)
else:
    print('No dance file provided; defaulting to:',pkl_file)

#background image
background_img = 'backgrounds/MineCraftBackgound.jpg'  # Replace with your image path
background_img = 'backgrounds/Background.jpg'  # Replace with your image path
background_img = ""


# Electronic music attribution: https://www.bensound.com
# Pop Dance:
# Music by https://www.bensound.com
# License code: PO4VLFJOF4KWUNVO
# House:
# Music I use: https://www.bensound.com
# License code: 9DXQELJ45PG8XBQN

# Commands to make this project work:
# cd ~/projects/paperDoll/EDGE/EDGE
# ffmpeg -i ~/Downloads/house.mp3  custom_music/house.wav
# python test.py --music_dir custom_music/ --save_motions
# python dance_robot.py # needs ybot.fbx and SMPL_DanceMoves.pkl
# ffmpeg -i ../../projects/paperDoll/EDGE/StrawberryMafia-NotLockedp.mp3 -i movies/output.mp4 -c:v copy -c:a aac -strict experimental -shortest RobotButt.mkv

# Clear all existing meshes and armatures
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.object.select_by_type(type='MESH')
bpy.ops.object.select_by_type(type='ARMATURE')
bpy.data.objects["Cube"].select_set(True)
bpy.ops.object.delete()

# bpy.data.objects["Cube"].location = mathutils.Vector((-3, 0, -1))

# Load the FBX model
bpy.ops.import_scene.fbx(filepath=fbx_file)








# Attempts with offset math:
rotation_matrix1 = np.array([
    [0, 0, 1],
    [0, 1, 0],
    [-1, 0, 0]
]) #hmm, that one wasn't right.
rotation_matrix2 = np.array([
    [0, 0, -1],
    [0, 1, 0],
    [1, 0, 0]
]) #still wrong
rotation_matrix3 = np.array([
    [1, 0, 0],
    [0, 0, -1],
    [0, 1, 0]
]) # good!
rotation_matrix4 = np.array([[
  1 , 0,  0],[
  0 , 0 , 1],[
  0, -1 , 0],
])
rotation_matrix5 = np.array([[
  0, -1,  0],[
  1,  0 , 0],[
  0 , 0,  1]
])
rotation_matrix6 = np.array([[
  0 , 1 , 0],[
 -1 , 0 , 0],[
  0  ,0 , 1]
])



# Set pose from the smpl file's poses
def set_pose_from_rodrigues(armature, bone_name, rodrigues, frame=1):
    rod = mathutils.Vector((rodrigues[0], rodrigues[1], rodrigues[2]))
    angle_rad = rod.length
    axis = rod.normalized()

    # Apply the rotation to the bone
    if not bone_name in armature.pose.bones:
        print("No Bone:",bone_name)
        return
    pbone = armature.pose.bones[bone_name]
    pbone.rotation_mode = 'QUATERNION'
    quat = mathutils.Quaternion(axis, angle_rad)

    pbone.rotation_quaternion = quat

    # The EDGE dancer stands on the wrong axis; rotate him to the correct one:
    if bone_name == 'm_avg_Pelvis':
        #correction_quaternion = mathutils.Quaternion((0, .1, .1, 0))
        angle = math.radians(90)
        axis = (-1.0, 0.0, 0.0)
        correction_quaternion = mathutils.Quaternion(axis, angle)
        corrected_quat = correction_quaternion @ pbone.rotation_quaternion
        pbone.rotation_quaternion = corrected_quat

    pbone.keyframe_insert(data_path="rotation_quaternion", frame=frame)

    # Apply the movement to the dancer's whole body.
    # Needs to be applyied to the root node: m_avg_Pelvis for robot/minecrat
    if bone_name == 'm_avg_Pelvis':
        trans_array[frame-1][2] -= 1.9 # Center of where I've been keeping the dancer
        pbone.location = trans_array[frame-1].dot(rotation_matrix3)
        pbone.keyframe_insert('location', frame=frame)
        # Hack to move SMPL guy
        if 'm_avg_root' in armature.pose.bones: # Root node for the smpl models
            #this does not seem to do anything.
            #pbone = armature.pose.bones['m_avg_root']
            #pbone.location = trans_array[frame-1].dot(rotation_matrix3)
            #pbone.keyframe_insert('location', frame=frame)
            #this is a total Hack; moves the whole dude
            armature.location = trans_array[frame-1].dot(rotation_matrix6) - [3,0,0]
            armature.keyframe_insert('location', frame=frame)
    return

from SmplObject import SmplObjects
smplObjects = SmplObjects("dances")

bone_names = smplObjects.joints
print("bone_names:", bone_names)
poses_array = smplObjects.files[pkl_file]['smpl_poses']
trans_array = smplObjects.files[pkl_file]['smpl_trans']

armature = bpy.data.objects[model_name]
if (num_frames == 0 or num_frames > poses_array.shape[0]):
    num_frames = poses_array.shape[0]
    start_frame= 0
print("num_frames",num_frames)
                
for frame, pose_row in enumerate(poses_array[:num_frames], start=1):
    current_pose = pose_row.reshape(-1, 3)   
    print("Doing frame",frame,"of",num_frames)
    for i, bone_name in enumerate(bone_names):
        set_pose_from_rodrigues(armature, bone_name, current_pose[i], frame=frame)
                







# Point Camera at the robot?
character = bpy.data.objects[model_name]
camera = bpy.data.objects["Camera"]

# Set the camera location to be some distance away from the character, e.g., 10 units along the Z-axis
# For landscape: 
camera.location = mathutils.Vector((-3, -7, 2))
# For portrait: camera.location = mathutils.Vector((-3, -5, 3.5))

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
camera.rotation_euler.x += radians(7.5)

# Add a new Track To constraint; but it tracks to his feet, not middle.
#track_to = camera.constraints.new(type='TRACK_TO')
#track_to.target = character #.pose.bones['m_avg_Head']


### Background Image
if background_img != "":
    cam = bpy.context.scene.camera

    img = bpy.data.images.load(background_img)
    cam.data.show_background_images = True
    bg = cam.data.background_images.new()
    bg.image = img
    bpy.context.scene.render.film_transparent = True

    ### Composting

    #scene = bpy.context.scene
    #nodetree = scene.node_tree
    bpy.context.scene.use_nodes = True
    tree = bpy.context.scene.node_tree

    for every_node in tree.nodes:
        tree.nodes.remove(every_node)

    RenderLayers_node = tree.nodes.new('CompositorNodeRLayers')   
    RenderLayers_node.location = -300,300

    comp_node = tree.nodes.new('CompositorNodeComposite')   
    comp_node.location = 400,300

    AplhaOver_node = tree.nodes.new(type="CompositorNodeAlphaOver")
    AplhaOver_node.location = 150,450

    Scale_node = tree.nodes.new(type="CompositorNodeScale")
    bpy.data.scenes["Scene"].node_tree.nodes["Scale"].space = 'RENDER_SIZE'
    Scale_node.location = -150,500

    Image_node = tree.nodes.new(type="CompositorNodeImage")
    Image_node.image = img  
    Image_node.location = -550,500

    links = tree.links
    link1 = links.new(RenderLayers_node.outputs[0], AplhaOver_node.inputs[2])
    link2 = links.new(AplhaOver_node.outputs[0], comp_node.inputs[0])
    link3 = links.new(Scale_node.outputs[0], AplhaOver_node.inputs[1])
    link4 = links.new(Image_node.outputs[0], Scale_node.inputs[0])

### Spherical Background Image
if False:

    # Load image
    img = bpy.data.images.load(background_img)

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
    env_texture.projection = 'EQUIRECTANGULAR' 

    # Add Output node
    world_output = nodes.new(type='ShaderNodeOutputWorld')

    # Link nodes
    links = world.node_tree.links
    links.new(background.outputs['Background'], world_output.inputs['Surface'])
    links.new(env_texture.outputs['Color'], background.inputs['Color'])


    # Update the scene
    bpy.context.view_layer.update()








# Set the resolution for the render output
# For a portrait format suitable for cell phones, 
# the height (resolution_y) should be greater than the width (resolution_x)

# Example: Setting the resolution to 1080x1920 for a full HD portrait format
#bpy.context.scene.render.resolution_x = 1080
#bpy.context.scene.render.resolution_y = 1920

# Ensure the scale is set to 100% for full resolution
#bpy.context.scene.render.resolution_percentage = 100







### RENDER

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
    bpy.context.scene.render.filepath = output_filepath

# All this dev null stuff is to make blender be quiet when rendering
import os
import sys
original_stdout_fd = sys.stdout.fileno()
saved_stdout_fd = os.dup(original_stdout_fd)
with open(os.devnull, 'w') as devnull:
    #os.dup2(devnull.fileno(), original_stdout_fd) #uncomment to shut blender up
    bpy.ops.render.render(animation=True) # Render the animation
# Restore the original stdout
os.dup2(saved_stdout_fd, original_stdout_fd)
os.close(saved_stdout_fd)

# Outside the block, print statements will work as usual
print("This will be printed")


print("num_frames",num_frames)
