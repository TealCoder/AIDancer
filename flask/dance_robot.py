#!/usr/bin/python

import time
# Initialize a dictionary to store checkpoints
checkpoints = {}
# Function to add a checkpoint
def add_checkpoint(name):
    checkpoints[name] = time.time()
    
add_checkpoint('Start')
import bpy # This is everything Blender.
import numpy as np # np.array
import mathutils # vector and more
import math # radians()
import os # softlink for skins
import sys
from pathlib import Path

# TODO: 
#  Make the minecraft textures nicer
#  Get all these variables fixed
#  Does the stick man really have a way to glue his feet to the floor?


add_checkpoint('Imports Complete')

import argparse
parser = argparse.ArgumentParser(description='Render the pkl dances')
parser.add_argument('--movie', nargs='?', help='generate the movie at this filename')
parser.add_argument('--png', nargs='?', help='generate the movie\' png_frames at this filename')
parser.add_argument('--dance', nargs='?', help='The test_<dance_moves>.pkl file in the dances dir')
parser.add_argument('--model', nargs='?', help='The model <model.fbx> file in the models dir')
parser.add_argument('--skin', nargs='?', help='The minecraft character\'s skin.')
parser.add_argument('--background',nargs='?', help='The background picture.')
parser.add_argument('--transparent-frames', type=Path, help='Write transparent PNG frames to this directory')
parser.add_argument('--frames', type=int, help='Limit the number of frames for a test render')
args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else None)

make_png_frames = True # False to make a mp4
num_frames = 1 # 0 for all poses file
output_filepath = "movies/"
png_dir="png_frames/"
if args.movie is not None:
    make_png_frames = False
    num_frames = 900 # 30 fps; 900frames = 30s
    output_filepath += args.movie + ".mp4"
    print(f'Making movie at: {output_filepath}')
elif args.png is not None:
    make_png_frames = True
    num_frames = 900
    png_dir=png_dir+args.png+"/"
    print(f'Making frames at: {output_filepath}')
elif args.transparent_frames is not None:
    num_frames = 900
    png_dir = str(args.transparent_frames)
    args.transparent_frames.mkdir(parents=True, exist_ok=True)
else:
    print('Making preview frames in: png_frames/')
if args.frames is not None:
    if args.frames < 1:
        parser.error('--frames must be positive')
    num_frames = args.frames

fbx_file = "models/minecraftDefault.fbx" # Minecraft default loading steve.png
if False: # Trying to load the blend file.
    fbx_file = "models/SMPL_Man.fbx"
    fbx_file = "models/ybot4-purple-samitransparent.fbx"
    fbx_file = "models/ybot.fbx" # The EDGE robot
    fbx_file = "models/ybot4-purple-samitransparent.fbx"
    fbx_file = "models/SMPL_Man.fbx"
    fbx_file = "models/minecraft-alph50.fbx" # Minecraft default loading steve.png
    fbx_file = "models/minecraftDefault.fbx" # Minecraft default loading steve.png
    if args.model is not None:
        fbx_file = "models/" + args.model # needs to be fbx, but I ussually copy from ls
        print('Model provided:',fbx_file)
    else:
        print('No model provided; defaulting to:',fbx_file)


skin = 'steve'
if fbx_file == "models/minecraftDefault.fbx":
    if args.skin is not None:
        skin = args.skin
        print('Skin provided:',skin)
    else:
        print('No skin provided; defaulting to:', skin)
    target = 'skins/' + skin + '.png'
    if not os.path.exists('models/'+target):
        print(f"Error: Target models/'{target}' does not exist.")
        exit(1)
    skin_texture = Path('models', target).resolve()

model_name = 'smpl' # Robot, Minecraft

# Dance moves 
pkl_file = 'test_StrawberryMafia-NotLockedp.pkl'
if args.dance is not None:
    pkl_file = "test_" + args.dance + ".pkl"
    print('Dance provided:',pkl_file)
else:
    print('No dance file provided; defaulting to:',pkl_file)

#background image
background_img = 'backgrounds/xmas.png'
if args.background is not None:
    background_img = "backgrounds/" + args.background
    print('Background provided:',pkl_file)
else:
    print('No backgroundprovided; defaulting to:',background_img)
if args.transparent_frames is not None:
    background_img = ''

    
# Verify files are there before we do any heavy processing
missing_a_file = False
important_files = ['dances/'+pkl_file, fbx_file]
if background_img:
    important_files.append(background_img)
for important_file in important_files:
    if not os.path.exists(important_file):
        print(f"Error: test '{important_file}' does not exist.")
        missing_a_file = True
if missing_a_file:
    exit(1)

add_checkpoint('Parsed Args; Verified Files')

if True:
    bpy.ops.wm.open_mainfile(filepath="models/minecraft-avatar.blend")
    for image in bpy.data.images:
        if Path(image.filepath).name == 'steve.png':
            image.filepath = str(skin_texture)
            image.reload()
else:
    # This brought the cube over as a stage; (cube is deleted in next block)
    bpy.data.objects["Cube"].location = mathutils.Vector((-3, 0, -1))

    # Clear all existing meshes and armatures
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.object.select_by_type(type='MESH')
    bpy.ops.object.select_by_type(type='ARMATURE')
    bpy.data.objects["Cube"].select_set(True) # Delete the cube
    bpy.ops.object.delete()

    # Load the FBX model
    bpy.ops.import_scene.fbx(filepath=fbx_file)

add_checkpoint('FBX Model Loaded')


# Attempts with offset math:
rotation_matrix1 = np.array([
    [0, 0, 1],
    [0, 1, 0],
    [-1, 0, 0]
])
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
        
        # HACK: Temporary? To keep him in the middle of the frame:
        pbone.location[0] = 0
        
        pbone.keyframe_insert('location', frame=frame)
        # Hack to move SMPL guy.
        #   Moving his pelvis or root bones didn't move him.
        #   So we move the whole Armiture
        if 'm_avg_root' in armature.pose.bones: # Root node for the smpl models
            armature.location = trans_array[frame-1].dot(rotation_matrix6) - [3,0,0]
            armature.keyframe_insert('location', frame=frame)
    return

add_checkpoint('Prepared Animation Functions')

sys.path.insert(0, str(Path(__file__).resolve().parent))
from SmplObject import SmplObjects
smplObjects = SmplObjects("dances")

bone_names = smplObjects.joints
poses_array = smplObjects.files[pkl_file]['smpl_poses']
trans_array = smplObjects.files[pkl_file]['smpl_trans']

armature = bpy.data.objects[model_name]
if (num_frames == 0 or num_frames > poses_array.shape[0]):
    num_frames = poses_array.shape[0]
    start_frame= 0
    
add_checkpoint('imported SMPL')
print('Creating animation.')
for frame, pose_row in enumerate(poses_array[:num_frames], start=1):
    current_pose = pose_row.reshape(-1, 3)   
    #print("Doing frame",frame,"of",num_frames)
    for i, bone_name in enumerate(bone_names):
        set_pose_from_rodrigues(armature, bone_name, current_pose[i], frame=frame)
        
add_checkpoint('Animated Model')
                


# Point Camera at the robot
character = bpy.data.objects[model_name]
camera = bpy.data.objects["Camera"]
# Set the camera location to be some distance away from the character.
# For landscape and two characters: camera.location = mathutils.Vector((-3, -7, 2))
# For portrait: 
camera.location = mathutils.Vector((-3, -5, 2))
# Calculate the direction vector from the camera to the character
direction = character.location - camera.location
# Calculate the rotation quaternion that points the camera's '-Z' axis toward the direction
rotation_quat = direction.to_track_quat('-Z', 'Y')
# Set the camera's rotation mode to 'XYZ' Euler to apply the rotation
camera.rotation_mode = 'XYZ'
# Convert the quaternion to Euler angles
camera.rotation_euler = rotation_quat.to_euler()

# Tilt the camera up a little, because it seems to be looking at his feet.
from math import radians
# For two characters in landscape: camera.rotation_euler.x += radians(8)
# For portrait: 
camera.rotation_euler.x += radians(10)



### Background Image
if background_img != "":
    cam = bpy.context.scene.camera

    img = bpy.data.images.load(str(Path(background_img).resolve()))
    cam.data.show_background_images = True
    bg = cam.data.background_images.new()
    bg.image = img
    bpy.context.scene.render.film_transparent = True

    ### Composting
    # Looks so complicated, I wonder if we could remove or simplify this.
    if True:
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
else:
    # Try to render with a transparent background
    bpy.context.scene.use_nodes = False
    bpy.context.scene.render.film_transparent = True
    bpy.context.scene.render.image_settings.color_mode = 'RGBA' # Transparency.
    # Set a background color in RGB (didn't work)
    bpy.data.worlds["World"].color = (0, 1, 0)  # Green color


# Set the resolution for the render output

# Setting the resolution to 1080x1920 for a full HD portrait format
#bpy.context.scene.render.resolution_x = 1080
#bpy.context.scene.render.resolution_y = 1920

# Half HD portrait format
bpy.context.scene.render.resolution_x = 540
bpy.context.scene.render.resolution_y = 960

# Ensure the scale is set to 100% for full resolution
bpy.context.scene.render.resolution_percentage = 100


### Experiments in Reducing time to render
# I have chats for these slightly more complicated settings:
# Set the rendering engine
# Options are 'BLENDER_EEVEE', 'CYCLES', 'BLENDER_WORKBENCH'
bpy.context.scene.render.engine = 'BLENDER_WORKBENCH'
bpy.context.scene.display.shading.light = 'FLAT'  # Choose 'STUDIO', 'FLAT', or 'MATCAP'
# Flat: user    1m39.412s
# Studio: user    1m38.236s
# Matcap: user    1m39.717s
# Note: STUDIO and MATCAP look good. FLAT makes him glow
bpy.context.scene.display.shading.color_type = 'TEXTURE'  # Use textures (i.e. minecraft skins)





shading = bpy.context.scene.display.shading
shading.show_object_outline = False
shading.use_scene_world_render = False
shading.show_cavity = False

bpy.context.scene.render.use_simplify = True








### SAVE 
# to be rendered somewhere else
if False:
    bpy.ops.file.pack_all()
    file_path = "TestRender.blend"
    bpy.ops.wm.save_as_mainfile(filepath=file_path)
    exit()


### RENDER

bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = num_frames
if make_png_frames:
    # Set up render settings
    bpy.context.scene.render.image_settings.file_format = 'PNG'
    bpy.context.scene.render.filepath = str(Path(png_dir).resolve() / 'frame_')
    bpy.context.scene.render.use_file_extension = True
else:
    bpy.context.scene.render.image_settings.file_format = 'FFMPEG'
    bpy.context.scene.render.ffmpeg.format = 'MPEG4'
    bpy.context.scene.render.ffmpeg.codec = 'H264'
    bpy.context.scene.render.filepath = output_filepath
    bpy.context.scene.render.fps = 30

    # Set the FFmpeg settings for WEBM Which should support transparancy (didn't work)
    #bpy.context.scene.render.ffmpeg.format = 'WEBM'
    #bpy.context.scene.render.ffmpeg.codec = 'VP9'  # VP9 is a common codec for WEBM
    #bpy.context.scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'  # Quality setting

add_checkpoint('Configured Scene')

print('Rendering animation.')
# All this dev null stuff is to make blender be quiet when rendering
import os
import sys
original_stdout_fd = sys.stdout.fileno()
saved_stdout_fd = os.dup(original_stdout_fd)
with open(os.devnull, 'w') as devnull:
    #os.dup2(devnull.fileno(), original_stdout_fd) #uncomment to shut blender up
    add_checkpoint('silenced output')
    bpy.ops.render.render(animation=True) # Render the animation
# Restore the original stdout
os.dup2(saved_stdout_fd, original_stdout_fd)
os.close(saved_stdout_fd)
add_checkpoint('Render Complete')


print("num_frames",num_frames)
# Calculate elapsed time for each checkpoint
elapsed_times = {name: checkpoints[name] - checkpoints["Start"] for name in checkpoints}

# Print out the checkpoints and their elapsed times
for name, elapsed in elapsed_times.items():
    print(f"Checkpoint '{name}': {elapsed:.2f} seconds since Start")
