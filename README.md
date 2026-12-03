# Edit Mode Origin

A Blender add-on that sets an object's origin **without leaving Edit Mode**, to one of three targets:
the **3D cursor**, the **selection**, or the **center of the geometry**.
The geometry stays in place; shape keys and child objects stay in place too.

إضافة لبلندر تنقل مركز الجسم **دون الخروج من وضع التحرير** إلى أحد ثلاثة أهداف: **المؤشر الثلاثي**، أو **العناصر المحددة**، أو **وسط الشكل**. يبقى الشكل في مكانه، ومعه مفاتيح الشكل والأجسام الأبناء.

## Commands

| Command | What it does |
| --- | --- |
| Origin to 3D Cursor | Moves the origin to the 3D cursor |
| Origin to Selected | Moves the origin to the selection; the 3D cursor does not move |
| Origin to Geometry | Moves the origin to the center of the geometry |

## Where to find them (Edit Mode)

- **Shift+Alt+O**: pie menu (right: 3D Cursor, left: Geometry, bottom: Selected).
- **Right-click** → **Set Origin**: the same three commands.

![Right-click menu in Edit Mode: Set Origin submenu with Origin to 3D Cursor, Origin to Selected and Origin to Geometry](docs/right_click_menu.png)

*Right-click in Edit Mode → Set Origin. — الزر الأيمن في وضع التحرير ← Set Origin.*

Works in Mesh, Curve, Armature and Lattice Edit Mode. Shift+S (cursor snapping) is not changed.
To use another shortcut: Preferences → Keymap, search `call_menu_pie`.

## Install

1. Download `edit_mode_origin-<version>.zip` from [Releases](../../releases).
2. Drag it into the Blender window (or Preferences → Get Extensions → Install from Disk).
3. Make sure **Edit Mode Origin** is enabled in Preferences → Add-ons.

Upgrading from 1.x (named *Origin Pie (Edit Mode)*): uninstall it first, then install 2.0.
Both use the same shortcut and menu, so keeping both shows every command twice.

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
