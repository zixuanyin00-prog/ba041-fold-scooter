"""Build a portable four-strip Blender VSE edit from the numbered frames and the final WAV.
Usage from project root: blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P 05_edit/make_edit.py -- ../copy/05_edit/BA041_Edit.blend
The target must be in the 05_edit directory alongside 04_render and 06_audio.
"""
import sys
from pathlib import Path
import bpy as B

SHOTS = [('01_Fold',1,120,'Fold'),('02_Rise',121,240,'Rise'),
         ('03_Lock',241,288,'Interlock'),('04_Run',289,432,'Departure')]

def make_edit(dest):
    assert dest.parent.name=='05_edit' and dest.suffix=='.blend'
    if dest.exists(): raise FileExistsError('Choose a new edit filename.')
    root=dest.parent.parent
    wave=root/'06_audio/BA041_foley.wav'
    assert wave.is_file()
    for name,start,stop,_ in SHOTS:
        for i in range(start,stop+1):
            assert (root/'04_render'/name/('BA041_%04d.png'%i)).is_file(),i
    dest.parent.mkdir(parents=True,exist_ok=True)
    B.ops.wm.read_factory_settings(use_empty=True,app_template='Video_Editing')
    B.context.preferences.filepaths.save_version=0
    sc=B.context.scene
    sc.name='BA-041 | Fold and release'
    sc.frame_start=1;sc.frame_end=432
    sc.view_settings.view_transform='Standard'
    sc.view_settings.look='None'
    sc.view_settings.exposure=0;sc.view_settings.gamma=1
    sc.sequencer_colorspace_settings.name='sRGB'
    sc.sync_mode='AUDIO_SYNC'
    r=sc.render
    r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
    r.pixel_aspect_x=1;r.pixel_aspect_y=1;r.fps=24;r.fps_base=1.0
    r.use_sequencer=True
    r.use_stamp_filename=False;r.use_stamp_date=False;r.use_stamp_render_time=False
    r.image_settings.media_type='VIDEO'
    r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
    r.ffmpeg.constant_rate_factor='HIGH'
    r.ffmpeg.gopsize=48
    r.ffmpeg.audio_codec='AAC';r.ffmpeg.audio_bitrate=256;r.ffmpeg.audio_mixrate=48000
    r.ffmpeg.audio_channels='STEREO'
    r.filepath='//../07_output/BA041_Alternate'
    r.use_file_extension=True
    r.dither_intensity=0.
    # Establish the relative path base before constructing strip datablocks.
    B.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False,compress=False)
    ed=sc.sequence_editor_create()
    for index,(name,start,stop,label) in enumerate(SHOTS):
        directory='//../04_render/'+name+'/'
        strip=ed.strips.new_image(name,directory+('BA041_%04d.png'%start),2,start)
        strip.directory=directory
        for i in range(start+1,stop+1): strip.elements.append('BA041_%04d.png'%i)
        strip.duration=stop-start+1
        strip.colorspace_settings.name='sRGB'
        strip.color_tag=['COLOR_02','COLOR_04','COLOR_01','COLOR_05'][index]
        strip.blend_type='REPLACE'
        sc.timeline_markers.new(label,frame=start)
        assert len(strip.elements)==stop-start+1
        print(strip.name,strip.left_handle,strip.right_handle-1,len(strip.elements))
    sound='//../06_audio/BA041_foley.wav'
    audio=ed.strips.new_sound('BA041 | original mechanical mix',sound,1,1)
    audio.sound.filepath=sound
    audio.show_waveform=True
    audio.volume=1.0
    audio.duration=432
    assert audio.right_handle==433
    for t,f in [('Latch clears',46),('Folded',117),('Lift',165),('Upright',237),('Seated',277),('Green',280),('Clear',421)]:
        sc.timeline_markers.new(t,frame=f)
    sc.frame_set(1)
    for st in ed.strips:st.select=False
    if len(ed.channels)>2:
        ed.channels[1].name='Stereo 48 kHz'
        ed.channels[2].name='Picture 24 fps'
    text=B.data.texts.new('READ ME | BA-041')
    text.write('BA-041 / Editable cut. 24 fps, 432 frames, 4 image sequences plus one original 48 kHz stereo mix.\nThe image sequences already carry the AgX display transform. Keep the timeline on Standard.\nThe optional movie export goes to 07_output/BA041_Alternate. For the delivered encode use assemble.py.\n')
    B.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False,compress=False)
    print('VSE saved. 4 picture strips, 1 audio strip, frames 1-432.')

if __name__=='__main__':
    make_edit(Path(sys.argv[sys.argv.index('--')+1]).resolve())
