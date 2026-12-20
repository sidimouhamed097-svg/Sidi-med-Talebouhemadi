"""
Dt Sidi Studio · 3D library · mesh library and placement.

`MeshLib(dir)` imports each PLY once (vertex colours kept in the "Col" attribute) and instances it
per frame with `place`; `clear()` removes the frame's objects but keeps the mesh data cached, so a
chunk of frames re-uses every import.
"""
import os

import bpy


class MeshLib:
    def __init__(self, directory, scene=None):
        self.dir = directory
        self.scene = scene or bpy.context.scene
        self._lib = {}
        self._objs = []
        self._copies = {}

    def has(self, name):
        return name in self._lib or os.path.exists(os.path.join(self.dir, name + ".ply"))

    def mesh(self, name):
        if name in self._lib:
            return self._lib[name]
        bpy.ops.wm.ply_import(filepath=os.path.join(self.dir, name + ".ply"))
        o = bpy.context.selected_objects[0]
        bpy.ops.object.shade_smooth()
        o.data.name = name
        self._lib[name] = o.data
        bpy.data.objects.remove(o)
        return self._lib[name]

    def place(self, name, data, mat, loc=(0, 0, 0), rotz=0.0, mirror=False, scale=1.0, separate=False):
        """instance mesh data with a material. separate=True gives the object its own data copy
        (materials live on the mesh data: an overlay such as a glow shell must not repaint the base)"""
        if isinstance(data, str):
            data = self.mesh(data)
        if separate:
            if data.name not in self._copies:
                self._copies[data.name] = data.copy()
            data = self._copies[data.name]
        o = bpy.data.objects.new(name, data)
        self.scene.collection.objects.link(o)
        o.data.materials.clear()
        o.data.materials.append(mat)
        o.location = loc
        o.rotation_euler = (0, 0, rotz)
        o.scale = (-scale if mirror else scale, scale, scale)
        self._objs.append(o)
        return o

    def clear(self):
        for o in self._objs:
            bpy.data.objects.remove(o)
        self._objs.clear()
