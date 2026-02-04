bl_info = {
    "name": "IKSnap",
    "description": "Generic IK/FK snapping",
    "author": "Macklehatton",
    "version": (0, 1),
    "blender": (2, 79),
    "location": "3D View > Tools > IK/FK",
    "category": "Animation"
}

if "bpy" in locals():
    import importlib
    if 'properties' in locals():
        importlib.reload(properties)
    if 'operators' in locals():
        importlib.reload(operators)
    if 'ui' in locals():
        importlib.reload(ui)    
    if 'iksnap' in locals():
        importlib.reload(iksnap)
    if 'fcurve_subdivision' in locals():
        importlib.reload(fcurve_subdivision)

import bpy
from bpy.props import *
from bpy_extras.io_utils import ExportHelper, ImportHelper
from . import properties, operators, ui, iksnap, fcurve_subdivision
from . properties import ArmatureIKData

class Dummy():
    dummy_string = "dumb"    

def register():
    bpy.utils.register_module(__name__)    
    bpy.types.Scene.armature_ik_data =  bpy.props.PointerProperty(type = properties.ArmatureIKData)
    bpy.types.Scene.empty_armature_properties =  bpy.props.PointerProperty(type = properties.ArmatureIKProperties)
    bpy.types.Scene.empty_constraint_property_group =  bpy.props.PointerProperty(type = properties.IKConstraintPropertyGroup)
    bpy.types.Scene.addon_properties = bpy.props.PointerProperty(type = properties.AddonProperties)
    # bpy.types.PoseBone.ik_settings = bpy.props.PointerProperty(
    #     type=properties.IKBoneProperties, 
    #     name="IKBoneProperties")

def unregister():
    bpy.utils.unregister_module(__name__)
    del bpy.types.Scene.armature_ik_data
    del bpy.types.Scene.empty_armature_properties
    del bpy.types.Scene.empty_constraint_property_group
    #del bpy.types.Bone.ik_settings
