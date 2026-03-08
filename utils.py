import bpy
import os
import math
from PIL import Image

_render_state = None

#helper functions

camera_data = [
	{'direction': 'N', 'locationXYZ': (0.0, -5.1, 5.1), 'rotationXYZ': (math.radians(45.0), 0.0, 0.0)},
	{'direction': 'NE', 'locationXYZ': (-5.0, -4.8, 7.0),'rotationXYZ': (math.radians(45.0), 0.0, math.radians(-45.0))},
	{'direction': 'E', 'locationXYZ': (-5.0, -0.1, 5.1), 'rotationXYZ': (math.radians(45.0), 0.0, math.radians(-90.0))},
	{'direction': 'SE', 'locationXYZ': (-5.0, 4.8, 7.0), 'rotationXYZ': (math.radians(45.0), 0.0, math.radians(-135.0))},
	{'direction': 'S', 'locationXYZ': (0.0, 4.8, 5.1), 'rotationXYZ': (math.radians(45.0), 0.0, math.radians(-180.0))},
	{'direction': 'SW', 'locationXYZ': (5.0, 4.8, 7.0), 'rotationXYZ': (math.radians(45.0), 0.0, math.radians(135.0))},
	{'direction': 'W', 'locationXYZ': (5.0, -0.1, 5.1), 'rotationXYZ': (math.radians(45.0), 0.0, math.radians(90.0))},
	{'direction': 'NW', 'locationXYZ': (5.0, -5.1, 7.0), 'rotationXYZ': (math.radians(45.0), 0.0, math.radians(45.0))},
	]

def get_camera_subset(count = 8):
	if count == 4:
		set_directions = ['N', 'E', 'S', 'W']
	else:
		set_directions = [cam['direction'] for cam in camera_data]
	return [cam for cam in camera_data if cam['direction'] in set_directions]

def add_cameras(obj_main, count = 8):
	if not obj_main:
		print("No armature selected.")
		return
	
	for obj in [o for o in bpy.data.objects if o.type == 'CAMERA' and o.name.startswith("cam")]:
		bpy.data.objects.remove(obj, do_unlink=True)

	for i in range(count):
		cam_data_block = bpy.data.cameras.new(name=f"cam{i+1}_data")
		new_cam = bpy.data.objects.new(name=f"cam{i+1}", object_data = cam_data_block)
		bpy.context.scene.collection.objects.link(new_cam)

		new_cam.parent = obj_main
		new_cam.matrix_parent_inverse = obj_main.matrix_world.inverted()

	bpy.context.view_layer.update()
	print(f"{count} cameras added.")

def camera_setup(obj_main, count=8):
	subset = get_camera_subset(count)

	for i, cam_info in enumerate(subset):
		cam_name = f"cam{i+1}"
		cam_obj = bpy.data.objects.get(cam_name)
		if cam_obj is None:
			continue

		cam_obj.data.type = 'ORTHO'
		cam_obj.location = cam_info['locationXYZ']
		cam_obj.rotation_mode = 'XYZ'
		cam_obj.rotation_euler = cam_info['rotationXYZ']

def get_armature_animations(obj):
	if not obj or obj.type != 'ARMATURE':
		return[]
    
	arm_bones = {b.name for b in obj.pose.bones}
	associated_actions = []

	for action in bpy.data.actions:
		if action.name.startswith("EmptyAction"):
			continue
        
		associated_actions.append(action)
		
	return associated_actions	

def get_selected_actions(scene):
	selected_actions = []

	bpy.context.view_layer.update()

	if not scene.obj_main:
		return selected_actions

	armature = scene.obj_main

	for item in scene.sprite_actions:
		if item.use:
			action = bpy.data.actions.get(item.name)
			if action is None:
				continue
			start_frame = int(action.frame_range[0])
			end_frame = int(action.frame_range[1])
			selected_actions.append({
				"name": action.name,
				"action": action,
				"start_frame": start_frame,
				"end_frame": end_frame,
				"num_frames": end_frame - start_frame + 1

			})

	return selected_actions

def start_spritesheet_render(scene, armature, animations, camera_names, directions):
	
	global _render_state

	total_frames = 0
	for anim in animations:
		total_frames += anim['num_frames'] * len(directions)
	
	if total_frames == 0:
		total_frames = 1

	_render_state = {
		'scene': scene,
		'armature' : armature,
		'animations' : animations,
		'camera_names': camera_names,
		'directions': directions,
		'anim_index': 0,
		'dir_index': 0,
		'frame_index': 0,
		'frames_done': 0,
		'total_frames': total_frames,
		'spriteSheet': None,
	}

	scene.stop_render = False

	bpy.app.timers.register(render_next_frame, first_interval=0.1)

def render_next_frame():

	global _render_state

	state = _render_state

	if state is None:
		return None
	
	scene = state['scene']
	animations = state['animations']
	directions = state['directions']
	armature = state['armature']
	camera_names = state['camera_names']

	if getattr(scene, 'stop_render', False):
		print("Render cancelled")
		_render_state = None
		scene.sprite_render_progress = 0.0
		return None
	
	if state['anim_index'] >= len(animations):
		print("All spritesheets rendered")
		_render_state = None
		scene.sprite_render_progress = 1.0
		return None
	
	anim = animations[state['anim_index']]
	start_frame = anim['start_frame']
	end_frame = anim['end_frame']
	action_anim = anim['action']
	num_frames = anim['num_frames']
	action_name = anim['name']

	spriteSize = scene.render.resolution_x
	basePath = scene.render_output_path
	modelName = scene.file_name

	if state['frame_index'] == 0 and state['dir_index'] == 0:
		state['spriteSheet'] = Image.new(
			'RGBA',
			(spriteSize * num_frames, spriteSize * len(directions)),
			(0, 0, 0, 0)
		)

	spriteSheet = state['spriteSheet']
	direction = directions[state['dir_index']]
	cam_obj = bpy.data.objects[camera_names[direction]]
	scene.camera = cam_obj

	if armature.animation_data is None:
		armature.animation_data_create()
		

	armature.animation_data.action = action_anim

	frame = start_frame + state['frame_index']
	scene.frame_set(frame)
	bpy.context.view_layer.update()

	scene.render.image_settings.media_type = 'IMAGE'
	scene.render.image_settings.file_format = 'PNG'
	scene.render.image_settings.color_mode = 'RGBA'
	scene.render.film_transparent = True

	frame_file = os.path.join(
		basePath, f"{modelName}_{action_name}_{direction}_{state['frame_index']:04d}.png"
	)

	scene.render.filepath = frame_file
	bpy.ops.render.render(write_still=True)

	frame_image = Image.open(frame_file).convert("RGBA")
	spriteSheet.paste(
		frame_image,
		(state['frame_index'] * spriteSize, 
   		state['dir_index'] * spriteSize)
	)
	frame_image.close()
	os.remove(frame_file)

	state['frames_done'] += 1
	
	state['frame_index'] += 1

	if start_frame + state['frame_index'] > end_frame:
		state['frame_index'] = 0
		state['dir_index'] += 1

	if state['dir_index'] >= len(directions):

		finalPath = os.path.join(
			basePath,
			f"{modelName}_{action_name}_spritesheet.png"
		)

		spriteSheet.save(finalPath)
		print(f"Finished rendering {action_name}")

		state['dir_index'] = 0
		state['anim_index'] += 1

	total_frames = state['total_frames']

	if total_frames > 0:
		progress = state['frames_done'] / total_frames
	else:
		progress = 0
	scene.sprite_render_progress = progress

	return 0.1