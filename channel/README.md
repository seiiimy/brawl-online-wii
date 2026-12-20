# Brawl Online opening

The Wii launcher links banner.u8 into boot.dol. The opening plays for 3.2 seconds and can be skipped with a controller button. The signed updater and Companion deliver the same executable. There is no separate video to copy. The animation is silent. This directory does not install a System Menu title. icon.u8 is matching artwork for a future channel.

To reproduce the textures, use Python 3.12, Pillow, OpenCV and NumPy. Set BO_FONTS to the PC launcher's extracted theme/fonts directory containing titleFont.ttf and menuFont.ttf, and BO_ORB to the Brawl Online icon PNG. Run python make.py from this directory. It retains the supplied layout templates from the checked-in archives and writes the rebuilt archives, previews and optional video (add the video argument and install ffmpeg) to native/. Compare both archive hashes before replacing the checked-in copies. Run python check.py after any change. The renderer reads the tiled color and alpha textures at fixed offsets. Updating an archive requires checking console/opening.h as well.

The renderer uses a separate framebuffer during animation, handles widescreen and standard aspect ratios, and releases the extra framebuffer before mounting the drive. The full banner preview is a design reference. The launcher renders its own short version directly into the Wii framebuffer.
