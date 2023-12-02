import bpy
import numpy as np
import mathutils
import math

# TODO: 
#  Make the minecraft textures nicer
# Maybe do:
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
fbx_file = "models/fiverr-anime-girl.fbx"
fbx_file = "models/minecraftDefault.fbx" # Minecraft default loading steve.png
fbx_file = "models/ybot4-purple-samitransparent.fbx"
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
background_img = 'backgrounds/Background.jpg'
background_img = 'backgrounds/MineCraftBackgound.jpg'
background_img = ""
background_img = 'backgrounds/background-ryan-de-hamer-M94UCAMycqA-unsplash.jpg'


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



# This is an attempted transfer of state from the robot armature to the chick
source_armature_name = "smpl"
target_armature_name = "skeleton"
#source_armature = bpy.data.objects[source_armature_name]
#target_armature = bpy.data.objects[target_armature_name]

# Function to switch armature mode
def switch_armature_mode(armature, mode):
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode=mode)

    
if False: # Trying to transfer motions

    def hook_up_bones(source_bone_name,target_bone_name):
        
        # Ensure you're in Pose Mode
        switch_armature_mode(target_armature,mode='POSE')
        
        # Get the pose bone from the target armature
        target_pose_bone = target_armature.pose.bones[target_bone_name]
        
        # Remove all constraints from the bone
        for constraint in target_pose_bone.constraints:
            target_pose_bone.constraints.remove(constraint)
        
        # Add a Copy Transforms constraint to the target bone
        constraint = target_pose_bone.constraints.new('COPY_TRANSFORMS')
        constraint.name = "Copy Transforms from Source"
        constraint.target = source_armature
        constraint.subtarget = source_bone_name
        
        # Setting the spaces (Local to Local)
        constraint.target_space = 'LOCAL'
        constraint.owner_space = 'LOCAL'

    # All of these are good; they all point the same direction on both things.
    hook_up_bones("m_avg_Pelvis", "Pelvis")
    hook_up_bones("m_avg_Spine1", "Spine1")
    hook_up_bones("m_avg_Spine2", "Spine2")
    hook_up_bones("m_avg_Spine3", "Spine3")
    hook_up_bones("m_avg_Head", "Head")

    # I ignore Hand_end, Head_end I don't think they are used. 
    # L_Foot_end Doesn't do anything either.
    def match_rolls(source_bone_name,target_bone_name):
        # Get the edit bones
        source_edit_bone = source_armature.data.edit_bones[source_bone_name]
        target_edit_bone = target_armature.data.edit_bones[target_bone_name]
        # Match the roll of the target bone to the source bone
        target_edit_bone.roll = source_edit_bone.roll
    # Switch both armatures to Edit Mode
    switch_armature_mode(source_armature, 'EDIT')
    switch_armature_mode(target_armature, 'EDIT')
    match_rolls("m_avg_Pelvis", "Pelvis")
    match_rolls("m_avg_Spine1", "Spine1")
    match_rolls("m_avg_Spine2", "Spine2")
    match_rolls("m_avg_Spine3", "Spine3")
    match_rolls("m_avg_Head", "Head")
    # Return both armatures to Object Mode
    switch_armature_mode(source_armature, 'OBJECT')
    switch_armature_mode(target_armature, 'OBJECT')

if False:        
    hook_up_bones("m_avg_L_Collar", "L_Collar")
    hook_up_bones("m_avg_L_Shoulder", "L_Shoulder")
    hook_up_bones("m_avg_L_Elbow", "L_Elbow")
    hook_up_bones("m_avg_L_Wrist", "L_Wrist")
    hook_up_bones("m_avg_L_Hand", "L_Hand")

    hook_up_bones("m_avg_R_Collar", "R_Collar")
    hook_up_bones("m_avg_R_Shoulder", "R_Shoulder")
    hook_up_bones("m_avg_R_Elbow", "R_Elbow")
    hook_up_bones("m_avg_R_Wrist", "R_Wrist")
    hook_up_bones("m_avg_R_Hand", "R_Hand")

    hook_up_bones("m_avg_R_Hip", "R_Hip")
    hook_up_bones("m_avg_R_Knee", "R_Knee")
    hook_up_bones("m_avg_R_Ankle", "R_Ankle")
    hook_up_bones("m_avg_R_Foot", "R_Foot")

    hook_up_bones("m_avg_L_Hip", "L_Hip")
    hook_up_bones("m_avg_L_Knee", "L_Knee")
    hook_up_bones("m_avg_L_Ankle", "L_Ankle")
    hook_up_bones("m_avg_L_Foot", "L_Foot")
    
    match_rolls("m_avg_L_Collar", "L_Collar")
    match_rolls("m_avg_L_Shoulder", "L_Shoulder")
    match_rolls("m_avg_L_Elbow", "L_Elbow")
    match_rolls("m_avg_L_Wrist", "L_Wrist")
    match_rolls("m_avg_L_Hand", "L_Hand")

    match_rolls("m_avg_R_Collar", "R_Collar")
    match_rolls("m_avg_R_Shoulder", "R_Shoulder")
    match_rolls("m_avg_R_Elbow", "R_Elbow")
    match_rolls("m_avg_R_Wrist", "R_Wrist")
    match_rolls("m_avg_R_Hand", "R_Hand")

    match_rolls("m_avg_R_Hip", "R_Hip")
    match_rolls("m_avg_R_Knee", "R_Knee")
    match_rolls("m_avg_R_Ankle", "R_Ankle")
    match_rolls("m_avg_R_Foot", "R_Foot")
    match_rolls("m_avg_R_Foot_end", "R_Foot_end")

    match_rolls("m_avg_L_Hip", "L_Hip")
    match_rolls("m_avg_L_Knee", "L_Knee")
    match_rolls("m_avg_L_Ankle", "L_Ankle")
    match_rolls("m_avg_L_Foot", "L_Foot")
    match_rolls("m_avg_L_Foot_end", "L_Foot_end")

    match_rolls("m_avg_Pelvis", "Pelvis")
    match_rolls("m_avg_Spine1", "Spine1")
    match_rolls("m_avg_Spine2", "Spine2")
    match_rolls("m_avg_Spine3", "Spine3")
    match_rolls("m_avg_Head", "Head")

# Trying drivers for the upper body
if False:
    # Specify names
    source_armature_name = "smpl"
    target_armature_name = "skeleton"


    target_bone_names = ["R_Shoulder", "R_Elbow", "R_Wrist", "R_Hand", "R_Collar",
                         "L_Shoulder", "L_Elbow", "L_Wrist", "L_Hand", "L_Collar"]

    # Get the target armature
    target_armature = bpy.data.objects[target_armature_name]

    # Ensure in Pose Mode
    bpy.context.view_layer.objects.active = target_armature
    bpy.ops.object.mode_set(mode='POSE')

    # Set each target bone's rotation mode to 'XYZ Euler'
    for bone_name in target_bone_names:
        bone = target_armature.pose.bones[bone_name]
        bone.rotation_mode = 'XYZ'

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
        ("m_avg_R_Shoulder", "R_Shoulder", 'ROT_Z', 'ROT_X', 'var'),
        ("m_avg_R_Elbow", "R_Elbow", 'ROT_X', 'ROT_Y', '-var'),
        ("m_avg_R_Elbow", "R_Elbow", 'ROT_Y', 'ROT_Z', '-var'),
        ("m_avg_R_Elbow", "R_Elbow", 'ROT_Z', 'ROT_X', 'var'),
        ("m_avg_R_Wrist", "R_Wrist", 'ROT_X', 'ROT_Y', '-var'),
        ("m_avg_R_Wrist", "R_Wrist", 'ROT_Y', 'ROT_Z', '-var'),
        ("m_avg_R_Wrist", "R_Wrist", 'ROT_Z', 'ROT_X', 'var'),
        ("m_avg_R_Collar", "R_Collar", 'ROT_X', 'ROT_Y', '-var'),
        ("m_avg_R_Collar", "R_Collar", 'ROT_Y', 'ROT_Z', '-var'),
        ("m_avg_R_Collar", "R_Collar", 'ROT_Z', 'ROT_X', 'var'),
        ("m_avg_R_Hand", "R_Hand", 'ROT_X', 'ROT_Y', '-var'),
        ("m_avg_R_Hand", "R_Hand", 'ROT_Y', 'ROT_Z', '-var'),
        ("m_avg_R_Hand", "R_Hand", 'ROT_Z', 'ROT_X', 'var'),
        ("m_avg_L_Shoulder", "L_Shoulder", 'ROT_X', 'ROT_Y', 'var'),
        ("m_avg_L_Shoulder", "L_Shoulder", 'ROT_Y', 'ROT_Z', '-var'),
        ("m_avg_L_Shoulder", "L_Shoulder", 'ROT_Z', 'ROT_X', '-var'),
        ("m_avg_L_Elbow", "L_Elbow", 'ROT_X', 'ROT_Y', 'var'),
        ("m_avg_L_Elbow", "L_Elbow", 'ROT_Y', 'ROT_Z', '-var'),
        ("m_avg_L_Elbow", "L_Elbow", 'ROT_Z', 'ROT_X', '-var'),
        ("m_avg_L_Wrist", "L_Wrist", 'ROT_X', 'ROT_Y', 'var'),
        ("m_avg_L_Wrist", "L_Wrist", 'ROT_Y', 'ROT_Z', '-var'),
        ("m_avg_L_Wrist", "L_Wrist", 'ROT_Z', 'ROT_X', '-var'),
        ("m_avg_L_Collar", "L_Collar", 'ROT_X', 'ROT_Y', 'var'),
        ("m_avg_L_Collar", "L_Collar", 'ROT_Y', 'ROT_Z', '-var'),
        ("m_avg_L_Collar", "L_Collar", 'ROT_Z', 'ROT_X', '-var'),
        ("m_avg_L_Hand", "L_Hand", 'ROT_X', 'ROT_Y', 'var'),
        ("m_avg_L_Hand", "L_Hand", 'ROT_Y', 'ROT_Z', '-var'),
        ("m_avg_L_Hand", "L_Hand", 'ROT_Z', 'ROT_X', '-var'),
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
# For landscape and two characters: 
camera.location = mathutils.Vector((-3, -7, 2))
# For portrait: 
#camera.location = mathutils.Vector((-3, -4, 2))

# Calculate the direction vector from the camera to the character
direction = character.location - camera.location

# When there are two characters to keep track of:
direction = mathutils.Vector((-3, 0, 0)) - camera.location

# Calculate the rotation quaternion that points the camera's '-Z' axis toward the direction
rotation_quat = direction.to_track_quat('-Z', 'Y')
# Set the camera's rotation mode to 'XYZ' Euler to apply the rotation
camera.rotation_mode = 'XYZ'
# Convert the quaternion to Euler angles
camera.rotation_euler = rotation_quat.to_euler()

# Tilt the camera up a little
from math import radians
# For two characters in landscape: 
camera.rotation_euler.x += radians(8)
# For portrait: 
#camera.rotation_euler.x += radians(12)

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
#bpy.context.scene.render.resolution_y = 1080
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
