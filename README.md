# Origin to 3D Cursor (Edit Mode)

A Blender add-on that moves an object's origin **without leaving Edit Mode**.
The geometry stays in place; shape keys and child objects stay in place too.

إضافة لبلندر تنقل مركز الجسم **دون الخروج من وضع التحرير**. يبقى الشكل في مكانه، ومعه مفاتيح الشكل والأجسام الأبناء.

## Commands

| Command | What it does |
| --- | --- |
| Origin to 3D Cursor | Moves the origin to the 3D cursor |
| Origin to Selected | Moves the origin to the selection; the 3D cursor does not move |
| Origin to Geometry | Moves the origin to the center of the geometry |

## Where to find them (Edit Mode)

- **Shift+Alt+O**: pie menu (right: 3D Cursor, left: Geometry, bottom: Selected).
- **Right-click** → **Set Origin**: the same three commands.

Works in Mesh, Curve, Armature and Lattice Edit Mode. Shift+S (cursor snapping) is not changed.
To use another shortcut: Preferences → Keymap, search `call_menu_pie`.

## Install

1. Download `origin_to_cursor_edit-<version>.zip` from [Releases](../../releases).
2. Drag it into the Blender window (or Preferences → Get Extensions → Install from Disk).
3. Make sure **Origin Pie (Edit Mode)** is enabled in Preferences → Add-ons.

Requires Blender 4.2 or newer. Tested on Blender 5.2.2 LTS.

## How it works

The command remembers the objects in Edit Mode, switches to Object Mode, runs Blender's own
**Set Origin** on those objects only, then returns to Edit Mode. Other selected objects are not touched.

## Known issue

Blender has an open report where undo (Ctrl+Z) right after an origin change made in Edit Mode
moves the geometry ([#93122](https://developer.blender.org/T93122)). If it happens, switch to
Object Mode and press Ctrl+Z again.

## Build

```
blender --command extension build --source-dir . --output-dir .
```

## License

GPL-3.0-or-later
