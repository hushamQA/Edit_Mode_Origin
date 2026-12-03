# SPDX-License-Identifier: GPL-3.0-or-later
# قائمة باي لنقل مركز الجسم من داخل وضع التحرير — Origin pie for Edit Mode.
# الأمر يخرج إلى وضع الجسم، ويستدعي أمر Blender نفسه، ثم يعود إلى التحرير.

import logging

import bpy

log = logging.getLogger(__name__)

# مفتاح القائمة: Shift+Alt+O، فارغ في وضع التحرير في Blender 5.2 — Pie shortcut, free in Edit Mode.
PIE_KEY = {"type": 'O', "value": 'PRESS', "shift": True, "alt": True}
# خرائط المفاتيح لأوضاع التحرير فقط — Edit-mode keymaps only.
EDIT_KEYMAPS = ("Mesh", "Curve", "Armature", "Lattice")
# قوائم الزر الأيمن لنفس أوضاع التحرير — Right-click menus of the same edit modes.
CONTEXT_MENUS = (
    "VIEW3D_MT_edit_mesh_context_menu",
    "VIEW3D_MT_edit_curve_context_menu",
    "VIEW3D_MT_armature_context_menu",
    "VIEW3D_MT_edit_lattice_context_menu",
)

TARGETS = (
    ('CURSOR', "Origin to 3D Cursor", "Move the origin to the 3D cursor", 'PIVOT_CURSOR', 0),
    ('SELECTED', "Origin to Selected", "Move the origin to the selection; the 3D cursor stays", 'RESTRICT_SELECT_OFF', 1),
    ('GEOMETRY', "Origin to Geometry", "Move the origin to the center of the geometry", 'OBJECT_ORIGIN', 2),
)


def in_edit_mode(context):
    return context.mode.startswith('EDIT') and bool(context.objects_in_mode)


class ORIGIN_TO_CURSOR_EDIT_OT_set(bpy.types.Operator):
    """Move the origin of the objects being edited; the geometry stays in place"""

    bl_idname = "origin_to_cursor_edit.set"
    bl_label = "Set Origin (Edit Mode)"
    bl_options = {'REGISTER', 'UNDO'}

    target: bpy.props.EnumProperty(name="Target", items=TARGETS, default='CURSOR')

    @classmethod
    def poll(cls, context):
        return in_edit_mode(context)

    @classmethod
    def description(cls, context, properties):
        return next(t[2] for t in TARGETS if t[0] == properties.target)

    def execute(self, context):
        cursor = context.scene.cursor
        saved = cursor.location.copy()
        if self.target == 'SELECTED':
            # المؤشر إلى المحدد مؤقتاً، ويُعاد بعدها — Cursor to selection, restored afterwards.
            snap = bpy.ops.view3d.snap_cursor_to_selected
            if not snap.poll():
                self.report({'ERROR'}, "Origin to Selected needs the 3D Viewport")
                return {'CANCELLED'}
            if 'FINISHED' not in snap():
                self.report({'WARNING'}, "Nothing selected")
                return {'CANCELLED'}
        origin_type = 'ORIGIN_GEOMETRY' if self.target == 'GEOMETRY' else 'ORIGIN_CURSOR'
        try:
            self.set_origin(context, origin_type)
        except RuntimeError as exc:
            log.exception("origin_set failed")
            self.report({'ERROR'}, f"Origin not changed: {exc}")
            return {'CANCELLED'}
        finally:
            cursor.location = saved
        return {'FINISHED'}

    @staticmethod
    def set_origin(context, origin_type):
        # الأجسام التي في وضع التحرير فقط، لا كل المحدد — Only the edited objects.
        edited = list(context.objects_in_mode)
        active = context.view_layer.objects.active
        try:
            bpy.ops.object.mode_set(mode='OBJECT')
            with context.temp_override(
                selected_editable_objects=edited,
                selected_objects=edited,
                active_object=active,
                object=active,
            ):
                bpy.ops.object.origin_set(type=origin_type, center='MEDIAN')
        finally:
            # العودة إلى التحرير دائماً، حتى عند الفشل — Always return to Edit Mode.
            if context.mode == 'OBJECT':
                bpy.ops.object.mode_set(mode='EDIT')


class ORIGIN_TO_CURSOR_EDIT_MT_pie(bpy.types.Menu):
    bl_idname = "ORIGIN_TO_CURSOR_EDIT_MT_pie"
    bl_label = "Origin"

    @classmethod
    def poll(cls, context):
        return in_edit_mode(context)

    def draw(self, context):
        # الترتيب: يسار، يمين، أسفل — Slots: West, East, South.
        draw_targets(self.layout.menu_pie())


class ORIGIN_TO_CURSOR_EDIT_MT_menu(bpy.types.Menu):
    bl_idname = "ORIGIN_TO_CURSOR_EDIT_MT_menu"
    bl_label = "Set Origin"

    def draw(self, context):
        draw_targets(self.layout)


def draw_targets(layout):
    # جدول واحد للباي والقائمة: نفس الترتيب والأسماء — One table for pie and menu.
    for ident, label, _desc, icon, _num in TARGETS:
        op = layout.operator(ORIGIN_TO_CURSOR_EDIT_OT_set.bl_idname, text=label, icon=icon)
        op.target = ident


def draw_context_menu(self, context):
    # سطر واحد في قائمة الزر الأيمن يفتح القائمة الفرعية — One submenu entry.
    self.layout.separator()
    self.layout.menu(ORIGIN_TO_CURSOR_EDIT_MT_menu.bl_idname, icon='OBJECT_ORIGIN')


CLASSES = (ORIGIN_TO_CURSOR_EDIT_OT_set, ORIGIN_TO_CURSOR_EDIT_MT_pie, ORIGIN_TO_CURSOR_EDIT_MT_menu)
_keymaps = []


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    for name in CONTEXT_MENUS:
        getattr(bpy.types, name).append(draw_context_menu)
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is None:  # وضع الخلفية بلا نافذة — Background mode.
        return
    for name in EDIT_KEYMAPS:
        km = kc.keymaps.new(name=name, space_type='EMPTY')
        kmi = km.keymap_items.new("wm.call_menu_pie", **PIE_KEY)
        kmi.properties.name = ORIGIN_TO_CURSOR_EDIT_MT_pie.bl_idname
        _keymaps.append((km, kmi))


def unregister():
    for km, kmi in _keymaps:
        km.keymap_items.remove(kmi)
    _keymaps.clear()
    for name in reversed(CONTEXT_MENUS):
        getattr(bpy.types, name).remove(draw_context_menu)
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
