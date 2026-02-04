import bpy
from bpy.types import Operator                       
                       

class RemoveConstraint(Operator):
    bl_idname = "ik_switch.remove_constraint"
    bl_label = "Remove"

    def execute(self, context):
        armature_list = context.scene.armature_ik_data.armatures
        armature = context.active_object
        if armature.name in armature_list:
            armature_ik_properties = armature_list[armature.name]
            ik_constraint_list = armature_ik_properties.ik_constraint_list
            selected_index = armature_ik_properties.ik_constraint_list_index            
            ik_constraint_list.remove(selected_index)
        
        print("Remove")
        return {'FINISHED'}