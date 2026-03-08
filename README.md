# sprite-renderer
Takes blender models and renders them from 8 different cameras to create spritesheets out of animations.

## installation
*In Blender:* Edit > Preferences > Add-ons > Install from Disk > select sprite-renderer ZIP file > Install Add-on

## usage
**Select Armature:** Use the drop-down menu or the eyedropper to select the armature of the 3d model you want to render spritesheets for.

**Animations:** Select *Find Armature Animations*, then select all of the animations you want to render spritesheets for.

**Cameras:** *Delete Existing Cameras* in the scene, if there are any. Select either 4- or 8-directional cameras for your render. Adjust *Global Ortho Scale* if necessary. Always *Set Orthographic Scale* regardless of if you adjusted *Global Ortho Scale*.

**Render Settings:** If necessary, set *Resolution*, *Framerate*, and *Aspect Ratio*. NOTE: The size of the final spritesheet PNG is determined by *Resolution*. Spritesheet_png = (Width(px) x total frames in animation) x (Height(px) x number of cameras)

**Output Settings:** Write down the *Name* of your model, then select what *Folder* to output the final spritesheets in.

**Render Spritesheets:** After everything else has been set, select *Start Render* to begin rendering the spritesheets. *Cancel Render* will instantly end spritesheet rendering execution. Once *Progress* reaches 100%, your completed spritesheets will be available in your selected folder :-)

## support
 @Jack Pork in the Big Pig server if you run into any bugs or have any suggestions for improving the addon
