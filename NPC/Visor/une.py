import bpy,sys,glob,os
o,sal=sys.argv[sys.argv.index('--')+1:]
f=sorted(glob.glob(o+'/*/*.jpg')); s=bpy.context.scene; r=s.render
r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps=1280,720,100,30
s.view_settings.view_transform='Standard'; s.sequencer_colorspace_settings.name='sRGB'
e=s.sequence_editor_create(); ini=1
for d in sorted(glob.glob(o+'/*')):
    g=sorted(os.listdir(d)); t=e.strips.new_image(os.path.basename(d),d+'/'+g[0],1,ini)
    for n in g[1:]: t.elements.append(n)
    t.frame_final_duration=len(g); ini+=len(g)
s.frame_start,s.frame_end=1,ini-1
i=r.image_settings
if hasattr(i,'media_type'): i.media_type='VIDEO'
i.file_format='FFMPEG'; r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'; r.ffmpeg.constant_rate_factor='MEDIUM'; r.ffmpeg.gopsize=30
r.use_file_extension=False; r.filepath=sal; r.use_sequencer=True
bpy.ops.render.render(animation=True); print('HECHO',ini-1)
