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
from bpy.types import PropertyGroup


class MatrixPropertyGroup(PropertyGroup):
    matrix = FloatVectorProperty(
        name = "Matrix",
        size = 16,
        subtype = "MATRIX")


class BonePropertyGroup(PropertyGroup):
    name = StringProperty()
    index = IntProperty()


class IKConstraintPropertyGroup(PropertyGroup):
    name = StringProperty()
    bone = StringProperty()
    
    target = StringProperty()
    target_offest_matrix = FloatVectorProperty(
        name = "Target Matrix",
        size = 16,
        subtype = "MATRIX")

    influenced_bones = CollectionProperty(type = BonePropertyGroup)
    influenced_bones_index = IntProperty()

    active = BoolProperty(
        name = "Active",
        description = "Enable driving of this constraint",
        default = True
    )

    removal_flag = BoolProperty(
        name="Remove",
        description="Remove item from list",
        default=False
    )    


class IKConstraintTargetsPropertyGroup(PropertyGroup):
    name = StringProperty()
    bone = StringProperty()


class NonIKConstraintPropertyGroup(PropertyGroup):
    name = StringProperty()
    bone = StringProperty()
    active = BoolProperty(
        name = "Active",
        description = "Enable driving of this constraint",
        default = True
    )


class IKBoneProperties(bpy.types.PropertyGroup):
    ik_enabled = bpy.props.BoolProperty(name="IK Enabled", default=False)

class ArmatureIKProperties(PropertyGroup):
    ik_constraint_list = CollectionProperty(type = IKConstraintPropertyGroup) 
    ik_constraint_list_index = IntProperty(name = "IK Constraint List Index", default = 0)

    ik_constraint_targets = CollectionProperty(type = IKConstraintTargetsPropertyGroup)
    ik_constraint_target_index = IntProperty(name = "IK Constraint Target List Index", default = 0)

    #other_constraints = CollectionProperty(type = NonIKConstraintPropertyGroup) 
    #other_constraints_list_index = IntProperty(name = "Other Constraint List Index", default = 0)

    ik_enabled = BoolProperty()

    # mode_items = (('IK','IK',''),('FK','FK',''))

    # mode = EnumProperty(
    #     name="Mode",
    #     description="IK or FK",
    #     items=mode_items,
    # )

    matrix_list = CollectionProperty(type = MatrixPropertyGroup)


class ArmatureIKData(PropertyGroup):
    armatures = CollectionProperty(type = ArmatureIKProperties)


class AddonProperties(PropertyGroup):
    keyframe_on_switch = BoolProperty(
        name="Keyframe On Switch",
        description="Insert a keyframe when the switch is flipped",
        default = True)    
    message = StringProperty(name="Message",default="")
