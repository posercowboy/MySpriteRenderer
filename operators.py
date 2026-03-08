import bpy
from bpy.props import PointerProperty, StringProperty, BoolProperty, CollectionProperty
from .utils import camera_setup, add_cameras, get_armature_animations, get_selected_actions, start_spritesheet_render
from bpy.types import PropertyGroup

#operators for add-on
class ActionItem(PropertyGroup):
    name: bpy.props.StringProperty(name="Action Name") # type: ignore
    use: bpy.props.BoolProperty(name='Use', default=False) #type: ignore

def register_props():
    bpy.types.Scene.obj_main = PointerProperty(
        name= "Selected Armature",
        type= bpy.types.Object
        
    )

    bpy.types.Scene.render_output_path = StringProperty(
        name = "Render Output",
        description = "Choose where to save your renders",
        default = "",
        subtype ='DIR_PATH'  
    )   

    bpy.types.Scene.file_name = StringProperty(
        name="Model Name",
        description= "Name of the model used in spritesheets",
        default=""
    )

    bpy.types.Scene.sprite_actions = CollectionProperty(
        type=ActionItem
    )

    bpy.types.Scene.stop_render = bpy.props.BoolProperty(
        name = "Stop Render",
        default= False
    )

    bpy.types.Scene.sprite_global_ortho = bpy.props.FloatProperty(
        name = " Global Ortho Scale ",
        default=7.5,
        min = 0.001
    )

    bpy.types.Scene.sprite_render_progress = bpy.props.FloatProperty(
        name = "Render Progress",
        description= "Progress of spritesheet renderer",
        default = 0.0,
        min = 0.0,
        max = 1.0
    )

def unregister_props():
    del bpy.types.Scene.obj_main
    del bpy.types.Scene.render_output_path
    del bpy.types.Scene.file_name
    del bpy.types.Scene.sprite_actions 
    del bpy.types.Scene.stop_render
    del bpy.types.Scene.sprite_global_ortho
    del bpy.types.Scene.sprite_render_progress

class OBJECT_OT_run_sprites_render(bpy.types.Operator):
    bl_idname = "object.run_sprites_render"
    bl_label = "Render Spritesheets"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        scene = context.scene
        armature = scene.obj_main
        animations = get_selected_actions(scene)

        directions = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW' ]
        camera_names = {
		'N': 'cam1',
		'NE': 'cam2', 
		'E': 'cam3', 
		'SE': 'cam4',
		'S': 'cam5',
		'SW': 'cam6', 
		'W': 'cam7',
		'NW': 'cam8', 
	}
    
        if not armature or armature.type != 'ARMATURE':
            self.report({'WARNING'}, "No armature selected")
            return {'CANCELLED'}
        
        if not animations:
            self.report({'WARNING'}, "No actions selected")
            return {'CANCELLED'}
        
        if armature.animation_data is None:
            armature.animation_data_create()
        
        scene.stop_render = False

        start_spritesheet_render(scene, armature, animations, camera_names, directions)
        return {'FINISHED'}
    
class OBJECT_OT_cancel_sprites_render(bpy.types.Operator):
    bl_idname = "object.cancel_sprites_render"
    bl_label = "Cancel Spritesheet Render"

    def execute(self, context):
        context.scene.stop_render = True
        self.report({'INFO'}, "Render cancelled")
        return {'FINISHED'}

class OBJECT_OT_set_active_armature(bpy.types.Operator):
    bl_idname = "object.set_active_armature"
    bl_label = "Select Armature"

    def execute(self, context):
        obj = context.scene.obj_main

        if obj is None:
            self.report({'WARNING'},"No object selected")
            return {'CANCELLED'}
        
        if obj.type != 'ARMATURE':
            self.report({'WARNING'}, "Selected object is not an armature")
            return {'CANCELLED'}
        
        self.report({'INFO'}, f"{obj.name} set as selected armature")
        return {'FINISHED'}
        
class OBJECT_OT_collect_armature_actions(bpy.types.Operator):
    bl_idname = "armature.collect_actions"
    bl_label = "Find Armature Animations"

    def execute(self, context):
        scene = context.scene
        obj = scene.obj_main

        if not obj:
            self.report({'WARNING'}, "No armature selected")
            return {'CANCELLED'}
        
        scene.sprite_actions.clear()

        actions = get_armature_animations(scene.obj_main)

        for action in actions:
            item = scene.sprite_actions.add()
            item.name = action.name
            item.use = False

        self.report({'INFO'}, f"Found{len(actions)} actions")
        return {'FINISHED'}        
    
class OBJECT_OT_save_render(bpy.types.Operator):
    bl_idname= "object.save_render"
    bl_label= "Select Folder to Save Spritesheet"

    def execute(self, context):
        model_name = context.scene.file_name
        if not model_name:
            self.report({'WARNING'}, "Please enter a model name")
            return {'CANCELLED'}
        
        folder = context.scene.render_output_path
        if not folder:
            self.report({'WARNING'}, "No folder selected")
            return {'CANCELLED'}
        
        full_path = f"{folder}/{model_name}_spritesheet.png"
        context.scene.render.filepath = full_path
        bpy.ops.render.render(write_still=True)

        self.report({'INFO'}, f"Spritesheet saved to {full_path}")
        return {'FINISHED'}
    
class OBJECT_OT_generate_eight_scene_cameras(bpy.types.Operator):

    bl_idname = "object.generate_eight_scene_cameras" 
    bl_label = "Generate 8 Cameras"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        obj_main = context.scene.obj_main
        if not obj_main:
            self.report({'WARNING'}, "No armature selected.")
            return {'CANCELLED'}
        
        add_cameras(obj_main, count=8)
        camera_setup(obj_main, count=8)

        self.report({'INFO'}, "8 cameras placed into scene.")
        return {'FINISHED'}

class OBJECT_OT_generate_four_scene_cameras(bpy.types.Operator):

    bl_idname = "object.generate_four_scene_cameras" 
    bl_label = "Generate 4 Cameras"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        obj_main = context.scene.obj_main
        if not obj_main:
            self.report({'WARNING'}, "No armature selected")
            return {'CANCELLED'}
        
        add_cameras(obj_main, count=4)
        camera_setup(obj_main, count=4)

        self.report({'INFO'}, "4 cameras placed into scene.")
        return {'FINISHED'}
        
class SPRITE_OT_ortho_scale(bpy.types.Operator):
    bl_idname = "sprite.ortho_scale"
    bl_label = "Set Orthographic Scale"

    def execute(self, context):
        scale = context.scene.sprite_global_ortho

        for obj in context.scene.objects:
            if obj.type == 'CAMERA':
                cam = obj.data
                cam.type = 'ORTHO'
                cam.ortho_scale = scale

        return {'FINISHED'}

class OBJECT_OT_camera_delete(bpy.types.Operator):
    bl_idname = "object.camera_delete"
    bl_label = "Delete All Scene Cameras"
    bl_description = "Delete all camera objects in the scene"

    def execute(self, context):
        cameras = [obj for obj in context.scene.objects if obj.type == 'CAMERA']
        for cam in cameras:
            bpy.data.objects.remove(cam, do_unlink=True)
        self.report({'INFO'}, f"Deleted {len(cameras)} cameras")
        return {'FINISHED'}

classes= [
    ActionItem, 
    OBJECT_OT_generate_eight_scene_cameras,
    OBJECT_OT_set_active_armature,
    OBJECT_OT_save_render,
    OBJECT_OT_collect_armature_actions,
    OBJECT_OT_run_sprites_render,
    OBJECT_OT_cancel_sprites_render,
    SPRITE_OT_ortho_scale,
    OBJECT_OT_camera_delete,
    OBJECT_OT_generate_four_scene_cameras
]

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    register_props()

def unregister():
    unregister_props()
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

