"""Contraste en Cycles del GLB final, con el reposo del taller."""
import runpy,sys,math,os
entorno=runpy.run_path('herramientas/muestra.py')
bpy=entorno['bpy']
nombre=sys.argv[sys.argv.index('--persona')+1]
destino=os.path.abspath('Registro/remate/'+nombre+'-')
def oculta(nombre):
    o=bpy.data.objects.get(nombre)
    if o:
        for p in [o,*o.children_recursive]:p.hide_render=True
oculta('escudo')
for vista,g in [('nuca',168),('cuello',36),('sin-casco',-52)]:
    if vista=='sin-casco':
        oculta('casco')
        oculta('visera')
        for claves in bpy.data.shape_keys:
            if 'corr_casco' in claves.key_blocks:claves.key_blocks['corr_casco'].value=0
        bpy.context.view_layer.update()
    a=math.radians(g)
    entorno['foto'](entorno['s'],destino+'Blender-'+vista+'.png',(0,-.039,entorno['h']-.143),(math.sin(a),-math.cos(a),.04),.462,95,840,840)
