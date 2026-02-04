import bpy
from bpy.props import (StringProperty,
                       BoolProperty,
                       IntProperty,
                       FloatProperty,
                       EnumProperty,
                       PointerProperty,
                       FloatVectorProperty,
                       CollectionProperty
                       )
from bpy.types import (Panel,
                       Operator,
                       PropertyGroup,
                       UIList,
                       PoseBone
                       )
from mathutils import Matrix
import numpy
from . import properties
from . import fcurve_subdivision


def Flatten(mat):
    """Required to store matrices as properties"""
    dim = len(mat)
    return [mat[j][i] for i in range(dim) 
                      for j in range(dim)]


def IsIKBone(pose_bone):
    """Returns whether the bone has an IK constraint on it"""
    for bone_constraint in pose_bone.constraints:
        if bone_constraint.type == "IK":
            return True
    return False


def GetConstraints(context, armature_ik_properties):
    pose_bones = bpy.context.active_object.pose.bones

    print("Getting cosntraints")

    for bone_index in range(len(pose_bones)):       
        for bone_constraint in pose_bones[bone_index].constraints:

            print(bone_constraint.name)

            ik_constraint_properties = armature_ik_properties.ik_constraint_list.add()
            ik_constraint_properties.name = bone_constraint.name
            ik_constraint_properties.bone = pose_bones[bone_index].name            

            if bone_constraint.type == "IK":            
                ik_constraint_properties.target = bone_constraint.target.name
                GetInfluencedBones(pose_bones[bone_index], bone_constraint, ik_constraint_properties, armature_ik_properties)
            else:
                influenced_bone = ik_constraint_properties.influenced_bones.add()
                influenced_bone.name = pose_bones[bone_index].name                
                influenced_bone = pose_bones[bone_index]


def GetInfluencedBones(root_bone, ik_constraint, ik_constraint_properties, armature_ik_properties):
    influenced_bones = ik_constraint_properties.influenced_bones
    
    # Handle root bone
    influenced_bone = influenced_bones.add()        
    influenced_bone.name = root_bone.name

    if ik_constraint.chain_count == 0:     
        for child_bone in root_bone.parent_recursive:
            if influenced_bones.get(child_bone.name, False) == False:
                influenced_bone = influenced_bones.add()
                influenced_bone.name = child_bone.name
    else:
        traversed_count = 0
        for child_bone in root_bone.parent_recursive:
            if traversed_count >= ik_constraint.chain_count:                    
                break
            influenced_bone = influenced_bones.add()
            influenced_bone.name = child_bone.name


class AddIKConstraints(Operator):
    bl_idname = "ik_switch.add_ik_constraints"
    bl_label = "Get Constraints"

    def execute(self, context):
        armature = context.active_object
        armature_list = context.scene.armature_ik_data.armatures
        if armature.name in armature_list:
            armature_ik_properties = armature_list[armature.name]
            ClearLists(armature_ik_properties)
        else:
            armature_ik_properties = armature_list.add()
            armature_ik_properties.name = armature.name

        GetConstraints(context, armature_ik_properties)

        return {'FINISHED'}


class Clear(Operator):
    bl_idname = "ik_switch.clear"
    bl_label = "Clear"

    def execute(self, context):
        armature = context.active_object
        armature_list = context.scene.armature_ik_data.armatures
        if armature.name in armature_list:
            armature_ik_properties = armature_list[armature.name]
            ClearLists(armature_ik_properties)
        
        return {'FINISHED'}


def ClearLists(armature_ik_properties):
    armature_ik_properties.ik_constraint_list.clear()
    bpy.context.scene.update()


def GetAllInfluencedBones(ik_constraint_list):
    all_influenced_bones = []
    for ik_constraint in ik_constraint_list:
        for bone in ik_constraint.influenced_bones:
            all_influenced_bones.append(bone)
    return all_influenced_bones


class SwitchToFK(Operator):
    bl_idname = "ik_switch.switch_to_fk"
    bl_label = "FK"

    def execute(self, context):
        armature = context.active_object
        armature_list = context.scene.armature_ik_data.armatures
        if armature.name in armature_list:
            armature_ik_properties = armature_list[armature.name]
        else:
            armature_ik_properties = context.scene.empty_armature_properties

        matrix_list = armature_ik_properties.matrix_list
        ik_constraint_list = armature_ik_properties.ik_constraint_list
        influenced_bones = GetAllInfluencedBones(ik_constraint_list)
        matrix_list.clear()
        target_influence = 0.0

        for i in range(0, len(influenced_bones), 1):
            bone = armature.pose.bones[influenced_bones[i].name]
            listItem = matrix_list.add()
            listItem.matrix = Flatten(bone.matrix)

        for constraint_property in ik_constraint_list:
            constraint = armature.pose.bones[constraint_property.bone].constraints[constraint_property.name]
            constraint.influence = target_influence

        for i in range(0, len(influenced_bones), 1):
            bone = armature.pose.bones[influenced_bones[i].name]
            bone.matrix = matrix_list[i].matrix 

        bpy.context.scene.update()

        addon_properties = context.scene.addon_properties
        if addon_properties.keyframe_on_switch == True:
            bpy.ops.ik_switch.keyframe_switch()

        return {'FINISHED'}


class SwitchToIK(Operator):
    bl_idname = "ik_switch.switch_to_ik"
    bl_label = "IK"

    def execute(self, context):
        armature = context.active_object
        armature_list = context.scene.armature_ik_data.armatures
        if armature.name in armature_list:
            armature_ik_properties = armature_list[armature.name]
        else:
            armature_ik_properties = context.scene.empty_armature_properties

        matrix_list = armature_ik_properties.matrix_list
        ik_constraint_list = armature_ik_properties.ik_constraint_list
        influenced_bones = GetAllInfluencedBones(ik_constraint_list)
        matrix_list.clear()

        target_influence = 1.0

        for i in range(0, len(influenced_bones), 1):
            bone = armature.pose.bones[influenced_bones[i].name]
            listItem = matrix_list.add()
            listItem.matrix = Flatten(bone.matrix)

        for constraint_property in ik_constraint_list:
            constraint = armature.pose.bones[constraint_property.bone].constraints[constraint_property.name]

            constraint.influence = target_influence

        for i in range(0, len(influenced_bones), 1):
            bone = armature.pose.bones[influenced_bones[i].name]
            bone.matrix = matrix_list[i].matrix  

        addon_properties = context.scene.addon_properties
        if addon_properties.keyframe_on_switch == True:
            bpy.ops.ik_switch.keyframe_switch()

        bpy.context.scene.update()

        return {'FINISHED'}


def GetCurrentAramtureProperties():
    armature = bpy.context.active_object
    armature_list = bpy.context.scene.armature_ik_data.armatures
    if armature.name in armature_list:
        armature_ik_properties = armature_list[armature.name]
    else:
        return None
    return armature_ik_properties
    

class KeyframeSwitch(Operator):
    """Keyframe the current state of the switch"""

    bl_idname = "ik_switch.keyframe_switch"
    bl_label = "Keyframe"
    
    def execute(self, context):
        print("Keyframe")

        armature_ik_properties = GetCurrentAramtureProperties()
        if armature_ik_properties == None:
            return {'FINISHED'}

        ik_constraint_list = armature_ik_properties.ik_constraint_list

        armature = context.active_object

        for constraint_property in ik_constraint_list:
            print("Active: " + str(context.active_object))

            ik_bone = context.active_object.pose.bones[constraint_property.bone]

            armature.keyframe_insert(data_path='pose.bones["' + ik_bone.name + '"].constraints["' + constraint_property.name + '"].influence',
                                frame=context.scene.frame_current,
                                group="IK Settings")
            
            for fcurve in armature.animation_data.action.fcurves:
                if fcurve.group.name == "IK Settings":
                    for keyframe_point in fcurve.keyframe_points:
                        keyframe_point.interpolation = "CONSTANT"

        bpy.context.scene.update()

        return {'FINISHED'}


def DrawPopup(self, context):
    self.layout.label(context.scene.addon_properties.message)

class SmoothInsertKeyframe(Operator):
    bl_idname = "ik_switch.subdivide_fcurve"
    bl_label = "Smooth Insert Keyframe"

    def execute(self, context):
        fcurves = context.object.animation_data.action.fcurves
        for i in range(len(fcurves)):
            if fcurves[i].select == True:
                fcurve = fcurves[i]
                selected_frame = context.scene.frame_current
                
                for keyframe in fcurve.keyframe_points:
                    if keyframe.co[0] > selected_frame:
                        fcurve_subdivision.subdivide_fcurve(fcurves[i], context.scene.frame_current)
                        return { "FINISHED" }
                
                context.scene.addon_properties.message = "Can only insert between two keyframes"
                context.window_manager.popup_menu(DrawPopup, title="Info", icon='INFO')
                return {"FINISHED"}

        context.scene.addon_properties.message = "Must select an F-Curve in the Graph Editor"
        context.window_manager.popup_menu(DrawPopup, title="Info", icon='INFO')

        return { "FINISHED" }
