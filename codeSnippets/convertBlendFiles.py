import bpy

import argparse
parser = argparse.ArgumentParser(description='Convert blender file to pickle')
parser.add_argument('blender_filename', help='Required positional argument')
args = parser.parse_args()

blend_file_path = f'blends/{args.blender_filename}.blend'
output_fbx_path = f'models/{args.blender_filename}.fbx'

print(f'Converting: "{blend_file_path}" to "{output_fbx_path}"')

# Load the blend file
bpy.ops.wm.open_mainfile(filepath=blend_file_path)

# Export to FBX with specific settings
bpy.ops.export_scene.fbx(
    filepath=output_fbx_path,
    use_selection=False,
    path_mode='COPY',
    embed_textures=True,
)

