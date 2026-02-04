import bpy
from bpy.types import (Panel,
                       Operator,
                       PropertyGroup,
                       UIList,
                       PoseBone
                       )
from bpy.props import (StringProperty,
                       BoolProperty,
                       IntProperty,
                       FloatProperty,
                       EnumProperty,
                       PointerProperty,
                       FloatVectorProperty,
                       CollectionProperty
                       )
from bpy.app.handlers import persistent
from . import properties

class FK_Bones_UIList(UIList):
    """List of FK bones."""

    def draw_item(self, context, layout, data, item, icon, active_data,
                  active_propname, index):

        custom_icon = 'BONE_DATA'

        # Make sure your code supports all 3 layout types
        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            layout.label(item.name, item.name, icon = custom_icon)
            layout.prop(item, "active", "")

        elif self.layout_type in {'GRID'}:
            layout.alignment = 'CENTER'
            layout.label("", icon = custom_icon)

class IK_Bones_UIList(UIList):
    """List of IK bones."""

    def draw_item(self, context, layout, data, item, icon, active_data,
                  active_propname, index):

        custom_icon = 'BONE_DATA'

        # Make sure your code supports all 3 layout types
        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            layout.label(item.name, item.name, icon = custom_icon)
            layout.prop(item, "active", "")

        elif self.layout_type in {'GRID'}:
            layout.alignment = 'CENTER'
            layout.label("", icon = custom_icon)

class Influenced_Bones(UIList):
    """List of all bones influenced by found IK constraints."""

    def draw_item(self, context, layout, data, item, icon, active_data,
                  active_propname, index):

        custom_icon = 'BONE_DATA'

        # Make sure your code supports all 3 layout types
        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            layout.label(item.name, item.name, icon = custom_icon)

        elif self.layout_type in {'GRID'}:
            layout.alignment = 'CENTER'
            layout.label("", icon = custom_icon)

class Constraints_UIList(UIList):
    """List of constraints to drive during IK mode."""

    def draw_item(self, context, layout, data, item, icon, active_data,
                  active_propname, index):

        # Make sure your code supports all 3 layout types
        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            layout.label(str(item.bone + " : " + item.name + ""), icon="CONSTRAINT_BONE")
            if item.active == True:                
                layout.prop(item, "active", "", icon="VISIBLE_IPO_ON", icon_only=True, emboss=False)
            else:
                layout.prop(item, "active", "", icon="VISIBLE_IPO_OFF", icon_only=True, emboss=False)

        elif self.layout_type in {'GRID'}:
            layout.alignment = 'CENTER'
            layout.prop(item, "active", "", icon="VISIBLE_IPO_ON")
            layout.label(str(item.bone + " : " + item.name + ""), icon="CONSTRAINT_BONE")
            layout.operator("ik_switch.remove_constraint", icon="X", emboss=False)

class Other_Constraints_UIList(UIList):
    """List of other constraints to drive during IK mode."""

    def draw_item(self, context, layout, data, item, icon, active_data,
                  active_propname, index):

        custom_icon = 'CONSTRAINT_BONE'

        # Make sure your code supports all 3 layout types
        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            layout.label(item.name, icon = custom_icon)
            layout.prop(item, "active", "")

        elif self.layout_type in {'GRID'}:
            layout.alignment = 'CENTER'
            layout.label("", icon = custom_icon)

class ConstraintListPanel(Panel):
    bl_idname = "constraint_list_panel"
    bl_label = "Constraint List"
    bl_space_type = "VIEW_3D"   
    bl_region_type = "TOOLS"    
    bl_category = "IK/FK Snapping"
    bl_context = "posemode"   

    @classmethod
    def poll(self, context):
        if context.object is not None and context.mode == "POSE":
            return True        

    display_properties = None

    def draw(self, context):        
        armature = context.active_object
        armature_list = context.scene.armature_ik_data.armatures
        if armature.name in armature_list:
            armature_ik_properties = armature_list[armature.name]
        else:
            armature_ik_properties = context.scene.empty_armature_properties

        layout = self.layout

        row = layout.row()
        col = row.column(align=False)
        col.template_list("Constraints_UIList", "Constraint_UIList", armature_ik_properties,
                        "ik_constraint_list", armature_ik_properties, "ik_constraint_list_index")  

        col.operator("ik_switch.add_ik_constraints")                
        col.operator("ik_switch.clear")

        col = row.column(align=True)
        col.operator("ik_switch.remove_constraint", icon='ZOOMOUT', text="")
        col.separator()
        col.operator("ik_switch.remove_constraint", icon='TRIA_UP', text="")
        col.operator("ik_switch.remove_constraint", icon='TRIA_DOWN', text="")      

        layout.separator()

        row = layout.row(align=True)
        row.operator("ik_switch.switch_to_ik")
        row.operator("ik_switch.switch_to_fk")

        layout.operator("ik_switch.keyframe_switch")
        layout.prop(context.scene.addon_properties, "keyframe_on_switch")


class Utilities(Panel):
    bl_idname = "utilities"
    bl_label = "Utilities"
    bl_space_type = "VIEW_3D"   
    bl_region_type = "TOOLS"    
    bl_category = "IK/FK Snapping"
    bl_context = "posemode"   

    @classmethod
    def poll(self, context):
        if context.object is not None and context.mode == "POSE":
            return True        

    display_properties = None

    def draw(self, context):
        layout = self.layout
        layout.operator("ik_switch.subdivide_fcurve")
