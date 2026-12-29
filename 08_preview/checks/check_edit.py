"""Re-open an edit after relocation. Run in Blender 5.2 LTS with -- <output-directory>."""
from pathlib import Path
import bpy as B
import sys,io,contextlib
SHOTS=[('01_Fold',1,120),('02_Rise',121,240),('03_Lock',241,288),('04_Run',289,432)]
def inspect(dest):
    dest.mkdir(exist_ok=True,parents=True)
    assert len(B.data.scenes)==1
    scene=B.context.scene
    r=scene.render
    assert r.use_sequencer and r.fps==24 and r.fps_base==1.
    assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(1920,1080,100)
    assert (scene.frame_start,scene.frame_end)==(1,432)
    assert scene.view_settings.view_transform=='Standard'
    assert r.image_settings.media_type=='VIDEO' and r.ffmpeg.codec=='H264'
    assert r.ffmpeg.audio_codec=='AAC' and r.ffmpeg.audio_mixrate==48000
    assert r.filepath.replace(chr(92),'/')=='//../07_output/BA041_Alternate'
    files=B.utils.blend_paths(absolute=False,packed=False,local=False)
    expected=Path(B.data.filepath).resolve().parents[1]
    actual=set()
    for media in files:
        assert media.startswith('//'), 'Non-relative path'
        file=Path(B.path.abspath(media)).resolve()
        assert file.is_relative_to(expected) and file.is_file(),file.name
        actual.add(file)
    assert len(actual)==433,len(actual)
    strips=scene.sequence_editor.strips
    assert len(strips)==5
    print('Blender',B.app.version_string,'/ VSE / 1920x1080 / 24 fps / f1-f432')
    print('All 433 distinct media files resolve via relative paths within the moved folder.')
    for name,start,stop in SHOTS:
        track=strips[name]
        assert track.type=='IMAGE' and not track.mute and track.channel==2
        assert track.directory.replace(chr(92),'/')=='//../04_render/'+name+'/'
        assert (track.left_handle,track.right_handle)==(start,stop+1)
        assert track.duration==stop-start+1 and track.content_duration==track.duration
        assert not track.use_reverse_frames and track.blend_type=='REPLACE'
        assert [t.filename for t in track.elements]==['BA041_%04d.png'%f for f in range(start,stop+1)]
        print(name,'frames',start,stop,'elements',len(track.elements),'colorspace',track.colorspace_settings.name)
    audio=next(x for x in strips if x.type=='SOUND')
    assert not audio.mute and (audio.channel,audio.left_handle,audio.right_handle)==(1,1,433)
    assert audio.sound.filepath.replace(chr(92),'/')=='//../06_audio/BA041_foley.wav'
    assert audio.content_duration==432 and abs(audio.volume-1.)<1e-6
    print('Stereo mix: 432 frames, gain 1.0, unmuted. H264 / AAC export preset.')
    r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB';r.image_settings.color_depth='16'
    r.use_stamp_filename=False;r.use_stamp_date=False
    for f in (1,60,120,121,180,240,241,264,288,289,360,432):
        scene.frame_set(f)
        r.filepath=str((dest/('VSE_%04d.png'%f)).resolve())
        status=B.ops.render.render(write_still=True,scene=scene.name)
        assert 'FINISHED' in status and Path(r.filepath).is_file()
        print('Decoded timeline frame',f)
    print('PASS: edit opened, metadata checked and 12 frames decoded.')
if __name__=='__main__':
    output=Path(sys.argv[sys.argv.index('--')+1])
    buf=io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):inspect(output)
    finally:print(buf.getvalue(),end='')
    (output/'timeline.txt').write_bytes(buf.getvalue().encode('utf8'))
