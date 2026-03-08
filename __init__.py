# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTIBILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
# General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.

bl_info = {
    "name": "2D Sprite Renderer",
    "author": "Big Pig Games",
    "blender": (5, 0, 0),
    "version": (0, 0, 1),
    "location": "View 3D > Sidebar",
    "description": "Takes blender models and renders them from 8 different cameras to create spritesheets out of animations.",
    "warning": "this shit WILL crash blender lol",
    "category": "Generic",
    "doc_url" : "github.com/Big-Pig-Games/sprite-renderer",
}

from . import operators
from . import ui
from . import package_installer

def register():
    operators.register()
    ui.register()
    package_installer.register()

def unregister():
    ui.unregister()
    operators.unregister()
    package_installer.unregister()

if __name__ == "__main__":
    register()