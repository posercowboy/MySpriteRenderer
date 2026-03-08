import bpy

#UI elements in Sidebar of 3D Viewport
class VIEW3D_PT_sprite_renderer_panel(bpy.types.Panel):
    bl_label = "2D Sprite Renderer"
    bl_idname = "VIEW3D_PT_sprite_renderer_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "2D Sprite Renderer"

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        render = context.scene.render
        
        #armature selection
        box = layout.box()
        box.label(text="Select Armature")
        box.prop(scene, "obj_main")
        box.operator("object.set_active_armature", text="Select Armature")

        #animation selection
        box = layout.box()
        box.label(text="Animations")
        box.operator("armature.collect_actions")
        if scene.sprite_actions:
            col = box.column(align=True)
            for item in scene.sprite_actions:
                col.prop(item, "use", text=item.name)
        else:
            box.label(text="No animations loaded")

        #camera generation
        box = layout.box()
        box.label(text="Cameras")

        box.operator("object.camera_delete", text="Delete Existing Cameras", icon='TRASH')

        row = box.row(align=True)
        row.operator("object.generate_eight_scene_cameras", text="Add 8 Cams", icon='CAMERA_DATA')
        row.operator("object.generate_four_scene_cameras", text="Add 4 Cams",)

        box.prop(context.scene, "sprite_global_ortho")
        box.operator("sprite.ortho_scale")

        #render settings
        box = layout.box()
        col = box.column(align=True)

        col.label(text="Render Settings")

        col.label(text="Resolution")
        col.prop(render, "resolution_x", text="Width")
        col.prop(render, "resolution_y", text="Height")

        col.separator()

        col.label(text="Framerate")
        col.prop(render, "fps")

        col.separator()

        col.label(text="Aspect Ratio")
        col.prop(render, "pixel_aspect_x")
        col.prop(render, "pixel_aspect_y")

        #output settings
        box = layout.box()
        box.label(text="Output Settings")
        box.prop(scene, "file_name")
        box.prop(scene, "render_output_path")

        #sprite rendering
        layout.separator()
        box = layout.box()
        box.label(text="Render Spritesheets")

        row = box.row()
        row.prop(scene, "sprite_render_progress", slider=True, text=f"Progress: {scene.sprite_render_progress*100:.1f}%")

        box.operator("object.run_sprites_render", text="Start Render", icon='RENDER_ANIMATION')
        box.operator("object.cancel_sprites_render", text="Cancel Render", icon='CANCEL')

classes = [VIEW3D_PT_sprite_renderer_panel]

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

