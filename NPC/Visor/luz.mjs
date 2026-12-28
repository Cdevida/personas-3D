import * as T from 'three'
const V=T.Vector3
const direccion=new V(.93,.35,.28).normalize()
const humedad={value:0}
const reflejo=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType})
const virtual=new T.PerspectiveCamera(),matriz={value:new T.Matrix4()},pavimento=[]
export function superficie(o){
  const m=o.material
  if(m.map)m.map.anisotropy=4
  if(m.name==='Follaje'||m.name==='Hoja'){
    m.alphaToCoverage=true;m.alphaTest=.42
    m.onBeforeCompile=s=>{
      s.uniforms.sol={value:direccion}
      s.fragmentShader='uniform vec3 sol;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
        vec3 l=mat3(viewMatrix)*sol;
        float traves=max(0.,-dot(l,normal));
        outgoingLight+=diffuseColor.rgb*vec3(1.05,.91,.38)*traves*(.26+max(0.,-dot(l,normalize(vViewPosition))));
        #include <opaque_fragment>`)
    }
  }
  if(!['Baldosa','Asfalto','Paso','Piedra'].includes(m.name))return
  pavimento.push(o)
  m.onBeforeCompile=s=>{
    s.uniforms.humedad=humedad
    s.uniforms.espejo={value:reflejo.texture}
    s.uniforms.matriz=matriz
    s.vertexShader='varying vec3 punto;\n'+s.vertexShader.replace('#include <project_vertex>',`
      #include <project_vertex>
      punto=(modelMatrix*vec4(transformed,1.)).xyz;`)
    s.fragmentShader='varying vec3 punto;uniform mat4 matriz; uniform sampler2D espejo;uniform float humedad;\n'+s.fragmentShader.replace('#include <roughnessmap_fragment>',`
    #include <roughnessmap_fragment>
    float agua=humedad*smoothstep(.22,.82,dot(inverseTransformDirection(normalize(vNormal),viewMatrix),vec3(0,1,0)));
    roughnessFactor=mix(roughnessFactor,.085,agua);
    diffuseColor.rgb*=1.-agua*.64;
    `).replace('#include <opaque_fragment>',`
    if(agua>.01){
      vec4 r=matriz*vec4(punto,1.);
      vec2 uv=r.xy/r.w*.5+.5;
      float ondas=sin(punto.x*86.+sin(punto.z*67.))+sin(punto.z*54.);
      uv.y+=ondas*mix(.00035,.0016,smoothstep(3.,16.,length(vViewPosition)));
      vec3 entorno=texture2D(espejo,uv).rgb;
      float fresnel=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);
      outgoingLight=mix(outgoingLight,entorno,agua*(.18+.42*fresnel));
    }
    #include <opaque_fragment>`)
  }
}
// Suavizar las costuras de la ropa sin juntar las dos caras de un pliegue.
// Los ejes de la textura se vuelven a proyectar sobre la nueva normal.
function alisar(g,altura){
  const {position:p,normal:n,tangent:t}=g.attributes
  const grupos=new Map(),a=new V(),b=new V(),suma=new V()
  for(let i=0;i<p.count;i++){
    if(p.getY(i)>altura||p.getY(i)<.57)continue
    const clave=Math.round(p.getX(i)*5000)*1e9+Math.round(p.getY(i)*5000)*30000+Math.round(p.getZ(i)*5000)
    const lista=grupos.get(clave)
    if(lista)lista.push(i)
    else grupos.set(clave,[i])
  }
  for(const grupo of grupos.values()){
    if(grupo.length<2)continue
    suma.setScalar(0)
    a.fromBufferAttribute(n,grupo[0])
    let compatible=true
    for(const i of grupo){
      b.fromBufferAttribute(n,i)
      if(a.dot(b)<.55){compatible=false;break}
      suma.add(b)
    }
    if(!compatible)continue
    suma.normalize()
    for(const i of grupo)n.setXYZ(i,suma.x,suma.y,suma.z)
  }
  if(t)for(let i=0;i<t.count;i++){
    a.fromBufferAttribute(n,i).normalize()
    b.fromBufferAttribute(t,i)
    b.addScaledVector(a,-a.dot(b)).normalize()
    t.setXYZ(i,b.x,b.y,b.z)
  }
}
export function acabado(o){
  const m=o.material,g=o.geometry
  if(m.map)m.map.anisotropy=4
  const pelo=/opacity|pelo|hair/i.test(m.name)
  const cabeza=/head|cara|piel/i.test(m.name)
  const textil=/body|mid|far|ojo|ropa/i.test(m.name)
  if(pelo&&m.transparent){m.alphaToCoverage=true;m.transparent=false;m.alphaTest=.37;m.side=T.DoubleSide}
  if(m.name==='Nacimiento'){o.castShadow=false;m.depthWrite=false}
  if(!pelo&&!cabeza&&!textil)return
  const ojos=new Float32Array(g.attributes.position.count)
  const mirada=g.morphAttributes.position?.[o.morphTargetDictionary?.mira_izq]
  let altura=0,frente=0,cuenta=0
  if(mirada)for(let k=0;k<mirada.count;k++){
    if(Math.hypot(mirada.getX(k),mirada.getY(k),mirada.getZ(k))<.0001)continue
    altura+=g.attributes.position.getY(k)
    frente+=g.attributes.position.getZ(k)
    cuenta++
    if(!cabeza)ojos[k]=1
  }
  const referencia=new T.Vector2(cuenta?altura/cuenta:1.64,cuenta?frente/cuenta:.12)
  g.setAttribute('ojo',new T.BufferAttribute(ojos,1))
  if(textil)alisar(g,referencia.x-.09)
  if(textil||cabeza)m.normalScale.multiplyScalar(textil?.44:.68)
  m.customProgramCacheKey=()=>pelo?'pelo':cabeza?'piel':'tejido'
  m.onBeforeCompile=s=>{
    s.uniforms.sol={value:direccion}
    s.uniforms.referencia={value:referencia}
    s.vertexShader='attribute float ojo; varying float iris; varying vec3 reposo;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n iris=ojo;reposo=position;')
    s.fragmentShader=`uniform vec3 sol; uniform vec2 referencia;
      varying float iris; varying vec3 reposo;
      float azarPoro(vec3 q){
        q=fract(q*vec3(.1031,.103,.0973));
        q+=dot(q,q.yxz+33.33);
        return fract((q.x+q.y)*q.z);
      }
    `+s.fragmentShader
    if(!pelo)s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`
      #include <roughnessmap_fragment>
      vec3 r=vec3(abs(reposo.x),reposo.y-referencia.x,reposo.z-referencia.y);
      float detalle=1.-smoothstep(.00045,.0018,length(fwidth(reposo)));
      ${cabeza?`
      float nariz=(1.-smoothstep(.009,.021,r.x))*smoothstep(.006,.026,r.z);
      float frente=smoothstep(.03,.052,r.y)*(1.-smoothstep(.039,.071,r.x));
      float grasa=max(nariz,frente);
      float labios=(1.-smoothstep(.022,.035,r.x))*(1.-smoothstep(.008,.016,abs(r.y+.068)));
      float rojo=smoothstep(.39,.66,1.-diffuseColor.g/max(.001,diffuseColor.r));
      float gris=dot(diffuseColor.rgb,vec3(.28,.6,.12));
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(gris),.085);
      diffuseColor.rgb*=mix(vec3(1.),vec3(1.065,.97,1.29),labios*rojo);
      float ojera=(1.-smoothstep(.007,.02,abs(r.y+.012)))*(1.-smoothstep(.01,.025,abs(r.x-.032)));
      diffuseColor.rgb*=1.+.18*ojera;
      float poro=azarPoro(floor(reposo*1530.))-.5;
      diffuseColor.rgb*=1.+.093*detalle*poro;
      roughnessFactor=clamp(mix(.84,.54,grasa)+.07*detalle*poro,.48,.93);
      `:`
      float tela=(1.-iris)*smoothstep(.45,.75,reposo.y)*(1.-smoothstep(-.13,-.08,r.y));
      float hilo=sin(reposo.y*4700.)*sin((reposo.x+reposo.z)*3400.);
      diffuseColor.rgb*=1.+.095*tela*detalle*hilo;
      roughnessFactor=mix(max(roughnessFactor,.78),.25,iris);
      `}
    `).replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\n metalnessFactor=0.;')
    s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
      vec3 l=mat3(viewMatrix)*sol;
      vec3 v=normalize(vViewPosition);
      float filo=pow(1.-clamp(dot(normal,v),0.,1.),2.);
      float atras=max(0.,-dot(l,v));
      float borde=filo*smoothstep(-.4,.65,dot(normal,l))*(.25+.75*atras);
      outgoingLight+=vec3(.32,.19,.085)*borde;
      ${pelo?`
      float seda=pow(1.-abs(dot(normalize(v+l),normalize(cross(normal,vec3(1.,0.,0.))))),9.);
      outgoingLight+=vec3(.16,.105,.075)*(seda*.28+filo*(.28+atras));`:cabeza?`
      // Rebote difuso en las facciones que quedan fuera de la luz directa.
      float sombra=1.-smoothstep(.015,.23,dot(reflectedLight.directDiffuse,vec3(.3,.6,.1)));
      float abajo=1.-inverseTransformDirection(normal,viewMatrix).y;
      outgoingLight+=diffuseColor.rgb*vec3(.32,.23,.184)*sombra*(.61+.39*abajo);
      // Reservar color en la piel clara cuando la alcanza el sol.
      float claridad=smoothstep(.22,.6,dot(diffuseColor.rgb,vec3(.3,.6,.1)));
      outgoingLight*=mix(vec3(1.),vec3(.86,.785,.755),claridad);
      float oreja=smoothstep(.066,.082,r.x)*(1.-smoothstep(.026,.05,abs(r.y+.015)));
      outgoingLight+=vec3(.40,.049,.022)*oreja*max(0.,-dot(normal,l))*(.2+.8*atras);
      outgoingLight-=(reflectedLight.directSpecular+reflectedLight.indirectSpecular)*(.76-.46*grasa);
      `:`
      outgoingLight+=vec3(.72,.74,.78)*iris*pow(max(dot(normal,normalize(v+vec3(.3,.55,1.))),0.),205.);
      outgoingLight+=vec3(.038,.03,.021)*filo*tela;
      `}
      #include <opaque_fragment>`)
  }
}
export function iluminar(escena,camara,lienzo){
  const motor=new T.WebGLRenderer({canvas:lienzo,powerPreference:'high-performance'})
  motor.shadowMap.enabled=true
  motor.shadowMap.type=T.PCFShadowMap
  const cielo=new T.Mesh(new T.SphereGeometry(110,40,20),new T.ShaderMaterial({
    side:T.BackSide,depthWrite:false,uniforms:{sol:{value:direccion},visibleDesdeCalle:{value:false}},
    vertexShader:`varying vec3 r;void main(){r=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`varying vec3 r;uniform vec3 sol;uniform bool visibleDesdeCalle;
    void main(){vec3 v=normalize(r);
    float d=max(dot(sol,v),0.);
    vec3 aire=mix(vec3(1.58,1.14,.81),vec3(.23,.52,.9),smoothstep(-.05,.64,v.y));
    if(visibleDesdeCalle){
      float alto=smoothstep(.012,.39,v.y);
      aire=mix(vec3(1.7,1.04,.43),vec3(.14,.30,.62),alto);
    }
    aire+=vec3(1.,.61,.28)*(.88*pow(d,10.)+3.*pow(d,290.)+18.*smoothstep(.99984,.99992,d));
    gl_FragColor=vec4(aire,1.);}`
  }))
  const pm=new T.PMREMGenerator(motor),boveda=new T.Scene()
  boveda.add(cielo)
  escena.environment=pm.fromScene(boveda,.03,.1,180,{size:128}).texture
  pm.dispose()
  // El mapa de iluminación conserva la energía de la bóveda sin graduar.
  cielo.material.uniforms.visibleDesdeCalle.value=true
  escena.add(cielo)
  escena.environmentIntensity=.18
  escena.fog=new T.Fog(0xf4c799,24,148)
  // Sobre una superficie orientada al sol la luz directa aporta unas
  // tres veces la irradiancia difusa del cielo y el suelo juntos.
  const intensidad=4.9
  const sol=new T.DirectionalLight(0xffce88,intensidad)
  sol.castShadow=true
  Object.assign(sol.shadow.camera,{left:-14,right:14,top:14,bottom:-14,near:1,far:65})
  sol.shadow.camera.updateProjectionMatrix()
  Object.assign(sol.shadow,{bias:-.00032,normalBias:.012,radius:2.5})
  const rebote=new T.HemisphereLight(0xb3d2ff,0xffddbc,.82)
  escena.add(sol,sol.target,rebote)
  const gotas=new Float32Array(2800*6)
  for(let i=0;i<gotas.length;i+=6){
    const x=Math.random()*20-10,y=Math.random()*11,z=Math.random()*20-10
    gotas.set([x,y,z,x+.024,y-.18,z],i)
  }
  const lluvia=new T.LineSegments(new T.BufferGeometry(),new T.ShaderMaterial({
    transparent:true,depthWrite:false,uniforms:{t:{value:0}},
    vertexShader:`uniform float t;void main(){
    vec3 p=position;
    float cola=mod(float(gl_VertexID),2.)*.18; p.y=mod(p.y+cola-t*8.,11.)-cola;
    p.x+=1.3-p.y*.14;
    gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`,
    fragmentShader:'void main(){gl_FragColor=vec4(.8,.89,1.,.38);}'
  }))
  lluvia.geometry.setAttribute('position',new T.BufferAttribute(gotas,3))
  escena.add(lluvia)
  const fondo=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthTexture:new T.DepthTexture(1,1)})
  const u={anterior:{value:null},mezcla:{value:0},fundido:{value:1},humedad,color:{value:fondo.texture},zeta:{value:fondo.depthTexture},pixel:{value:new T.Vector2()},foco:{value:4},nivel:{value:2}}
  const post=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
    uniforms:u,depthTest:false,depthWrite:false,
    vertexShader:'varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:`varying vec2 p;
    uniform sampler2D color,zeta,anterior;uniform float mezcla,fundido;uniform vec2 pixel;uniform float foco,nivel,humedad;
    float distancia(vec2 uv){return 6./(150.-149.96*texture2D(zeta,uv).r);}
    void main(){
      vec3 c=texture2D(color,p).rgb;
      float z=distancia(p);
      float blur=clamp((z-foco)/z,0.,1.)*(foco<1.6?4.:1.65)*nivel*.5;
      float o=0.,peso=1.;
      vec3 luz=vec3(0.);
      if(nivel>1.){
        float fase=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))))*6.28;vec2 d=vec2(cos(fase),sin(fase));
        for(int i=1;i<=12;i++){
          d=mat2(-.737,.675,-.675,-.737)*d;
          vec2 b=pixel*d*sqrt(float(i));
          float dif=z-distancia(p+b*clamp(22./z,1.,9.));
          o+=smoothstep(.015,.085,dif)*(1.-smoothstep(.11,.55,dif));
          vec2 q=p+b*blur*.48;
          float w=step(z-.35,distancia(q));
          c+=texture2D(color,q).rgb*w;peso+=w;
          luz+=clamp(texture2D(color,p+b*3.8).rgb-1.1,0.,4.);
        }
      }
      c/=peso;
      float piel=smoothstep(.02,.12,c.r-c.b)*(1.-smoothstep(1.5,3.5,z));
      c=c*(1.-o*mix(.047,.021,piel))+luz*.003;
      float y=dot(c,vec3(.2126,.7152,.0722));
      c=max(vec3(0.),mix(vec3(y),c,.75)*1.15-.0075);
      c=(c*(2.62*c+.036))/(c*(2.36*c+.58)+.145);
      c*=1.-.19*dot(p-.5,p-.5);
      gl_FragColor=vec4(clamp(c,0.,1.),1.);
      #include <colorspace_fragment>
      float gris=dot(gl_FragColor.rgb,vec3(.2126,.7152,.0722));
      gl_FragColor.rgb=mix(vec3(gris),gl_FragColor.rgb,.64+.26*smoothstep(.04,.57,gris));
      // Abrir los blancos soleados, conservando el detalle de las caras.
      float blanco=smoothstep(.695,.88,gris)*smoothstep(1.6,4.,z)*(1.-smoothstep(75.,145.,z));
      gl_FragColor.rgb+=blanco*(1.-gl_FragColor.rgb)*vec3(.58,.56,.45);
      // Con lluvia, separar los destellos del asfalto y del cielo
      // sin levantar los medios tonos ni el negro del pavimento.
      float destello=smoothstep(.72,.855,dot(gl_FragColor.rgb,vec3(.2126,.7152,.0722)));
      gl_FragColor.rgb+=(1.-gl_FragColor.rgb)*(.59*humedad*destello);
      float grano=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))))-.5;
      gl_FragColor.rgb+=.012*grano;
      gl_FragColor.rgb*=fundido;
      if(mezcla>0.)gl_FragColor.rgb=mix(gl_FragColor.rgb,texture2D(anterior,p).rgb,mezcla);
    }`
  }))
  post.frustumCulled=false
  function ajustar(n){
    u.nivel.value=n
    const escala=Math.min(devicePixelRatio,1.6)*[0,.85,1,1.08][n]
    motor.setPixelRatio(escala)
    motor.setSize(innerWidth,innerHeight,false)
    const {width:w,height:h}=lienzo
    reflejo.setSize(Math.ceil(w/(n===1?3:2)),Math.ceil(h/(n===1?3:2)))
    fondo.samples=n===3?4:n===2?2:0
    fondo.setSize(w,h)
    u.pixel.value.set(1/w,1/h)
    const tam=2**(9+n)
    if(sol.shadow.mapSize.x!==tam){
      sol.shadow.mapSize.set(tam,tam)
      sol.shadow.map?.dispose();sol.shadow.map=null
    }
  }
  const nieblaFria=new T.Color(0x889db3),oro=new T.Color(0xffbf6a),mirada=new V()
  // El fotograma saliente se conserva en la gráfica. No mezclar esqueletos
  // que pueden estar en extremos opuestos del recorrido o sobre un muro.
  let restante=0
  function fundir(){
    const t=u.anterior
    if(!t.value||t.value.image.width!==fondo.width||t.value.image.height!==fondo.height){
      t.value?.dispose()
      t.value=new T.FramebufferTexture(fondo.width,fondo.height)
    }
    motor.render(post,camara)
    motor.copyFramebufferToTexture(t.value)
    restante=.2
  }
  function dibujar(dt,centro,moja,avenida,fundido=1){
    restante=Math.max(0,restante-dt)
    u.mezcla.value=T.MathUtils.smoothstep(restante,0,.2)
    u.fundido.value=fundido
    cielo.position.copy(camara.position)
    sol.target.position.set(Math.round(centro.x),0,Math.round(centro.z))
    sol.position.copy(sol.target.position).addScaledVector(direccion,33)
    lluvia.position.set(camara.position.x,0,camara.position.z)
    lluvia.visible=moja
    lluvia.material.uniforms.t.value+=dt
    humedad.value=T.MathUtils.damp(humedad.value,+moja,moja?1.4:.38,dt)
    sol.intensity=intensidad-humedad.value*2.7
    escena.fog.far=148-humedad.value*42
    u.foco.value=centro.distanceTo(camara.position)
    const haciaSol=Math.max(0,camara.getWorldDirection(mirada).dot(direccion))
    escena.fog.color.set(0xc5cbd6).lerp(oro,haciaSol*haciaSol).lerp(nieblaFria,humedad.value*.8)
    if(humedad.value>.01){
      // Cámara simétrica respecto de la acera, con el pavimento fuera de la pasada.
      virtual.position.copy(camara.position)
      virtual.position.y*=-1
      const d=camara.getWorldDirection(new V())
      d.y*=-1
      virtual.up.set(0,1,0).applyQuaternion(camara.quaternion)
      virtual.up.y*=-1
      virtual.lookAt(virtual.position.clone().add(d))
      virtual.projectionMatrix.copy(camara.projectionMatrix)
      virtual.updateMatrixWorld()
      matriz.value.multiplyMatrices(virtual.projectionMatrix,virtual.matrixWorldInverse)
      for(const o of pavimento)o.visible=false
      motor.shadowMap.autoUpdate=false
      motor.setRenderTarget(reflejo)
      motor.render(escena,virtual)
      motor.shadowMap.autoUpdate=true
      for(const o of pavimento)o.visible=true
    }
    motor.setRenderTarget(fondo)
    motor.render(escena,camara)
    motor.setRenderTarget(null)
    motor.render(post,camara)
  }
  async function precalentar(){
    // Compilar para el destino HDR real. La pasada pequeña también sube
    // texturas, deformaciones y atributos que compileAsync no transfiere.
    const inicial=new T.WebGLRenderTarget(48,32,{type:T.HalfFloatType})
    const ocultos=[]
    escena.traverse(o=>{if(!o.visible){ocultos.push(o);o.visible=true}})
    motor.setRenderTarget(inicial)
    if(motor.extensions.has('KHR_parallel_shader_compile'))await motor.compileAsync(escena,camara)
    else motor.compile(escena,camara)
    const cerca=camara.clone()
    cerca.position.set(1,3,14);cerca.lookAt(0,1,1);cerca.fov=75;cerca.updateProjectionMatrix()
    sol.position.copy(direccion).multiplyScalar(33)
    motor.render(escena,cerca)
    motor.setRenderTarget(null)
    for(const o of ocultos)o.visible=false
    inicial.dispose()
  }
  return {motor,dibujar,ajustar,precalentar,fundir}
}

// Comparar muestras cálidas de los dos atlas. El uniforme azul queda fuera.
function tono(imagen){
  const lienzo=document.createElement('canvas')
  lienzo.width=lienzo.height=128
  const ctx=lienzo.getContext('2d')
  ctx.drawImage(imagen,0,0,128,128)
  const pixels=ctx.getImageData(0,0,128,128).data
  const canales=[[],[],[]]
  for(let i=0;i<pixels.length;i+=4){
    const r=pixels[i],g=pixels[i+1],b=pixels[i+2]
    if(r>64&&r>g*1.1&&r>b*1.3)for(let k=0;k<3;k++)canales[k].push(pixels[i+k])
  }
  if(canales[0].length<40)return null
  return new V(...canales.map(a=>a.sort((x,y)=>x-y)[Math.floor(a.length/2)]))
}
export function igualarPiel(modelo){
  let cabeza,cuerpo
  modelo.traverse(o=>{
    if(!o.isMesh||!o.material.map)return
    if(/Policia_.*_head/.test(o.material.name))cabeza=o.material
    if(/Policia_.*_(body|mid|far)/.test(o.material.name))cuerpo=o.material
  })
  if(!cabeza||!cuerpo)return
  const cara=tono(cabeza.map.image),brazo=tono(cuerpo.map.image)
  if(!cara||!brazo||cara.x<brazo.x*1.12)return
  const factor=cara.divide(brazo).clampScalar(1,2.95)
  // Corrección en espacio lineal, dejando algo de diferencia por el bronceado.
  factor.multiply(factor)
  const tejido=cuerpo.onBeforeCompile
  cuerpo.customProgramCacheKey=()=>"tejidoPiel"
  cuerpo.onBeforeCompile=s=>{
    tejido(s)
    s.uniforms.factorPiel={value:factor}
    s.vertexShader='varying float zona;\n'+s.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      zona=smoothstep(.64,.74,position.y);`)
    s.fragmentShader='varying float zona;uniform vec3 factorPiel;\n'+s.fragmentShader.replace('#include <map_fragment>',`
      #include <map_fragment>
      float calido=smoothstep(.015,.16,(diffuseColor.r-diffuseColor.b)/max(.001,diffuseColor.r));
      vec3 corregido=diffuseColor.rgb*factorPiel;
      corregido/=1.+.52*max(0.,corregido.r-.46);
      diffuseColor.rgb=mix(diffuseColor.rgb,corregido,calido*zona);
      `)
  }
}
